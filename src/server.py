import sys
from pathlib import Path
from typing import List, Optional

# プロジェクトルートの解決
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from src.redmine_client import RedmineClient
from src.rag.indexer import Indexer

# 環境変数の読み込み
load_dotenv(project_root / ".env")

# サーバーの初期化
mcp = FastMCP("Redmine MCP Server")


@mcp.tool()
async def get_issue(issue_id: int) -> str:
    """Redmineからチケット情報を取得する.

    Args:
        issue_id: チケットID
    """
    client = RedmineClient()
    result = await client.get_issue(issue_id)
    return str(result)


@mcp.tool()
async def search_issues(
    project_id: Optional[int] = None,
    status_id: Optional[str] = None,
    assigned_to_id: Optional[int] = None,
    query: Optional[str] = None,
    limit: int = 25,
    offset: int = 0,
) -> str:
    """Redmineのチケットを検索する.

    Args:
        project_id: プロジェクトID
        status_id: ステータスID (open, closed, *など)
        assigned_to_id: 担当者ID
        query: 検索クエリ
        limit: 取得件数
        offset: オフセット
    """
    client = RedmineClient()
    result = await client.search_issues(
        project_id=project_id,
        status_id=status_id,
        assigned_to_id=assigned_to_id,
        query=query,
        limit=limit,
        offset=offset,
    )
    return str(result)


@mcp.tool()
async def create_issue(
    project_id: int,
    subject: str,
    description: Optional[str] = None,
    tracker_id: int = 1,
    priority_id: int = 2,
    assigned_to_id: Optional[int] = None,
) -> str:
    """Redmineに新しいチケットを作成する.

    Args:
        project_id: プロジェクトID
        subject: 件名
        description: 説明
        tracker_id: トラッカーID (デフォルト: 1)
        priority_id: 優先度ID (デフォルト: 2)
        assigned_to_id: 担当者ID
    """
    client = RedmineClient()
    kwargs = {}
    if assigned_to_id:
        kwargs["assigned_to_id"] = assigned_to_id

    result = await client.create_issue(
        project_id=project_id,
        subject=subject,
        description=description or "",
        tracker_id=tracker_id,
        priority_id=priority_id,
        **kwargs,
    )
    return str(result)


@mcp.tool()
async def update_issue(
    issue_id: int,
    notes: Optional[str] = None,
    subject: Optional[str] = None,
    description: Optional[str] = None,
    status_id: Optional[int] = None,
    assigned_to_id: Optional[int] = None,
) -> str:
    """Redmineのチケットを更新する.

    Args:
        issue_id: チケットID
        notes: 更新コメント
        subject: 件名
        description: 説明
        status_id: ステータスID
        assigned_to_id: 担当者ID
    """
    client = RedmineClient()
    kwargs = {}
    if subject:
        kwargs["subject"] = subject
    if description:
        kwargs["description"] = description
    if status_id:
        kwargs["status_id"] = status_id
    if assigned_to_id:
        kwargs["assigned_to_id"] = assigned_to_id

    await client.update_issue(issue_id=issue_id, notes=notes, **kwargs)
    
    # 更新後のチケット情報を取得
    updated_issue = await client.get_issue(issue_id)
    return f"Updated issue: {updated_issue}"


@mcp.tool()
async def list_projects(limit: int = 100) -> str:
    """Redmineのプロジェクト一覧を取得する.

    Args:
        limit: 取得件数
    """
    client = RedmineClient()
    result = await client.get_projects(limit=limit)
    return str(result)


@mcp.tool()
async def search_similar_issues(query: str, limit: int = 5) -> str:
    """Redmineのチケットをベクトル検索（類似検索）する.
    RAG技術を使用して、意味的に類似したチケットを検索します。

    Args:
        query: 検索クエリ (例: "ログインエラーに関するチケット")
        limit: 取得件数 (デフォルト: 5)
    """
    indexer = Indexer()
    # Indexer.search は非同期メソッド
    results = await indexer.search(query, limit=limit)
    return str(results)


if __name__ == "__main__":
    mcp.run()
