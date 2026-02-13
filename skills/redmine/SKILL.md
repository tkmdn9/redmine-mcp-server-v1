---
name: Redmine
description: Redmineのチケットやプロジェクト情報を取得・管理する
version: 1.0.0
---

# Redmine Skill

このSkillを使用すると、Redmineのチケットやプロジェクト情報を取得・管理できます。

## 前提条件

環境変数が設定されている必要があります：

```bash
REDMINE_BASE_URL=http://localhost:3000
REDMINE_API_KEY=your-api-key-here
```

## 使用可能なコマンド

### 1. チケット取得

特定のチケットの詳細情報を取得します。

```bash
python redmine_skill.py get-issue <issue_id> [--include journals,attachments]
```

**例**:
```bash
python redmine_skill.py get-issue 123
python redmine_skill.py get-issue 123 --include journals,attachments
```

### 2. チケット検索

条件を指定してチケットを検索します。

```bash
python redmine_skill.py search-issues [OPTIONS]
```

**オプション**:
- `--project <project_id>`: プロジェクトIDで絞り込み
- `--status <status>`: ステータスで絞り込み（open, closed, *）
- `--assigned-to <user_id>`: 担当者IDで絞り込み
- `--query <text>`: キーワード検索
- `--limit <number>`: 取得件数（デフォルト: 25）

**例**:
```bash
python redmine_skill.py search-issues --project 1 --status open --limit 10
python redmine_skill.py search-issues --query "バグ" --limit 5
```

### 3. チケット作成

新しいチケットを作成します。

```bash
python redmine_skill.py create-issue --project <project_id> --subject "<subject>" [OPTIONS]
```

**必須オプション**:
- `--project <project_id>`: プロジェクトID
- `--subject "<text>"`: 件名

**任意オプション**:
- `--description "<text>"`: 説明
- `--tracker <tracker_id>`: トラッカーID（デフォルト: 1）
- `--priority <priority_id>`: 優先度ID（デフォルト: 2）
- `--assigned-to <user_id>`: 担当者ID

**例**:
```bash
python redmine_skill.py create-issue --project 1 --subject "新しいバグ" --description "詳細な説明"
python redmine_skill.py create-issue --project 1 --subject "機能追加" --assigned-to 5
```

### 4. チケット更新

既存のチケットを更新します。

```bash
python redmine_skill.py update-issue <issue_id> [OPTIONS]
```

**オプション**:
- `--notes "<text>"`: 更新コメント
- `--status <status_id>`: ステータスID
- `--assigned-to <user_id>`: 担当者ID
- `--subject "<text>"`: 件名
- `--description "<text>"`: 説明

**例**:
```bash
python redmine_skill.py update-issue 123 --notes "修正完了" --status 5
python redmine_skill.py update-issue 123 --assigned-to 10
```

### 5. プロジェクト一覧取得

すべてのプロジェクトの一覧を取得します。

```bash
python redmine_skill.py list-projects [--limit <number>]
```

**例**:
```bash
python redmine_skill.py list-projects
python redmine_skill.py list-projects --limit 50
```

## Claude Codeでの使用例

このSkillをインストールすると、Claude Codeに自然言語で依頼できます：

**チケット確認**:
```
「Redmineのチケット#123を確認して」
```

**チケット検索**:
```
「プロジェクト1の未完了チケットを一覧表示して」
「バグに関連するチケットを検索して」
```

**チケット作成**:
```
「プロジェクト1に新しいバグチケットを作成して。件名は『ログインエラー』」
```

**チケット更新**:
```
「チケット#123のステータスを完了にして、コメントに『修正完了』と追加して」
```

**プロジェクト確認**:
```
「Redmineのプロジェクト一覧を表示して」
```

## 出力形式

すべてのコマンドはJSON形式で結果を出力します。

**成功時**:
```json
{
  "issue": {
    "id": 123,
    "subject": "バグ修正",
    "status": {"name": "進行中"},
    "assigned_to": {"name": "山田太郎"}
  }
}
```

**エラー時**:
```
Error: リソースが見つかりません: /issues/999.json
```

## トラブルシューティング

### 認証エラー

```
Error: 認証に失敗しました。API Keyを確認してください。
```

→ 環境変数`REDMINE_API_KEY`が正しく設定されているか確認してください。

### チケットが見つからない

```
Error: リソースが見つかりません: /issues/999.json
```

→ 指定したチケットIDが存在するか確認してください。

### 接続エラー

```
Error: リクエストエラー: ...
```

→ `REDMINE_BASE_URL`が正しく、Redmineサーバーが起動しているか確認してください。

## 技術情報

- **実装言語**: Python 3.10+
- **依存ライブラリ**: httpx, python-dotenv
- **非同期処理**: async/await
- **エラーハンドリング**: カスタム例外クラス
