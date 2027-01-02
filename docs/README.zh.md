# Release Scope

[English](../README.md) · [한국어](README.ko.md) · [日本語](README.ja.md)

[![GitHub stars](https://img.shields.io/github/stars/lsszz2100/release-scope?style=social)](https://github.com/lsszz2100/release-scope/stargazers)

用于发布前检查 Git 暂存内容的轻量工具。检测常见密钥格式、敏感文件名以及需要人工审查的文件。无需外部依赖，不输出检测到的凭据值。

```sh
pipx install git+https://github.com/lsszz2100/release-scope
git add README.md
release-scope --json
```

同时检查个人信息：韩国、中国大陆、台湾、日本和美国的身份号码，银行卡号，韩国、日本、中国大陆的手机号，以及用户目录路径。通过校验码、出生日期和附近的关键词减少误报。邮箱地址仅在使用 `--emails` 时检查。无法识别姓名和住址。

退出码 0 表示未检测到问题，1 表示需要审查，2 表示检查失败。仍需审查历史提交、依赖关系及代码。

## 检查范围

| 命令 | 范围 |
| --- | --- |
| `release-scope` | 暂存区快照——下一次提交将要发布的内容 |
| `release-scope --range origin/main..HEAD` | 在提交范围内改动的文件，从末端提交的树中读取——即将合并的分支或 Pull Request |
| `release-scope --all` | `HEAD` 跟踪的所有文件——把私有仓库转为公开前运行一次 |

`--range` 接受 `A..B`（比较两个端点）和 `A...B`（从合并基点比较）。所有模式都会跳过已删除的路径，只检查新增、复制、修改、重命名和类型变更的路径。

### 提交前钩子

```sh
release-scope --install-hook      # 写入 .git/hooks/pre-commit 并赋予可执行权限
release-scope --uninstall-hook    # 只删除本工具安装的钩子
```

钩子会对暂存快照运行 `release-scope`，一旦发现问题就阻止提交（退出码 1）。由其他工具创建的 `pre-commit` 钩子不会被改动，命令以退出码 2 结束；加上 `--force` 会把原钩子保存为 `pre-commit.pre-release-scope` 后再安装 release-scope 钩子。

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

测试用临时仓库现已隔离 Git 全局配置，原先因钩子失败的 9 项测试均已通过。

```sh
python3 -m unittest discover -s tests
```

## Git index / HEAD

在源码仓库中没有暂存文件时，第一条命令检查零条路径，第二条仍检查 HEAD 中的所有跟踪路径。

~~~sh
python3 release_scope.py
python3 release_scope.py --all
~~~

### 暂存文件 (main)

在子目录中运行时，默认检查仍覆盖整个仓库的暂存文件。路径相对于仓库根目录。

```sh
python3 "$(git rev-parse --show-toplevel)/release_scope.py"
```

⭐ 如果 Release Scope 在发布前帮你挡住了问题，欢迎给仓库点个 [Star](https://github.com/lsszz2100/release-scope/stargazers)，也欢迎 Issue 和建议。
