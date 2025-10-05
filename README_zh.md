# GitHub 搜索结果导出工具

> English version: [README.md](README.md)

一个使用 GitHub REST API 的命令行工具,可按关键词搜索仓库并导出前 1000 条结果。默认按 star 数量降序排序,支持 CSV、JSON、Excel 以及仅预览等多种输出方式。若未指定参数,运行时会提示输入关键词、结果数量、语言过滤与排序字段,方便交互式使用。导出文件默认自动追加时间戳,避免覆盖历史数据。

## 功能特性

- **官方 API**: 调用 GitHub REST API,支持可选的 Personal Access Token 认证。
- **可选认证**: 默认以匿名方式请求,如需更高的速率限制可通过 `-t/--token` 提供个人访问令牌。
- **智能分页与限流**: 每页 100 条,最多 10 页,请求间隔 2 秒,自动显示剩余配额。
- **多格式导出**: 支持 `csv`、`json`、`excel`、`both`(CSV+JSON) 和 `all`(三种格式)。
- **交互提示**: 终端运行时自动询问关键词、数量、语言、排序字段,回车可接受默认值。
- **时间戳输出**: 导出文件默认追加 `YYYYMMDD_HHMMSS` 时间戳,可通过 `--no-timestamp` 关闭。
- **丰富字段**: 导出仓库排名、描述、star/fork 数、语言、开源协议、主页、仓库地址等信息。
- **命令行参数**: 可配置关键词、数量、排序方式、输出文件前缀与导出格式。

## 环境要求

- Python 3.12 及以上
- [uv](https://github.com/astral-sh/uv) (用于依赖管理)

## 快速开始

```bash
# 安装依赖
uv sync

# 查看命令行帮助
uv run python github_search_exporter.py -h
```

## 使用方法

```bash
uv run python github_search_exporter.py \
  -q <关键词> \
  -n <结果数量 1-1000> \
  [-f {preview,csv,json,both,excel,all}] \
  [-l <语言过滤>] \
  [--sort {stars,forks,updated}] \
  [--order {desc,asc}] \
  [--preview] \
  [--output-dir <输出目录>] \
  [--no-timestamp] \
  [-t <GitHub Token>] \
  [-o <输出文件前缀>]
```

> 提示: 在交互式终端省略 `-q`、`-n`、`-l` 或 `--sort` 时,脚本会逐项提示输入,直接回车可接受默认值。若希望导出时仍查看前 10 条预览,可添加 `--preview` 参数。

### 常用示例

```bash
# 预览模式: 搜索 "ai" 并展示前 10 条(默认行为)
uv run python github_search_exporter.py -q ai

# 导出 100 条结果到 CSV
uv run python github_search_exporter.py -q "machine learning" -n 100 -f csv -o ml_results

# 同时导出 CSV 和 JSON
uv run python github_search_exporter.py -q python -n 200 -f both -o python_top_repos

# 导出 Excel 文件(适合后续筛选)
uv run python github_search_exporter.py -q ai -l python -n 1000 -f excel -o ai_search_results

# 一次导出三种格式(建议配合 Token 使用)
uv run python github_search_exporter.py -q "large language model" -n 1000 -f all -t YOUR_TOKEN
```

### 参数说明

| 参数 | 说明 |
| --- | --- |
| `-q, --query` | 搜索关键词(必填) |
| `-n, --number` | 结果数量,默认 10,最大 1000 |
| `-f, --format` | 导出格式: `preview`、`csv`、`json`、`both`、`excel`、`all` |
| `-l, --language` | 语言过滤(可选),例如 `python`、`go` |
| `--preview` | 导出时仍打印前 10 条预览 |
| `--output-dir` | 指定导出目录,默认在当前目录创建 `exports/` |
| `--no-timestamp` | 不在输出文件名前追加时间戳 |
| `-t, --token` | GitHub Personal Access Token,推荐在导出大量数据时使用 |
| `-o, --output` | 导出文件名前缀,默认 `github_search_results` |
| `--sort` | 排序字段,默认 `stars`,可选 `forks` 或 `updated` |
| `--order` | 排序方向,默认 `desc`,可选 `asc` |

## 注意事项

- GitHub 搜索 API 最多返回 1000 条结果,工具会自动截断。
- 未使用 Token 时速率限制为每小时 60 次请求,导出 1000 条数据需要 10 次请求,建议使用 Token。
- 运行时会显示剩余请求数,如遇到 403 可稍后重试或更换 Token。

## 输出说明

- CSV: `utf-8-sig` 编码,方便 Excel 打开。
- JSON: UTF-8 编码,保留所有字段。
- Excel: 使用 `openpyxl`,工作簿内仅包含一个工作表,字段同 CSV。
- 文件命名: 默认生成 `时间戳_标签_q-关键词_lang-语言_sort-排序_order-方向_n数量` 的文件前缀,确保不同查询不会互相覆盖; 可用 `-o` 自定义标签,用 `--no-timestamp` 去掉时间戳。
- 存放位置: 未指定时会在程序运行目录下自动创建 `exports/` 文件夹存放导出结果。

## 开发与测试

- 修改依赖后可运行 `uv lock` 更新锁文件。
- 可通过 `uv run python github_search_exporter.py -q ai -n 10` 快速验证功能。

欢迎根据业务需求扩展字段或增加更多导出格式。

## 贡献

欢迎通过 Issue 或 Pull Request 参与改进。更多信息请查看 [CONTRIBUTING_zh.md](CONTRIBUTING_zh.md)。

## 许可协议

本项目基于 [MIT License](LICENSE) 开源。

