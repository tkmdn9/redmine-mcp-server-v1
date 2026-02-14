import asyncio
import sys
import os
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    server_script_path = str(Path("src/server.py").resolve())
    print(f"Server Path: {server_script_path}")
    
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-u", server_script_path],
        env=os.environ.copy()
    )
    
    print("Connecting...")
    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                print("Initializing...")
                await session.initialize()
                print("Initialized!")
                
                print("Listing tools...")
                tools = await session.list_tools()
                print(f"Tools: {[t.name for t in tools.tools]}")
                
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
