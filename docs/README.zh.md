# Release Scope

[English](../README.md) · [한국어](README.ko.md) · [日本語](README.ja.md)

用于发布前检查 Git 暂存内容的轻量工具。检测常见密钥格式、敏感文件名以及需要人工审查的文件。无需外部依赖，不输出检测到的凭据值。

```sh
git add README.md
python /path/to/release-scope/release_scope.py --json
```

退出码 0 表示未检测到问题，1 表示需要审查，2 表示检查失败。仍需审查历史提交、个人信息、依赖关系及代码。

[更新记录](../CHANGELOG.md)
