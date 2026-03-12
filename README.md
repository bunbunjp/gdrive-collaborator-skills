# gdrive-collaborator-skills

このリポジトリでは、配布対象の skill を `gdrive-collaborator/` 配下に置いています。インストール時はそのディレクトリだけをコピーする前提です。

`gdrive-collaborator` は、Google Drive 上のファイル探索と Google ドキュメントのコメント取得を支援する skill です。`rclone` で Drive を確認し、必要な場合のみ補助スクリプトでコメントを取得します。

## Features

- Google Drive 内のディレクトリ・ファイル探索
- 更新日時を含むファイル情報の確認
- Google ドキュメントのコメントと返信の取得

## Requirements

- macOS
- `rclone`
- Google Drive に接続できる `rclone` remote
- コメント取得時に利用できる Google Drive API のアクセストークン

remote 名は固定ではありません。`gdrive` 以外でも利用できます。

## Install

### Codex

```bash
git clone https://github.com/bunbunjp/gdrive-collaborator-skills.git
cd gdrive-collaborator-skills
mkdir -p ~/.codex/skills
cp -R ./gdrive-collaborator ~/.codex/skills/gdrive-collaborator
```

Codex を再起動してください。

### Gemini CLI

```bash
git clone https://github.com/bunbunjp/gdrive-collaborator-skills.git
cd gdrive-collaborator-skills
gemini skill install ./gdrive-collaborator
```

## rclone Setup

### 1. Install rclone

```bash
brew install rclone
rclone version
```

### 2. Create a Google Drive remote

```bash
rclone config
```

設定時は次を選択します。

- 新しい remote を作成する
- remote 名を決める
- storage type に `drive` を選ぶ
- 独自の GCP アプリを使わない場合は `client_id` と `client_secret` を空欄のまま進める
- ブラウザ認証を完了する

設定後は次で remote を確認できます。

```bash
rclone listremotes
```

### 3. Verify

```bash
rclone lsf <REMOTE>: --dir-slash
```

## When GCP setup is needed

通常利用では、`rclone` 標準の OAuth クライアントで十分です。独自の GCP 設定は必須ではありません。

独自の GCP プロジェクトを使うのは、主に次のような場合です。

- 自社管理の OAuth クライアントを使いたい場合
- 組織のポリシーや監査要件がある場合
- `client_id` / `client_secret` を自前で管理したい場合

## Usage

### Browse files

```bash
rclone lsf <REMOTE>: --dir-slash
rclone lsf <REMOTE>: --recursive --include "*keyword*"
rclone lsl <REMOTE>:path/to/file
```

### Fetch Google Docs comments

アクセストークンはコマンド引数では受け付けず、一時的な環境変数でのみ渡します。

```bash
cd gdrive-collaborator
export GDRIVE_ACCESS_TOKEN="..."
python3 scripts/get_gdoc_comments.py <FILE_ID>
unset GDRIVE_ACCESS_TOKEN
```

JSON 形式で出力する場合:

```bash
cd gdrive-collaborator
python3 scripts/get_gdoc_comments.py <FILE_ID> --format json
```

`<FILE_ID>` は Google ドキュメント URL の `/d/<ID>/` 部分です。

## Security Notes

- アクセストークンや `rclone config dump` の出力は共有しないでください
- remote 名、フォルダ名、ファイル ID、コメント本文には業務情報が含まれる場合があります
- 作業中に生成した JSON やテキスト出力は Git に含めないでください
