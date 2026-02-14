import asyncio
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# プロジェクトルートの解決と.env読み込み
project_root = Path(__file__).resolve().parent.parent
load_dotenv(project_root / ".env")

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from src.mcp_client.client import MCPClient
from src.graph import create_graph

async def main():
    """Redmine Multi-Agent System Streaming Debug"""
    
    server_script_path = str(project_root / "src" / "server.py")
    mcp_client = MCPClient(server_script_path)
    
    print("Connecting to Redmine MCP Server...")
    try:
        app = await create_graph(mcp_client)
        print("Multi-Agent System Ready!")
        
        user_input = "ログインに関連するチケットをすべて探し、それらがどのプロジェクトに属しているか、現在のステータスはどうなっているかを整理して教えてください。"
        print(f"\nUser: {user_input}")
        
        inputs = {"messages": [HumanMessage(content=user_input)]}
        print("Running graph (Streaming)...")
        
        async for output in app.astream(inputs):
            # output は {node_name: {state_delta}}
            for node_name, state in output.items():
                print(f"\n--- Node: {node_name} ---")
                if "next" in state:
                    print(f"Next step: {state['next']}")
                if "messages" in state:
                    last_msg = state["messages"][-1]
                    print(f"[{type(last_msg).__name__}]: {last_msg.content[:200]}...")
                    if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
                        print(f"Tool Calls: {last_msg.tool_calls}")

    except Exception as e:
        print(f"Error during agent execution: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await mcp_client.close()
        print("Connection closed.")

if __name__ == "__main__":
    asyncio.run(main())
