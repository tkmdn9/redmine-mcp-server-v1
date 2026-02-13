#!/usr/bin/env python3
"""Redmineチケットのインデックス化スクリプト."""

import asyncio
from typing import List, Dict, Any
import os
from pathlib import Path

# プロジェクトルートの解決
project_root = Path(__file__).resolve().parent.parent
os.sys.path.insert(0, str(project_root))

from src.rag.indexer import Indexer
from src.redmine_client import RedmineClient, RedmineClientError


async def index_all_issues():
    """全チケットをインデックス化する."""
    try:
        # インデクサーの初期化
        indexer = Indexer()
        
        # Redmineから全チケット取得
        # search_issuesのlimitを大きく設定（ページネーションが必要だが、まずは簡易的に100件）
        print("Fetching issues from Redmine...")
        client = RedmineClient()
        response = await client.search_issues(limit=100)
        issues = response.get("issues", [])
        
        if not issues:
            print("No issues found to index.")
            return

        print(f"Found {len(issues)} issues. Starting indexing process...")

        # バッチ処理のためにリスト化
        # indexer._process_batch は公開メソッドではないが、今回はスクリプト内で使用
        batch_size = 10
        total_issues = len(issues)
        
        # vector_storeのコレクション準備
        indexer.vector_store.ensure_collection(vector_size=1536)

        for i in range(0, total_issues, batch_size):
            batch = issues[i:i + batch_size]
            await indexer._process_batch(batch)
            print(f"Indexed batch {i//batch_size + 1}: {len(batch)} issues processed.")

        print("Indexing completed successfully.")

    except Exception as e:
        print(f"Error during indexing: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(index_all_issues())
