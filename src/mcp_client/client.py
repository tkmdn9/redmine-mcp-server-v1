import asyncio
import os
from typing import List, Optional, Any, Dict
from pathlib import Path
import json

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import CallToolResult, ListToolsResult

from langchain_core.tools import BaseTool, StructuredTool
from pydantic import BaseModel, Field, create_model

import sys

class MCPClient:
    """MCPサーバーとの通信を管理し、LangChainツールとして提供するクライアント"""

    def __init__(self, server_script_path: str):
        self.server_script_path = server_script_path
        self._session: Optional[ClientSession] = None
        self._client_context = None

    async def connect(self):
        """MCPサーバーに接続する"""
        if self._session:
            return
        # サーバープロセスの起動パラメータ
        # -u: バッファリングなしで出力
        server_params = StdioServerParameters(
            command=sys.executable,
            args=["-u", self.server_script_path],
            env=os.environ.copy()
        )
        
        print(f"DEBUG: Connecting to MCP server at {self.server_script_path}...")
        try:
            # タイムアウト付きで接続を試みる
            self._client_context = stdio_client(server_params)
            read, write = await self._client_context.__aenter__()
            self._session = ClientSession(read, write)
            await self._session.__aenter__() # コンテキストの開始
            print("DEBUG: ClientSession created and entered, initializing...")
            
            # 初期化
            await self._session.initialize()
            print("DEBUG: ClientSession initialized.")
        except Exception as e:
            print(f"DEBUG: Failed to connect: {e}")
            raise

    async def close(self):
        """接続を閉じる"""
        if self._session:
            await self._session.__aexit__(None, None, None)
        if self._client_context:
            await self._client_context.__aexit__(None, None, None)

    async def list_tools(self) -> List[Dict[str, Any]]:
        """利用可能なツール一覧を取得"""
        if not self._session:
            raise RuntimeError("Not connected to MCP server")
        
        result = await self._session.list_tools()
        return result.tools

    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> Any:
        """ツールを実行する"""
        if not self._session:
            raise RuntimeError("Not connected to MCP server")
        
        result = await self._session.call_tool(name, arguments=arguments)
        return result

    async def get_langchain_tools(self) -> List[BaseTool]:
        """MCPツールをLangChainツール形式に変換して返す"""
        mcp_tools = await self.list_tools()
        langchain_tools = []

        for tool in mcp_tools:
            tool_name = tool.name
            description = tool.description or ""
            input_schema = tool.inputSchema
            
            # Pydanticモデルの動的生成
            fields = {}
            if "properties" in input_schema:
                required_fields = input_schema.get("required", [])
                for prop_name, prop_info in input_schema["properties"].items():
                    prop_type = prop_info.get("type", "string")
                    prop_desc = prop_info.get("description", "")
                    
                    # 簡易的な型マッピング
                    python_type = Any
                    if prop_type == "string":
                        python_type = str
                    elif prop_type == "integer":
                        python_type = int
                    elif prop_type == "boolean":
                        python_type = bool
                    elif prop_type == "array":
                        python_type = List[Any]
                    elif prop_type == "object":
                        python_type = Dict[str, Any]
                        
                    # フィールド定義
                    if prop_name in required_fields:
                        fields[prop_name] = (python_type, Field(description=prop_desc))
                    else:
                        fields[prop_name] = (Optional[python_type], Field(default=None, description=prop_desc))
            
            # モデルの作成
            args_schema = create_model(f"{tool_name}_input", **fields)

            async def _tool_func(tool_name=tool_name, **kwargs):
                # ツール実行時の引数をそのまま渡す
                print(f"DEBUG: Calling tool '{tool_name}' with args: {kwargs}")
                try:
                    res = await self.call_tool(tool_name, kwargs)
                    # res は CallToolResult. content内の各項目からテキストを抽出
                    texts = []
                    for content in res.content:
                        if hasattr(content, 'text'):
                            texts.append(content.text)
                        else:
                            texts.append(str(content))
                    
                    result_text = "\n".join(texts)
                    print(f"DEBUG: Tool '{tool_name}' successful. Result length: {len(result_text)}")
                    if len(result_text) > 0:
                        print(f"DEBUG: Tool output snippet: {result_text[:200]}...")
                    else:
                        print("DEBUG: Tool output is empty.")
                    return result_text
                except Exception as e:
                    print(f"DEBUG: Tool '{tool_name}' failed with error: {e}")
                    return f"Error executing tool {tool_name}: {str(e)}"

            langchain_tool = StructuredTool.from_function(
                func=None, # 非同期専用
                coroutine=_tool_func,
                name=tool_name,
                description=description,
                args_schema=args_schema
            )
            langchain_tools.append(langchain_tool)

        return langchain_tools
