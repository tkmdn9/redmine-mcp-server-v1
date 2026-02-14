# セットアップ & 起動ガイド

このガイドでは、Redmine AIエージェント（Web UI版）を起動するための手順を説明します。

## 0. 最速セットアップ (自動スクリプト)

プロジェクトの構築を自動化するスクリプトを用意しています。仮想環境の作成、依存関係のインストール、Dockerの起動を一括で行います。

### macOS の場合
> [!IMPORTANT]
> フォルダ名にスペースや日本語が含まれる場合、ファイルのドラッグ＆ドロップでは実行に失敗することがあります。以下のコマンドを**コピー＆ペースト**して実行してください。
```bash
bash "setup/setup_mac.sh"
```

### Linux の場合
```bash
bash "setup/setup_linux.sh"
```

実行後、**手順3（環境設定）** に進んでAPIキーを設定してください。

## 1. 前提条件

- **Docker Desktop**: VectorDB (Qdrant) を動かすために必要です。
- **Python 3.10+**: エージェント本体を動かすために必要です。
- **APIキー**: Redmine API Key と OpenAI API Key が必要です。

## 2. 開発環境の構築 (初回・リセット時)

### 仮想環境の作成
プロジェクト専用の分離された実行環境を作成します。

```bash
# 作成 (プロジェクトルートで実行)
python3 -m venv venv
```

### 依存関係のインストール
必要なライブラリを一括でインストールします。

```bash
# 仮想環境の有効化
source venv/bin/activate  # Mac/Linux
# venv\Scripts\activate   # Windows

# インストール
pip install --upgrade pip
pip install -e .
```

### 仮想環境の削除・リセット
環境をやり直したい場合は、ディレクトリごと削除します。

```bash
# 削除
rm -rf venv
```

## 3. 環境のリセット・クリーンアップ

実行中のプロセス停止、Dockerコンテナの削除、仮想環境の破棄を一括で行いたい場合は、以下のスクリプトを実行してください。

### macOS の場合
```bash
bash "setup/cleanup_mac.sh"
```

### Linux の場合
```bash
bash "setup/cleanup_linux.sh"
```

## 4. 準備 (環境設定)

プロジェクトルートにある `.env` ファイルに、必要な情報を設定してください。

```bash
cp .env.example .env
# .env をエディタで開き、以下の項目を入力
# REDMINE_BASE_URL=...
# REDMINE_API_KEY=...
# OPENAI_API_KEY=...
```

## 4. 起動手順

以下の手順に沿ってシステムを起動してください。

### ステップ 1: VectorDB (Qdrant) の起動
Dockerを使用してベクトルデータベースをバックグラウンドで起動します。

```bash
docker-compose up -d
```

### ステップ 2: チケットのインデックス作成 (初回のみ)
Redmineの情報をベクトル化してデータベースに登録します。

```bash
./venv/bin/python scripts/index_redmine.py
```

### ステップ 3: Webサーバーの起動
FastAPIサーバーを起動します。

```bash
./venv/bin/python app.py
```

## 5. 画面へのアクセス

サーバーが起動したら、ブラウザで以下のURLにアクセスしてください。

**[http://localhost:8000](http://localhost:8000)**

## 6. (補足) その他の利用方法

### CLI (コマンドライン) で試す
```bash
./venv/bin/python main_agent.py
```

### デバッグモード (推論ログ表示)
```bash
./venv/bin/python src/test_agent_flow.py
```
