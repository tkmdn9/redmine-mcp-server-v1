# Phase 4: MCPサーバ実装 - 実装計画

## 目標

これまでに実装したAPIクライアントとRAG機能を、MCP (Model Context Protocol) サーバーとして公開します。これにより、Claude DesktopなどのMCPクライアントからRedmineをシームレスに操作できるようになります。

## 実装内容

### 1. MCPサーバーの実装 (`src/server.py`)

Python MCP SDK (`mcp`) を使用して、サーバーを実装します。

**技術スタック**:
- `mcp` ライブラリ
- `stdio` トランスポート（標準入出力経由で通信）

### 2. ツールの公開

以下の機能をMCPツールとして登録します：

| ツール名 | 機能 | 利用する既存モジュール |
|---------|------|---------------------|
| `redmine_get_issue` | チケット取得 | `src.redmine_client.RedmineClient.get_issue` |
| `redmine_search_issues` | チケット検索 | `src.redmine_client.RedmineClient.search_issues` |
| `redmine_list_projects` | プロジェクト一覧 | `src.redmine_client.RedmineClient.get_projects` |
| `redmine_create_issue` | チケット作成 | `src.redmine_client.RedmineClient.create_issue` |
| `redmine_update_issue` | チケット更新 | `src.redmine_client.RedmineClient.update_issue` |
| `redmine_search_similar` | RAG類似検索 | `src.rag.indexer.Indexer.search` |

### 3. リソースの公開 (オプション)

Redmineの情報をリソースとして直接読み取れるようにします：

- `redmine://projects`: プロジェクト一覧
- `redmine://issues/{id}`: チケット詳細

### 4. 設定ファイルの生成

Claude Desktop用の設定ファイル (`claude_desktop_config.json`) のテンプレートを作成します。

```json
{
  "mcpServers": {
    "redmine": {
      "command": "python",
      "args": [
        "/absolute/path/to/src/server.py"
      ],
      "env": {
        "REDMINE_BASE_URL": "...",
        "REDMINE_API_KEY": "..."
      }
    }
  }
}
```

## 実装ステップ

### Step 1: サーバー起動とツール登録
- `src/server.py` を作成
- `mcp` SDKの初期化
- `redmine_get_issue` ツールの実装と動作確認

### Step 2: 全ツールの実装
- Phase 1のAPIクライアントを使った全ツールを実装
- スキーマ定義 (Pydantic model等)

### Step 3: RAG検索の実装
- `redmine_search_similar` ツールの実装
- 非同期処理の統合

### Step 4: 動作検証
- MCP Inspector を使ったデバッグ
- Claude Desktop での動作確認

## 検証計画

1. **MCP Inspector**: サーバープロセスをInspector経由で起動し、ツール呼び出しをテスト
2. **Claude Desktop**: 設定ファイルを追加し、実際のチャットUIから利用

---
**ステータス**: 計画中 📋
