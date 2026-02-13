#!/usr/bin/env python3
"""Redmine Skill - コマンドラインインターフェース."""

import argparse
import asyncio
import json
import sys
from pathlib import Path

# プロジェクトルートをパスに追加
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
from src.redmine_client import (
    RedmineClient,
    RedmineClientError,
    RedmineAuthenticationError,
    RedmineNotFoundError,
)
from src.rag.indexer import Indexer

# 環境変数の読み込み
load_dotenv(project_root / ".env")


def print_json(data: dict):
    """JSON形式で出力."""
    print(json.dumps(data, ensure_ascii=False, indent=2))


def print_error(message: str):
    """エラーメッセージを標準エラー出力."""
    print(f"Error: {message}", file=sys.stderr)


async def cmd_get_issue(args):
    """チケット取得コマンド."""
    try:
        client = RedmineClient()
        include = args.include.split(",") if args.include else None
        result = await client.get_issue(args.issue_id, include=include)
        print_json(result)
        return 0
    except RedmineNotFoundError as e:
        print_error(str(e))
        return 1
    except RedmineAuthenticationError as e:
        print_error(str(e))
        return 1
    except RedmineClientError as e:
        print_error(str(e))
        return 1


async def cmd_rag_search(args):
    """RAG検索コマンド."""
    try:
        indexer = Indexer()
        results = await indexer.search(args.query, limit=args.limit)
        print_json({"results": results})
        return 0
    except Exception as e:
        print_error(f"RAG検索エラー: {e}")
        return 1


async def cmd_search_issues(args):
    """チケット検索コマンド."""
    try:
        client = RedmineClient()
        result = await client.search_issues(
            project_id=args.project,
            status_id=args.status,
            assigned_to_id=args.assigned_to,
            query=args.query,
            limit=args.limit,
            offset=args.offset,
        )
        print_json(result)
        return 0
    except RedmineClientError as e:
        print_error(str(e))
        return 1


async def cmd_create_issue(args):
    """チケット作成コマンド."""
    try:
        client = RedmineClient()
        
        # 追加フィールドを構築
        kwargs = {}
        if args.assigned_to:
            kwargs["assigned_to_id"] = args.assigned_to
        
        result = await client.create_issue(
            project_id=args.project,
            subject=args.subject,
            description=args.description or "",
            tracker_id=args.tracker,
            priority_id=args.priority,
            **kwargs,
        )
        print_json(result)
        return 0
    except RedmineClientError as e:
        print_error(str(e))
        return 1


async def cmd_update_issue(args):
    """チケット更新コマンド."""
    try:
        client = RedmineClient()
        
        # 更新フィールドを構築
        kwargs = {}
        if args.subject:
            kwargs["subject"] = args.subject
        if args.description:
            kwargs["description"] = args.description
        if args.status:
            kwargs["status_id"] = args.status
        if args.assigned_to:
            kwargs["assigned_to_id"] = args.assigned_to
        
        await client.update_issue(
            issue_id=args.issue_id,
            notes=args.notes,
            **kwargs,
        )
        
        # 更新後のチケット情報を取得して表示
        result = await client.get_issue(args.issue_id)
        print_json(result)
        return 0
    except RedmineClientError as e:
        print_error(str(e))
        return 1


async def cmd_list_projects(args):
    """プロジェクト一覧取得コマンド."""
    try:
        client = RedmineClient()
        result = await client.get_projects(limit=args.limit)
        print_json(result)
        return 0
    except RedmineClientError as e:
        print_error(str(e))
        return 1


def main():
    """メイン関数."""
    parser = argparse.ArgumentParser(
        description="Redmine Skill - Redmineのチケットやプロジェクト情報を管理"
    )
    subparsers = parser.add_subparsers(dest="command", help="コマンド")
    
    # get-issue コマンド
    parser_get = subparsers.add_parser("get-issue", help="チケット取得")
    parser_get.add_argument("issue_id", type=int, help="チケットID")
    parser_get.add_argument(
        "--include",
        help="含める関連情報（カンマ区切り: journals,attachments）",
    )
    
    # rag-search コマンド
    parser_rag = subparsers.add_parser("rag-search", help="RAG類似検索")
    parser_rag.add_argument("query", help="検索クエリ")
    parser_rag.add_argument("--limit", type=int, default=5, help="取得件数")
    
    # search-issues コマンド
    parser_search = subparsers.add_parser("search-issues", help="チケット検索")
    parser_search.add_argument("--project", type=int, help="プロジェクトID")
    parser_search.add_argument("--status", help="ステータス（open, closed, *）")
    parser_search.add_argument("--assigned-to", type=int, help="担当者ID")
    parser_search.add_argument("--query", help="検索クエリ")
    parser_search.add_argument("--limit", type=int, default=25, help="取得件数")
    parser_search.add_argument("--offset", type=int, default=0, help="オフセット")
    
    # create-issue コマンド
    parser_create = subparsers.add_parser("create-issue", help="チケット作成")
    parser_create.add_argument("--project", type=int, required=True, help="プロジェクトID")
    parser_create.add_argument("--subject", required=True, help="件名")
    parser_create.add_argument("--description", help="説明")
    parser_create.add_argument("--tracker", type=int, default=1, help="トラッカーID")
    parser_create.add_argument("--priority", type=int, default=2, help="優先度ID")
    parser_create.add_argument("--assigned-to", type=int, help="担当者ID")
    
    # update-issue コマンド
    parser_update = subparsers.add_parser("update-issue", help="チケット更新")
    parser_update.add_argument("issue_id", type=int, help="チケットID")
    parser_update.add_argument("--notes", help="更新コメント")
    parser_update.add_argument("--subject", help="件名")
    parser_update.add_argument("--description", help="説明")
    parser_update.add_argument("--status", type=int, help="ステータスID")
    parser_update.add_argument("--assigned-to", type=int, help="担当者ID")
    
    # list-projects コマンド
    parser_list = subparsers.add_parser("list-projects", help="プロジェクト一覧取得")
    parser_list.add_argument("--limit", type=int, default=100, help="取得件数")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # コマンドに応じた処理を実行
    command_map = {
        "get-issue": cmd_get_issue,
        "rag-search": cmd_rag_search,
        "search-issues": cmd_search_issues,
        "create-issue": cmd_create_issue,
        "update-issue": cmd_update_issue,
        "list-projects": cmd_list_projects,
    }
    
    if args.command in command_map:
        exit_code = asyncio.run(command_map[args.command](args))
        return exit_code
    else:
        print_error(f"Unknown command: {args.command}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
