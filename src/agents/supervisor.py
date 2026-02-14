from typing import Annotated, Any, Dict, List, Optional, Sequence, TypedDict, Union
import operator
import functools

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers.openai_functions import JsonOutputFunctionsParser
from langchain_core.tools import BaseTool

from langgraph.graph import StateGraph, END

# エージェントの状態定義
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    next: str

class SupervisorAgent:
    """複数のエージェントを監督・振り分けするエージェント"""

    def __init__(self, members: List[str], model_name: str = "gpt-4-turbo-preview"):
        self.members = members
        self.system_prompt = (
            "あなたは管理アシスタントです。\n"
            "以下の作業員を管理する責任があります: {members}。\n"
            "ユーザーの要求に対して、次にどの作業員が行動すべきかを決定してください。\n"
            "各作業員はタスクを実行し、結果とステータスをあなたに報告します。\n"
            "【終了条件】\n"
            "- ユーザーの要求が満たされたら、FINISHと回答してください。\n"
            "- 作業員からエラーが報告されたり、必要な情報が得られずこれ以上の進行が困難な場合も、状況を説明した上でFINISHを選択してください。\n"
            "- 同じ指示を何度も繰り返さないでください。"
        )
        self.options = ["FINISH"] + members
        
        # ツール定義（ルーティング用）
        system_tools = [
            {
                "type": "function",
                "function": {
                    "name": "route",
                    "description": "次に行動すべき作業員を選択します。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "next": {
                                "type": "string",
                                "enum": self.options,
                                "description": "次にタスクを実行するエージェント名、または完了(FINISH)"
                            }
                        },
                        "required": ["next"],
                    },
                }
            }
        ]
        
        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", self.system_prompt),
                MessagesPlaceholder(variable_name="messages"),
                (
                    "system",
                    "上記の会話から、次は誰が行動すべきですか？ または、ここで終了しますか？: {options}",
                ),
            ]
        ).partial(options=str(self.options), members=", ".join(members))

        llm = ChatOpenAI(model=model_name)
        
        # bind_tools を使用
        self.chain = (
            prompt
            | llm.bind_tools(tools=system_tools, tool_choice={"type": "function", "function": {"name": "route"}})
        )

    async def run(self, state: AgentState):
        """スーパーバイザーの実行"""
        result = await self.chain.ainvoke(state)
        
        # ツール呼び出しの結果から next を抽出
        if hasattr(result, "tool_calls") and result.tool_calls:
            args = result.tool_calls[0]["args"]
            return {"next": args["next"]}
        
        # ツール呼び出しがなかった場合のフォールバック（通常は起きないはず）
        return {"next": "FINISH"}
