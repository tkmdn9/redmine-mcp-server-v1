from typing import TypedDict, Annotated, Sequence, Union
import operator
import json

from langchain_core.messages import BaseMessage, FunctionMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langchain_core.utils.function_calling import convert_to_openai_function
from langchain_core.tools import BaseTool

from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

from src.mcp_client.client import MCPClient

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]

class RedmineAgent:
    """Redmine操作を担当するエージェント"""
    
    def __init__(self, mcp_client: MCPClient, model_name: str = "gpt-4-turbo-preview"):
        self.mcp_client = mcp_client
        self.model = ChatOpenAI(model=model_name, temperature=0)
        self.tools = []

    async def initialize(self):
        """MCPツールをロードして初期化"""
        await self.mcp_client.connect()
        self.tools = await self.mcp_client.get_langchain_tools()
        
        # モデルにツールをBind
        self.model = self.model.bind_tools(self.tools)

    def _should_continue(self, state: AgentState) -> str:
        """次に行うべきアクションを決定"""
        messages = state['messages']
        last_message = messages[-1]
        
        # ツール呼び出しが含まれていればツール実行へ
        if last_message.tool_calls:
            return "continue"
        
        # 終了
        return "end"

    async def _call_model(self, state: AgentState):
        """LLMを呼び出すノード"""
        messages = state['messages']
        response = await self.model.ainvoke(messages)
        return {"messages": [response]}

    def build_graph(self):
        """LangGraphのワークフローを構築"""
        workflow = StateGraph(AgentState)

        # ノードの追加
        workflow.add_node("agent", self._call_model)
        
        # ツール実行ノード (LangGraphの組み込みToolNodeを使用)
        tool_node = ToolNode(self.tools)
        workflow.add_node("action", tool_node)

        # エントリーポイントの設定
        workflow.set_entry_point("agent")

        # 条件付きエッジの追加
        workflow.add_conditional_edges(
            "agent",
            self._should_continue,
            {
                "continue": "action",
                "end": END
            }
        )

        # ツール実行後は必ずエージェントに戻る
        workflow.add_edge("action", "agent")

        return workflow.compile()
