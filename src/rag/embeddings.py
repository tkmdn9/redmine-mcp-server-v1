"""Embedding生成モジュール."""

import os
from typing import List
import openai
from dotenv import load_dotenv

# 環境変数の読み込み
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


class EmbeddingService:
    """OpenAI APIを使用したEmbedding生成サービス."""

    def __init__(self, model: str = "text-embedding-3-small"):
        """
        初期化.

        Args:
            model: 使用するモデル名 (デフォルト: text-embedding-3-small)
        """
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEYが設定されていません")
        
        self.client = openai.AsyncOpenAI(api_key=OPENAI_API_KEY)
        self.model = model

    async def get_embedding(self, text: str) -> List[float]:
        """
        テキストのEmbeddingを取得する.

        Args:
            text: テキスト

        Returns:
            ベクトル (List[float])
        """
        # 改行をスペースに置換（推奨される前処理）
        text = text.replace("\n", " ")
        
        response = await self.client.embeddings.create(
            input=[text],
            model=self.model
        )
        return response.data[0].embedding

    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        複数テキストのEmbeddingを一括取得する.

        Args:
            texts: テキストリスト

        Returns:
            ベクトルリスト
        """
        # 改行置換
        texts = [t.replace("\n", " ") for t in texts]
        
        response = await self.client.embeddings.create(
            input=texts,
            model=self.model
        )
        return [data.embedding for data in response.data]
