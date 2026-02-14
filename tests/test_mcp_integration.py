import asyncio
import sys
import os
from pathlib import Path

# プロジェクトルートの解決
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def run():
    # サーバーのパスをプロジェクトルートからの絶対パスで指定
    server_script = project_root / "src" / "server.py"
    print(f"Server script path: {server_script}")
    
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(server_script)],
        env=sys.modules['os'].environ.copy()
    )

    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                # 初期化
                await session.initialize()
                
                # ツール一覧取得
                print("Fetching tool list...")
                tools = await session.list_tools()
                tool_names = [t.name for t in tools.tools]
                print(f"Tools available: {tool_names}")
                
                # 必須ツールの確認
                required_tools = [
                    "get_issue", 
                    "search_issues", 
                    "create_issue", 
                    "update_issue", 
                    "list_projects", 
                    "search_similar_issues"
                ]
                
                missing_tools = [t for t in required_tools if t not in tool_names]
                if missing_tools:
                    print(f"Error: Missing tools: {missing_tools}")
                    sys.exit(1)
                
                # プロンプト一覧取得・確認
                print("Fetching prompt list...")
                prompts = await session.list_prompts()
                prompt_names = [p.name for p in prompts.prompts]
                print(f"Prompts available: {prompt_names}")
                
                required_prompts = ["triage_bug_report", "feature_request_spec"]
                missing_prompts = [p for p in required_prompts if p not in prompt_names]
                if missing_prompts:
                    print(f"Error: Missing prompts: {missing_prompts}")
                    sys.exit(1)
                
                # ツール実行テスト (プロジェクト一覧)
                print("Testing 'list_projects' tool...")
                result = await session.call_tool("list_projects", arguments={"limit": 5})
                print(f"Project List Result (Snippet): {str(result)[:100]}...")
                
                print("All integration tests passed!")

    except Exception as e:
        print(f"Integration test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(run())
