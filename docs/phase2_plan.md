# Phase 2: Skills実装 - 実装計画

## 目標

Phase 1で構築したRedmine APIクライアントを、Claude Code Skillsとして利用可能にします。

## Claude Code Skillsとは

Claude Codeが特定のタスクを実行するために使用できる、カスタムツールです。

**仕組み**:
1. `~/.antigravity/skills/`ディレクトリにSkillを配置
2. `SKILL.md`でClaude Codeに使い方を指示
3. スクリプトでコマンドライン実行可能に
4. Claude Codeが自然言語から適切なコマンドを生成

## 実装内容

### 1. ディレクトリ構造

```
~/.antigravity/skills/redmine/
├── SKILL.md                # Claude Codeへの指示書
├── redmine_skill.py        # コマンドラインインターフェース
└── requirements.txt        # 依存関係
```

または、プロジェクト内に作成してシンボリックリンク:

```
20260212_RedmineMCP_v1/
├── skills/
│   └── redmine/
│       ├── SKILL.md
│       ├── redmine_skill.py
│       └── requirements.txt
└── (既存のファイル)
```

### 2. SKILL.md の設計

**フロントマター**（YAML形式）:
```yaml
---
name: Redmine
description: Redmineのチケットやプロジェクト情報を取得・管理する
version: 1.0.0
---
```

**本文**（Markdown形式）:
- Skillの概要
- 使用可能なコマンド一覧
- 使用例
- 環境変数の設定方法

### 3. redmine_skill.py の設計

**機能**:
- コマンドライン引数のパース
- Phase 1のRedmineClientを使用
- 結果をJSON形式で出力

**コマンド例**:
```bash
# チケット取得
python redmine_skill.py get-issue 123

# チケット検索
python redmine_skill.py search-issues --project=1 --status=open --limit=10

# チケット作成
python redmine_skill.py create-issue --project=1 --subject="バグ報告" --description="詳細"

# チケット更新
python redmine_skill.py update-issue 123 --notes="修正完了" --status=5

# プロジェクト一覧
python redmine_skill.py list-projects
```

**実装方針**:
- `argparse`でコマンドライン引数を処理
- サブコマンド方式（get-issue, search-issues等）
- 非同期処理を`asyncio.run()`でラップ
- エラーは標準エラー出力、結果は標準出力

### 4. Claude Codeからの使用イメージ

ユーザーがClaude Codeに以下のように依頼:

```
「Redmineのチケット#123を確認して」
```

Claude Codeが内部で実行:

```bash
python ~/.antigravity/skills/redmine/redmine_skill.py get-issue 123
```

結果を解釈してユーザーに返答:

```
チケット#123の情報:
件名: ログイン機能のバグ修正
ステータス: 進行中
担当者: 山田太郎
説明: ログイン時にエラーが発生する問題を修正する
```

## 実装ステップ

### Step 1: ディレクトリ作成

```bash
mkdir -p skills/redmine
```

### Step 2: SKILL.md作成

- Skillの説明
- コマンド一覧
- 使用例

### Step 3: redmine_skill.py実装

- コマンドライン引数パーサー
- 各コマンドの実装
- エラーハンドリング

### Step 4: requirements.txt作成

```
../../  # プロジェクトルートを参照
```

### Step 5: テスト

```bash
# コマンドラインから直接実行
python skills/redmine/redmine_skill.py get-issue 1

# Claude Code Skillsディレクトリにリンク
ln -s $(pwd)/skills/redmine ~/.antigravity/skills/redmine
```

### Step 6: 単体テスト作成

```
tests/test_redmine_skill.py
```

## 技術的な考慮事項

### 1. 環境変数の扱い

Skillスクリプトは、プロジェクトルートの`.env`を読み込む必要があります:

```python
import os
from pathlib import Path
from dotenv import load_dotenv

# プロジェクトルートの.envを読み込み
project_root = Path(__file__).parent.parent.parent
load_dotenv(project_root / ".env")
```

### 2. 相対インポートの問題

Skillスクリプトから`src/redmine_client.py`をインポート:

```python
import sys
from pathlib import Path

# プロジェクトルートをパスに追加
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.redmine_client import RedmineClient
```

### 3. 出力形式

- 成功時: JSON形式で標準出力
- エラー時: エラーメッセージを標準エラー出力
- 終了コード: 成功=0, エラー=1

```python
import json
import sys

try:
    result = await client.get_issue(issue_id)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0)
except Exception as e:
    print(f"Error: {e}", file=sys.stderr)
    sys.exit(1)
```

## 検証計画

### 1. コマンドライン実行テスト

```bash
# 各コマンドが正常に動作するか
python skills/redmine/redmine_skill.py get-issue 1
python skills/redmine/redmine_skill.py search-issues --project=1
python skills/redmine/redmine_skill.py list-projects
```

### 2. Claude Code統合テスト

```bash
# Skillsディレクトリにリンク
ln -s $(pwd)/skills/redmine ~/.antigravity/skills/redmine

# Claude Codeで試す
「Redmineのチケット#1を確認して」
```

### 3. エラーハンドリングテスト

```bash
# 存在しないチケット
python skills/redmine/redmine_skill.py get-issue 99999

# 不正なパラメータ
python skills/redmine/redmine_skill.py get-issue abc
```

## 期待される成果

Phase 2完了後:

1. ✅ コマンドラインからRedmine操作が可能
2. ✅ Claude Codeから自然言語でRedmine操作が可能
3. ✅ エラーハンドリングが適切に動作
4. ✅ ドキュメントが整備されている

## 次のステップ（Phase 3）

Phase 2完了後、Phase 3でRAG（検索拡張生成）機能を追加します:

- ベクトルDB（Qdrant等）の設定
- チケット内容のEmbedding化
- 自然言語でのチケット検索

---

**作成日**: 2026-02-13  
**ステータス**: 計画中 📋
