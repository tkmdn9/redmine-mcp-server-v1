# Redmine MCP Agent (with RAG & Skills)

Redmineのチケット管理をAIエージェント化するためのプロジェクトです。
Model Context Protocol (MCP) に対応しており、Claude DesktopやClaude CodeからRedmineを自然言語で操作できます。
さらに、RAG (Retrieval-Augmented Generation) 機能を搭載しており、過去のチケットを意味検索することが可能です。

## ✨ 主な機能

- **自然言語操作**: チケットの検索、作成、更新をチャットで行えます。
- **RAG類似検索**: 「ログインエラーに関するチケット」のように、意味に基づいた検索が可能です。
- **MCP対応**: Claude DesktopなどのMCPクライアントからツールとして利用できます。
- **Claude Code対応**: ターミナル上のAIコーディングアシスタントから直接Redmineを操作できます。
- **マルチエージェント連携 (LangGraph)**: 監督エージェント（Supervisor）が複数の作業員エージェントを指揮し、複雑な要求を自律的に解決します。

## 🚀 機能一覧とチャット例

Claude CodeやClaude Desktopで使用できる機能の一覧です。

| 機能カテゴリ | 操作内容 | ツール名 (MCP/Skill) | チャットでの依頼例 |
|---|---|---|---|
| **チケット参照** | 特定のチケットを取得 | `get_issue` | 「チケット#105の詳細を教えて」<br>「#123のステータスは何？」 |
| **チケット検索** | 条件を指定して検索 | `search_issues` | 「未完了の『バグ』チケットを一覧表示して」<br>「Aさんが担当している優先度『高』のチケットは？」 |
| **RAG検索** | 意味検索 (類似検索) | `search_similar_issues`<br>`rag-search` | 「過去にログインできないという報告はあった？」<br>「データベース接続エラーに関するチケットを探して」 |
| **チケット作成** | 新規チケット起票 | `create_issue` | 「『認証機能のバグ』というチケットを作成して。説明は...」<br>「UI改善のタスクをAさんに割り当てて登録して」 |
| **チケット更新** | ステータス/内容更新 | `update_issue` | 「#105を完了にして、コメントに『修正済み』と追記して」<br>「#88の担当者をBさんに変更して」 |
| **プロジェクト** | プロジェクト一覧 | `list_projects` | 「参加しているプロジェクトの一覧を見せて」 |

## 📋 MCPプロンプト (業務ロジック)

Claude Desktopの「Prompts」機能から、以下の定型業務フローを直接呼び出すことができます。AIがRedmine運用のアシスタントとして振る舞います。

| プロンプト名 | 業務内容 | 使い方の例 |
|---|---|---|
| `triage_bug_report` | **バグ報告の一次対応**<br>エラーログを元にRAG検索を行い、既知のバグか新規バグかを判断して対応案を提示します。 | エラーログを貼り付けて実行すると、AIが「既存チケット#123と同じ現象です」または「新規起票案を作成しました」と回答します。 |
| `feature_request_spec` | **機能要望の仕様化**<br>ユーザーの曖昧な要望を具体的な仕様書（要件、受入条件）に整形し、重複チェックも行います。 | 「スマホ対応してほしい」と入力すると、AIが「[Feature] モバイルレスポンシブ対応」という件名でチケットドラフトを作成してくれます。 |

### プロンプトの使い方 (Claude Desktop)

1. チャット入力欄の右側にある「✨ (Prompts)」アイコンをクリックします。
2. リストから `triage_bug_report` などを選択します。
3. 必要な情報（エラーログなど）を入力して送信します。

## 🤖 マルチエージェント・システム (LangGraph)

本プロジェクトには、LangGraphを用いた高度な自律型エージェント機能が組み込まれています。

### 構成
- **Supervisor (監督官)**: ユーザーの抽象的な要望を具体タスクに分解し、適切なエージェントに指示を出します。
- **RedmineAgent (実務担当)**: MCPツール（API・RAG）を駆使してRedmineの調査・操作を実際に行います。

### 実行方法 (CLI)
エージェントチームとチャット形式で対話できます：
```bash
./venv/bin/python main_agent.py
```

デバッグや動作確認用のストリーミング実行：
```bash
./venv/bin/python src/test_agent_flow.py
```

## 🛠 セットアップ

### 1. 前提条件
- Python 3.10以上
- Docker Desktop (Qdrant用)
- Redmine API Key
- OpenAI API Key (RAG用)

### 2. インストール

```bash
# リポジトリのクローン
git clone <repository-url>
cd RedmineMCP

# 仮想環境の作成と有効化
python3 -m venv venv
source venv/bin/activate

# 依存関係のインストール
pip install -e ".[dev]"
```

### 3. 環境設定

`.env`ファイルを作成し、以下の情報を設定します。

```bash
cp .env.example .env
```

**`.env` の設定例**:
```ini
# Redmine設定
REDMINE_BASE_URL=https://your-redmine.com
REDMINE_API_KEY=your_redmine_api_key

# RAG設定 (Qdrant)
VECTOR_DB_TYPE=qdrant
VECTOR_DB_HOST=localhost
VECTOR_DB_PORT=6333
QDRANT_COLLECTION_NAME=redmine_issues

# OpenAI設定 (Embedding用)
OPENAI_API_KEY=sk-your_openai_api_key
```

### 4. RAGサーバー (Qdrant) の起動

Dockerを使ってベクトルデータベースを起動します。

```bash
docker-compose up -d
```
起動確認:
```bash
docker ps
# qdrant コンテナが起動していることを確認
```

### 5. インデックス作成 (初回のみ)

Redmineの既存チケットをベクトル化してデータベースに登録します。

```bash
python scripts/index_redmine.py
```

## 💻 使い方

### Claude Code (CLI) で使う

Claude CodeのSkillsとして登録します。

```bash
# Skillsディレクトリへのシンボリックリンク作成
mkdir -p ~/.agent/skills/redmine
ln -sf "$(pwd)/skills/redmine" ~/.agent/skills/redmine
```
※ `~/.agent/skills/` ディレクトリがない場合は先に作成してください。

その後、Claude Codeで以下のように話しかけます：
> 「Redmineのチケット#100を確認して」

### Claude Desktop (App) で使う

Claude Desktopの設定ファイルにMCPサーバーを登録します。

**設定ファイル**: `~/Library/Application Support/Claude/claude_desktop_config.json`

詳しい設定手順は `claude_desktop_config.json.example` を参考にしてください。

```json
{
  "mcpServers": {
    "redmine": {
      "command": "/absolute/path/to/venv/bin/python",
      "args": [
        "/absolute/path/to/src/server.py"
      ],
      "env": {
        "REDMINE_BASE_URL": "...",
        "REDMINE_API_KEY": "...",
        "OPENAI_API_KEY": "..."
      }
    }
  }
}
```

## 📁 プロジェクト構成

- `src/`: ソースコード
  - `redmine_client.py`: Redmine APIクライアント
  - `server.py`: MCPサーバー実装
  - `rag/`: RAG関連ロジック (Embedding, VectorStore)
  - `agents/`: 各種エージェント定義 (Supervisor, RedmineAgent)
  - `graph.py`: LangGraphワークフロー定義
  - `mcp_client/`: サーバーと接続するためのMCPクライアント実装
- `skills/`: Claude Code用スキル定義
- `scripts/`: ユーティリティスクリプト (インデックス作成など)
- `tests/`: テストコード

## 📜 ライセンス

MIT License
