# Phase 3: RAG実装 - 実装計画

## 目標

Redmineのチケット情報をベクトル化し、自然言語による類似検索を可能にします。これにより、「以前似たようなバグあったっけ？」といった曖昧な問い合わせに対応できます。

## 技術スタック

- **ベクトルデータベース**: Qdrant (Dockerでローカル実行)
- **Embeddingモデル**: OpenAI `text-embedding-3-small` (コスト効率・性能バランス)
- **ライブラリ**: `qdrant-client`, `openai`

## アーキテクチャ

1. **Indexer (インデクサー)**
   - Redmineからチケットを一括取得 (`src/redmine_client.py` 利用)
   - テキスト生成 (Subject + Description + Notes)
   - Embedding APIでベクトル化
   - Qdrantにアップサート

2. **Searcher (サーチャー)**
   - ユーザのクエリを受け取る
   - クエリをベクトル化
   - Qdrantで類似検索
   - 結果をチケット情報として整形して返す

3. **Skill統合**
   - `redmine_skill.py` に `rag-search` コマンドを追加

## 実装ステップ

### Step 1: 環境構築
- `requirements.txt` (pyproject.toml) に依存関係追加
- Docker ComposeでQdrantを起動

### Step 2: RAGコアライブラリ実装
- `src/rag/embeddings.py`: Embedding生成
- `src/rag/vector_store.py`: Qdrant操作
- `src/rag/indexer.py`: インデックス作成ロジック

### Step 3: インデックス作成スクリプト
- `scripts/index_redmine.py`: 全チケットをインデックス化するバッチ処理

### Step 4: Skill拡張
- `skills/redmine/redmine_skill.py` に検索コマンド追加

## ファイル構成 (予定)

```
src/
  rag/
    __init__.py
    embeddings.py   # OpenAI APIラッパー
    vector_store.py # Qdrantクライアントラッパー
    indexer.py      # Redmine -> VectorStore 連携
```

## 前提条件

- OpenAI API Keyが必要 (`OPENAI_API_KEY`)
- Docker環境 (Qdrant用)

## 検証計画

1. **Embedding生成テスト**: モックまたは実APIでベクトルが返るか
2. **Qdrant接続テスト**: コレクション作成、データ挿入、検索
3. **統合テスト**: Redmineのチケットをインデックス化して、検索できるか確認

---
**ステータス**: 計画中 📋
