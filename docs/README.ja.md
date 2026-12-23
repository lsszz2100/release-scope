# Release Scope

[English](../README.md) · [한국어](README.ko.md) · [简体中文](README.zh.md)

Git の公開前にステージ済みの内容を検査する軽量ツールです。秘密鍵などのパターン、機密ファイル名、手動確認が必要なファイルを報告します。外部依存関係はなく、検出した認証情報の値は出力しません。

```sh
git add README.md
python /path/to/release-scope/release_scope.py --json
```

終了コード 0 は検出なし、1 は確認が必要、2 は検査エラーです。履歴、個人情報、依存関係の確認とコードレビューも必要です。

[変更履歴](../CHANGELOG.md)
