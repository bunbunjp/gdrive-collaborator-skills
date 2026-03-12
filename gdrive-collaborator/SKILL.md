---
name: gdrive-collaborator
description: Google Drive上の資料探索、更新日時確認、Googleドキュメントコメント取得を行う際に使います。rcloneでDriveを調査し、必要時のみ補助スクリプトでコメント一覧を取得します。
---

# Google Drive Collaborator

Google Drive 上の資料を確認し、必要に応じて Google ドキュメントのコメントを取得するスキルです。Codex と Gemini CLI のどちらでも使えるよう、手順は汎用的に保っています。

## 使う場面

- Google Drive 内の資料が最新か確認したい場合
- ファイル名や更新日時で資料を探索したい場合
- Google ドキュメント上のコメントと返信を一覧化したい場合

## 基本ワークフロー

1. `rclone` が利用可能か確認します。
2. `rclone` でディレクトリやファイルを探索します。
3. コメント取得が必要なときだけ `scripts/get_gdoc_comments.py` を使います。

## 事前確認

`<REMOTE>` は各環境の `rclone` remote 名に置き換えます。`gdrive` とは限りません。

```bash
rclone listremotes
```

対象 remote が見えていることを確認します。

## Drive の探索

### ディレクトリ構造の確認

```bash
rclone lsf <REMOTE>: --dir-slash
```

### ファイル検索

```bash
rclone lsf <REMOTE>: --recursive --include "*検索ワード*"
```

### 更新日時を含む詳細確認

```bash
rclone lsl <REMOTE>:path/to/file
```

## Google ドキュメントのコメント取得

このスキルには [`scripts/get_gdoc_comments.py`](scripts/get_gdoc_comments.py) を同梱しています。

### 推奨実行方法

アクセストークンはコマンド引数では受け付けず、一時的な環境変数で渡します。

```bash
export GDRIVE_ACCESS_TOKEN="..."
python3 scripts/get_gdoc_comments.py <FILE_ID>
unset GDRIVE_ACCESS_TOKEN
```

JSON が必要な場合は次を使います。

```bash
python3 scripts/get_gdoc_comments.py <FILE_ID> --format json
```

`<FILE_ID>` は Google ドキュメント URL `https://docs.google.com/document/d/<ID>/edit` の `<ID>` です。

## セキュリティ上の注意

- アクセストークンや `rclone config dump` の出力は、会話ログ、Issue、コミット、公開資料に貼り付けないでください。
- アクセストークンは一時環境変数で扱い、利用後は `unset GDRIVE_ACCESS_TOKEN` で破棄する前提にします。
- `rclone` remote 名、社内フォルダ名、ファイル ID には業務情報が含まれる場合があります。公開資料では匿名化してください。
- コメント本文には顧客名、担当者名、未公開仕様が含まれる場合があります。外部共有前に内容確認が必要です。

## 補足

- Google Drive API の権限設定によってはコメント取得に失敗します。
- 大量のコメントがある場合でも、スクリプト側でページングしながら取得します。
