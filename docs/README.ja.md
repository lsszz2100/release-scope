# Release Scope

[English](../README.md) · [한국어](README.ko.md) · [简体中文](README.zh.md)

[![GitHub stars](https://img.shields.io/github/stars/lsszz2100/release-scope?style=social)](https://github.com/lsszz2100/release-scope/stargazers)

Git の公開前にステージ済みの内容を検査する軽量ツールです。秘密鍵などのパターン、機密ファイル名、手動確認が必要なファイルを報告します。外部依存関係はなく、検出した認証情報の値は出力しません。

```sh
pipx install git+https://github.com/lsszz2100/release-scope
git add README.md
release-scope --json
```

個人情報も検査します。韓国・中国・台湾・日本（マイナンバー）・米国の ID 番号、カード番号、韓国・日本・中国の携帯電話番号、ホームフォルダーのパスを検出します。チェックディジット、生年月日、周辺のキーワードで誤検出を減らします。メールアドレスは `--emails` を付けたときだけ検査します。氏名と住所は検出できません。

終了コード 0 は検出なし、1 は確認が必要、2 は検査エラーです。履歴、依存関係の確認とコードレビューも必要です。

## 検査の対象

| コマンド | 範囲 |
| --- | --- |
| `release-scope` | ステージ済みスナップショット — 次のコミットに入る内容 |
| `release-scope --range origin/main..HEAD` | コミット範囲で変わったファイルを末尾コミットのツリーから読み取り検査 — これからマージするブランチ・PR |
| `release-scope --all` | `HEAD` が追跡するすべてのファイル — 非公開リポジトリを公開する前に一度実行 |

`--range` は `A..B`（両端を比較）と `A...B`（マージベースから比較）を受け付けます。削除されたパスはどのモードでも除外し、追加・コピー・変更・リネーム・タイプ変更されたパスを検査します。

### コミット前フック

```sh
release-scope --install-hook      # .git/hooks/pre-commit を書き込み、実行権限を付与
release-scope --uninstall-hook    # このツールがインストールしたフックだけを削除
```

フックはステージ済みのスナップショットに `release-scope` を実行し、検出があればコミットを止めます（終了コード 1）。release-scope が作成していない `pre-commit` フックは変更せず、終了コード 2 で終了します。`--force` を付けると既存フックを `pre-commit.pre-release-scope` に保存してから新しいフックをインストールします。

[変更履歴](../CHANGELOG.md)

[Release Ready Kit · Git のステージングを試す（英語・韓国語）](kit.md)

## ステージした行番号の確認 (main)

```sh
pipx install git+https://github.com/lsszz2100/release-scope@main
mkdir scope-demo && cd scope-demo && git init -q
printf 'header\n\n  password = "%s"\n' synthetic > sample.txt
git add sample.txt
release-scope --json
```

`literal-credential` → `sample.txt` · `"line": 3` · `exit 1`

同じ行を追加して再度ステージすると、3行目と4行目が報告されます。

```sh
last=$(tail -n 1 sample.txt)
echo "$last" >> sample.txt
git add sample.txt
release-scope --json
```

### Shell · `export`

一時リポジトリで最新の main 版を実行すると、1行目に1件検出し、終了コードは1になります。

```sh
printf 'export API_KEY="%012d"\n' 0 > sample.sh
git add sample.sh
release-scope --json
```

### UTF-8 BOM · main

main からインストールした CLI を一時的な Git リポジトリで実行します。1 行目で 1 件検出し、終了コードは 1 です。

```sh
printf '\357\273\277password="%012d"\n' 0 > sample.ini
git add sample.ini
release-scope --json
```

### CR / CRLF / LF · main

仮想環境で main から `python3 -m pip install .` を実行し、空の Git リポジトリで試してください。2行目と4行目が表示され、終了コードは1です。

```sh
printf 'header\rpassword="%012d"\r\n\npassword="%012d"\n' 0 0 > sample.ini
git add sample.ini
release-scope --json
```

テスト用の一時リポジトリで Git のグローバル設定を分離し、フックで失敗した9件が通りました。

```sh
python3 -m unittest discover -s tests
```

## Git index / HEAD

ソースリポジトリでステージしたファイルがなければ最初のコマンドは 0 件、次のコマンドは HEAD の全追跡パスを検査します。

~~~sh
python3 release_scope.py
python3 release_scope.py --all
~~~

### ステージ済みファイル (main)

サブディレクトリから実行しても、既定の検査はリポジトリ全体のステージ済みファイルを対象にします。パスはルートからの相対表記です。

```sh
python3 "$(git rev-parse --show-toplevel)/release_scope.py"
```

⭐ Release Scope が公開前のミスを防いだら、リポジトリに [Star](https://github.com/lsszz2100/release-scope/stargazers) をお願いします。Issue やアイデアも歓迎です。
