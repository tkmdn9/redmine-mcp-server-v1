import functools
import operator
from typing import Annotated, Sequence, TypedDict, Union

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

from langgraph.graph import StateGraph, END

from src.mcp_client.client import MCPClient
from src.agents.redmine_agent import RedmineAgent
from src.agents.supervisor import SupervisorAgent

# エージェントの状態定義
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    next: str

async def create_graph(mcp_client: MCPClient):
    """マルチエージェントシステムのグラフを構築"""
    
    # 1. Redmine Agentの初期化
    redmine_agent = RedmineAgent(mcp_client)
    await redmine_agent.initialize()
    # Sub-Agent自身のグラフを準備
    redmine_subgraph = redmine_agent.build_graph()
    
    # 監督エージェント(Supervisor)からの入力を受けて実行するノード
    async def redmine_node(state):
        # メッセージ履歴を渡して実行
        result = await redmine_subgraph.ainvoke({"messages": state["messages"]})
        # 最終的な応答を返し、Supervisorに戻る
        return {"messages": [result["messages"][-1]]}

    # 2. Supervisor Agentの初期化
    members = ["RedmineAgent"]
    supervisor = SupervisorAgent(members)

    async def supervisor_node(state):
        result = await supervisor.run(state)
        # Supervisorの結果は {next: "AgentName"} の形式
        return result

    # 3. グラフ構築
    workflow = StateGraph(AgentState)
    
    workflow.add_node("Supervisor", supervisor_node)
    workflow.add_node("RedmineAgent", redmine_node)

    # 各エージェント実行後は必ずSupervisorに戻る
    workflow.add_edge("RedmineAgent", "Supervisor")

    # 条件付きエッジの定義
    conditional_map = {k: k for k in members}
    conditional_map["FINISH"] = END
    
    workflow.add_conditional_edges(
        "Supervisor",
        lambda x: x.get("next"),
        conditional_map
    )

    workflow.set_entry_point("Supervisor")

    return workflow.compile()
