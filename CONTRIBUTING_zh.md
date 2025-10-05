# 贡献指南

> English version: [CONTRIBUTING.md](CONTRIBUTING.md)

感谢你对 GitHub 搜索结果导出工具的关注!欢迎通过以下方式参与项目建设:

## 快速开始

1. Fork 仓库并克隆到本地。
2. 安装依赖:
   ```bash
   uv sync
   ```
3. 运行示例命令确认功能正常:
   ```bash
   uv run python github_search_exporter.py -q ai -n 10
   ```

## 开发规范

- 使用 Python 3.12 及以上版本。
- 遵循 PEP 8 编码风格,建议开启编辑器的格式化与静态检查工具。
- 对新增或变更的功能补充文档与必要的测试/演示代码。

## 提交合并请求

1. 为每个功能或修复创建独立分支。
2. 在提交信息中简要描述变更意图。
3. 确保 `uv lock` 与 `pyproject.toml` 同步(如有依赖变更)。
4. 如果调整了 CLI 行为,请更新 `README.md` 和相关示例。

## 问题反馈

在提交 Issue 时,建议包含:

- 重现步骤或示例命令
- 预期行为与实际行为
- 运行环境(操作系统、Python 版本等)
- 如有报错,请附上完整堆栈信息

期待你的贡献,让工具更好用!
