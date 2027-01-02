# 活动记录

[English](ACTIVITY.md) · [한국어](ACTIVITY.ko.md) · [日本語](ACTIVITY.ja.md)

- 2026-12-23：首次发布 Git 暂存检查、凭据脱敏报告和多语言文档。6 项本地单元测试全部通过。

- 2026-12-24 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) · 修正了空行后凭据的行号。 16 项测试通过 (LF, CRLF).

- 2026-12-25 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — 每条规则都从上次匹配的位置开始计算换行符。21 项测试全部通过。

- 2026-12-26 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — 检测 shell 的 `export` 后用引号括起的凭据赋值。22 项测试全部通过。

- 2026-12-27 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — 修复了 UTF-8 BOM 后首行凭据漏报的问题。全部 23 项测试通过。

- 2026-12-28 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — 修复了混用 CR、CRLF 和 LF 时的凭据漏报和行号错误。全部 24 项测试通过。

- 2026-12-29 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — v0.3.0：新增提交范围 `--range A..B`·`A...B` 和 `--all` 检查模式、`--install-hook`·`--uninstall-hook` 提交前钩子、子目录下使用仓库相对路径。全部 34 项测试通过。

- 2026-12-31 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — 测试用临时仓库现已隔离 Git 全局配置，原先因钩子失败的 9 项测试均已通过。 31 项通过，3 项跳过.

- 2027-01-01 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/release_scope.py) — 修正了将 HEAD 全部跟踪路径误标为已更改路径的问题。 unittest ✅ 31 · ⏭ 3 (Hypothesis)

- 2027-01-02 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — 在子目录中运行时，默认检查仍覆盖整个仓库的暂存文件。路径相对于仓库根目录。 unittest ✅ 32 · ⏭ 3 (Hypothesis)
