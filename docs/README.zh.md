# Release Scope

[English](../README.md) · [한국어](README.ko.md) · [日本語](README.ja.md)

用于发布前检查 Git 暂存内容的轻量工具。检测常见密钥格式、敏感文件名以及需要人工审查的文件。无需外部依赖，不输出检测到的凭据值。

```sh
pipx install git+https://github.com/lsszz2100/release-scope
git add README.md
release-scope --json
```

同时检查个人信息：韩国、中国大陆、台湾、日本和美国的身份号码，银行卡号，韩国、日本、中国大陆的手机号，以及用户目录路径。通过校验码、出生日期和附近的关键词减少误报。邮箱地址仅在使用 `--emails` 时检查。无法识别姓名和住址。

退出码 0 表示未检测到问题，1 表示需要审查，2 表示检查失败。仍需审查历史提交、依赖关系及代码。

[更新记录](../CHANGELOG.md)

[Release Ready Kit · 体验 Git 暂存区实验（英语和韩语）](kit.md)

## 核对暂存文件的行号 (main)

```sh
pipx install git+https://github.com/lsszz2100/release-scope@main
mkdir scope-demo && cd scope-demo && git init -q
printf 'header\n\n  password = "%s"\n' synthetic > sample.txt
git add sample.txt
release-scope --json
```

`literal-credential` → `sample.txt` · `"line": 3` · `exit 1`

追加相同的一行并再次暂存，报告应标出第 3 行和第 4 行。

```sh
last=$(tail -n 1 sample.txt)
echo "$last" >> sample.txt
git add sample.txt
release-scope --json
```

### Shell · `export`

在临时仓库中运行最新 main 版，预期在第 1 行发现 1 项，退出码为 1。

```sh
printf 'export API_KEY="%012d"\n' 0 > sample.sh
git add sample.sh
release-scope --json
```

### UTF-8 BOM · main

在临时 Git 仓库中使用从 main 安装的 CLI。预期在第 1 行报告一项，退出码为 1。

```sh
printf '\357\273\277password="%012d"\n' 0 > sample.ini
git add sample.ini
release-scope --json
```

### CR / CRLF / LF · main

在虚拟环境中从 main 源码目录运行 `python3 -m pip install .`，然后在空 Git 仓库中测试。应报告第 2 和第 4 行，退出码为 1。

```sh
printf 'header\rpassword="%012d"\r\n\npassword="%012d"\n' 0 0 > sample.ini
git add sample.ini
release-scope --json
```
