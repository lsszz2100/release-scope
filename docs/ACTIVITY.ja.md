# 活動履歴

[English](ACTIVITY.md) · [한국어](ACTIVITY.ko.md) · [简体中文](ACTIVITY.zh.md)

- 2026-12-23: ステージ内容の検査、認証情報を伏せた報告、多言語ドキュメントを初公開。ローカル単体テスト6件に合格。

- 2026-12-24 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) · 空行の後の認証情報の行番号を修正しました。 テスト16件合格 (LF, CRLF).

- 2026-12-25 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — 各ルールで前回の一致位置から改行を数えるようにしました。全21件のテストに合格しました。

- 2026-12-26 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — シェルの `export` に続く引用符付きの認証情報の代入を検出。テスト22件に合格。

- 2026-12-27 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — UTF-8 BOM 直後の認証情報を見逃す問題を修正しました。全23件のテストに合格しました。

- 2026-12-28 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — CR・CRLF・LF 混在時の認証情報の検出漏れと行番号のずれを修正。全24件のテストに合格。

- 2026-12-29 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — v0.3.0: コミット範囲 `--range A..B`・`A...B` と `--all` 検査モード、`--install-hook`・`--uninstall-hook` コミット前フック、サブディレクトリからのリポジトリ相対パスを追加。全34件のテストに合格。

- 2026-12-31 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — テスト用の一時リポジトリで Git のグローバル設定を分離し、フックで失敗した9件が通りました。 31件成功、3件スキップ.

- 2027-01-01 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/release_scope.py) — HEAD の全追跡パスを変更パスと表示する誤りを修正しました。 unittest ✅ 31 · ⏭ 3 (Hypothesis)

- 2027-01-02 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — サブディレクトリから実行しても、既定の検査はリポジトリ全体のステージ済みファイルを対象にします。パスはルートからの相対表記です。 unittest ✅ 32 · ⏭ 3 (Hypothesis)
