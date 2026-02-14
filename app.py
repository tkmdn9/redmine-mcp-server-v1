import os
import asyncio
from typing import List
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="templates")
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv

from src.mcp_client.client import MCPClient
from src.graph import create_graph

# 環境変数の読み込み
load_dotenv()

from contextlib import asynccontextmanager

# グローバル変数を整理
mcp_client = None
langgraph_app = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global mcp_client, langgraph_app
    print("Starting MCP Client and LangGraph...")
    
    # MCPサーバーのパス（フルパス）を取得
    server_path = os.path.abspath("src/server.py")
    client = MCPClient(server_path)
    try:
        await client.connect()
        mcp_client = client
        
        # グラフの構築
        langgraph_app = await create_graph(mcp_client)
        print("System ready!")
        
        yield
    finally:
        if mcp_client:
            print("Shutting down MCP Client...")
            await mcp_client.close()

app = FastAPI(lifespan=lifespan)

@app.get("/", response_class=HTMLResponse)
async def get_index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/chat", response_class=HTMLResponse)
async def chat(request: Request, message: str = Form(...)):
    if not langgraph_app:
        return "<div class='msg ai-msg'>エラー: システムがまだ準備できていません。</div>"

    # UserメッセージのHTML
    user_html = f"<div class='msg user-msg'>{message}</div>"
    
    # エージェントの実行
    inputs = {"messages": [HumanMessage(content=message)]}
    config = {"configurable": {"thread_id": "web-session-1"}} # セッション管理は簡易化
    
    try:
        # 非同期でグラフを実行
        result = await langgraph_app.ainvoke(inputs, config=config)
        
        # 最後のAIメッセージを取得
        ai_resp = ""
        for m in reversed(result["messages"]):
            if isinstance(m, AIMessage):
                ai_resp = m.content
                break
        
        if not ai_resp:
            ai_resp = "申し訳ありません、回答を生成できませんでした。"

        # HTMLを組み立てて返却
        ai_html = f"<div class='msg ai-msg'><strong>Assistant</strong><br>{ai_resp}</div>"
        return HTMLResponse(content=user_html + ai_html)

    except Exception as e:
        print(f"ERROR during graph execution: {e}")
        error_html = f"<div class='msg ai-msg'>エラーが発生しました: {str(e)}</div>"
        return HTMLResponse(content=user_html + error_html)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
