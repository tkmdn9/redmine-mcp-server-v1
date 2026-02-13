"""ベクトルストア操作モジュール."""

import os
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient, models
from dotenv import load_dotenv

# 環境変数の読み込み
load_dotenv()

VECTOR_DB_HOST = os.getenv("VECTOR_DB_HOST", "localhost")
VECTOR_DB_PORT = int(os.getenv("VECTOR_DB_PORT", "6333"))
QDRANT_COLLECTION_NAME = os.getenv("QDRANT_COLLECTION_NAME", "redmine_issues")


class VectorStore:
    """Qdrantを使用したベクトルストア."""

    def __init__(self, collection_name: str = QDRANT_COLLECTION_NAME):
        """
        初期化.

        Args:
            collection_name: コレクション名
        """
        self.client = QdrantClient(host=VECTOR_DB_HOST, port=VECTOR_DB_PORT)
        self.collection_name = collection_name

    def ensure_collection(self, vector_size: int = 1536):
        """
        コレクションが存在しない場合は作成する.

        Args:
            vector_size: ベクトルサイズ (text-embedding-3-small のデフォルトは 1536)
        """
        collections = self.client.get_collections()
        exists = any(c.name == self.collection_name for c in collections.collections)

        if not exists:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE
                )
            )

    def upsert(self, points: List[models.PointStruct]):
        """
        データを登録・更新する.

        Args:
            points: PointStructのリスト
        """
        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )

    def search(self, vector: List[float], limit: int = 5, score_threshold: float = 0.0) -> List[Dict[str, Any]]:
        """
        類似検索を実行する.

        Args:
            vector: クエリベクトル
            limit: 取得件数
            score_threshold: スコア閾値

        Returns:
            検索結果のリスト (payload + score)
        """
        results = self.client.query_points(
            collection_name=self.collection_name,
            query=vector,
            limit=limit,
            score_threshold=score_threshold
        )

        return [
            {
                "id": hit.id,
                "score": hit.score,
                "payload": hit.payload
            }
            for hit in results.points
        ]

    def delete_collection(self):
        """コレクションを削除する（テスト用・初期化用）."""
        self.client.delete_collection(self.collection_name)
