import asyncio
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# プロジェクトルートの解決と.env読み込み
project_root = Path(__file__).resolve().parent
load_dotenv(project_root / ".env")

from langchain_core.messages import HumanMessage, AIMessage

from src.mcp_client.client import MCPClient
from src.graph import create_graph

async def main():
    """Redmine Multi-Agent System CLI"""
    
    # MCPサーバーへの接続パス
    server_script_path = os.path.abspath("src/server.py")
    
    mcp_client = MCPClient(server_script_path)
    
    print("Connecting to Redmine MCP Server...")
    try:
        # LangGraphの構築
        app = await create_graph(mcp_client)
        print("Multi-Agent System Ready! (Type 'quit' to exit)")
        
        # チャットループ
        while True:
            user_input = input("\nUser: ")
            if user_input.lower() in ["quit", "exit"]:
                break
            
            # グラフ実行
            inputs = {"messages": [HumanMessage(content=user_input)]}
            async for output in app.astream(inputs):
                for key, value in output.items():
                    print(f"--- Node: {key} ---")
                    # 各ノードの出力を表示（デバッグ用）
                    # print(value)
                    
                    if "messages" in value:
                        last_message = value["messages"][-1]
                        if isinstance(last_message, AIMessage):
                            print(f"Agent: {last_message.content}")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await mcp_client.close()

if __name__ == "__main__":
    asyncio.run(main())
