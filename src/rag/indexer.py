"""インデックス作成モジュール."""

import asyncio
from typing import List, Dict, Any
from qdrant_client.models import PointStruct
from src.redmine_client import RedmineClient
from src.rag.embeddings import EmbeddingService
from src.rag.vector_store import VectorStore


class Indexer:
    """Redmineチケットのインデクサー."""

    def __init__(self):
        """初期化."""
        self.redmine_client = RedmineClient()
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()

    async def index_all_issues(self, batch_size: int = 10):
        """
        全チケットをインデックス化する.

        Args:
            batch_size: バッチサイズ
        """
        # コレクションの準備
        # text-embedding-3-small の次元数は 1536
        self.vector_store.ensure_collection(vector_size=1536)
        
        print("Fetching issues from Redmine...")
        # 全チケット取得（簡略化のためlimit=100としているが、本来はページネーションが必要）
        response = await self.redmine_client.search_issues(limit=100)
        issues = response.get("issues", [])
        
        if not issues:
            print("No issues found.")
            return

        print(f"Found {len(issues)} issues. Start indexing...")

        # バッチ処理
        for i in range(0, len(issues), batch_size):
            batch = issues[i:i + batch_size]
            await self._process_batch(batch)
            print(f"Processed {min(i + batch_size, len(issues))}/{len(issues)}")

    async def _process_batch(self, issues: List[Dict[str, Any]]):
        """
        バッチごとの処理.

        Args:
            issues: チケットリスト
        """
        texts = []
        payloads = []
        ids = []

        for issue in issues:
            # インデックス化するテキストの構築
            # Subject + Description + (Project Name)
            text = f"Project: {issue['project']['name']}\nSubject: {issue['subject']}\nDescription: {issue.get('description', '')}"
            texts.append(text)
            
            # メタデータ
            payloads.append({
                "issue_id": issue["id"],
                "project_id": issue["project"]["id"],
                "project_name": issue["project"]["name"],
                "subject": issue["subject"],
                "status": issue["status"]["name"],
                "description": issue.get("description", ""),
                "original_text": text
            })
            
            ids.append(issue["id"])

        # Embedding生成
        embeddings = await self.embedding_service.get_embeddings(texts)

        # Qdrantへ登録
        points = [
            PointStruct(
                id=id_,
                vector=vector,
                payload=payload
            )
            for id_, vector, payload in zip(ids, embeddings, payloads)
        ]
        
        self.vector_store.upsert(points)

    async def search(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        検索を実行する.

        Args:
            query: 検索クエリ
            limit: 件数

        Returns:
            検索結果
        """
        # クエリのベクトル化
        vector = await self.embedding_service.get_embedding(query)
        
        # Qdrant検索
        results = self.vector_store.search(vector, limit=limit)
        
        return results
