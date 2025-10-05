# GitHub Search Exporter

> 中文版: [README_zh.md](README_zh.md)

Command-line tool powered by the GitHub REST API that searches repositories by keyword and exports up to the first 1,000 results. Results are sorted by star count in descending order by default. Supports CSV, JSON, Excel, multi-format export, and preview-only modes. When no arguments are provided the tool asks for the keyword, result count, language filter, and sort field interactively. Output filenames include a timestamp by default to avoid overwriting previous runs.

## Features

- **Official API**: Uses the GitHub REST API with optional Personal Access Token authentication.
- **Optional authentication**: Anonymous requests by default. Provide `-t/--token` for higher rate limits.
- **Smart pagination and throttling**: Fetches 100 records per page (max 10 pages) with a 2-second delay and displays remaining quota.
- **Multiple output formats**: `csv`, `json`, `excel`, `both` (CSV+JSON), or `all` (CSV+JSON+Excel).
- **Interactive prompts**: Ask for keyword, result count, language, and sort field when flags are omitted.
- **Timestamped output**: Adds `YYYYMMDD_HHMMSS` to filenames automatically (disable with `--no-timestamp`).
- **Rich fields**: Include ranking, description, star/fork counts, language, license, homepage, repository URL, and more.
- **CLI options**: Configure keyword, result count, sort order, output prefix, export format, and destination folder.

## Requirements

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) for dependency management

## Quickstart

```bash
# Install dependencies
uv sync

# Show CLI help
uv run python github_search_exporter.py -h
```

## Usage

```bash
uv run python github_search_exporter.py \
  -q <keyword> \
  -n <result count 1-1000> \
  [-f {preview,csv,json,both,excel,all}] \
  [-l <language filter>] \
  [--sort {stars,forks,updated}] \
  [--order {desc,asc}] \
  [--preview] \
  [--output-dir <directory>] \
  [--no-timestamp] \
  [-t <GitHub Token>] \
  [-o <output prefix>]
```

> Tip: When `-q`, `-n`, `-l`, or `--sort` are omitted in an interactive terminal, the script prompts for each value and uses defaults on empty input. Add `--preview` to display the top 10 rows even when exporting.

### Examples

```bash
# Preview mode: search "ai" and show the top 10 results (default behavior)
uv run python github_search_exporter.py -q ai

# Export 100 results to CSV
uv run python github_search_exporter.py -q "machine learning" -n 100 -f csv -o ml_results

# Export both CSV and JSON
uv run python github_search_exporter.py -q python -n 200 -f both -o python_top_repos

# Export to Excel (handy for filtering later)
uv run python github_search_exporter.py -q ai -l python -n 1000 -f excel -o ai_search_results

# Export all formats (recommended with a token)
uv run python github_search_exporter.py -q "large language model" -n 1000 -f all -t YOUR_TOKEN
```

### Options

| Flag | Description |
| --- | --- |
| `-q, --query` | Keyword to search (required) |
| `-n, --number` | Number of results. Default 10, max 1000 |
| `-f, --format` | Export format: `preview`, `csv`, `json`, `both`, `excel`, `all` |
| `-l, --language` | Optional language filter, e.g. `python`, `go` |
| `--preview` | Print the first 10 results even when exporting |
| `--output-dir` | Destination folder; defaults to `exports/` in the current directory |
| `--no-timestamp` | Do not prepend the timestamp to output filenames |
| `-t, --token` | GitHub Personal Access Token (recommended for large exports) |
| `-o, --output` | Output filename prefix; default `github_search_results` |
| `--sort` | Sort field; default `stars`, optional `forks` or `updated` |
| `--order` | Sort direction; default `desc`, optional `asc` |

## Notes

- The GitHub Search API returns at most 1,000 results; this tool truncates beyond that limit.
- Without a token the rate limit is 60 requests per hour. Exporting 1,000 results needs 10 requests, so using a token is recommended.
- Remaining request quota is displayed after each call. If a 403 occurs, wait or switch tokens.

## Output

- CSV: `utf-8-sig` encoding to improve Excel compatibility.
- JSON: UTF-8 encoding with the full record content.
- Excel: Uses `openpyxl` with a single worksheet containing the same columns as CSV.
- File naming: Defaults to `timestamp_label_q-keyword_lang-language_sort-field-order_nN`, ensuring different queries don’t overwrite each other. Use `-o` to customize or `--no-timestamp` to remove the timestamp.
- Location: Creates an `exports/` folder in the working directory unless `--output-dir` is specified.

## Development

- Run `uv lock` after changing dependencies to refresh the lock file.
- Quick smoke test: `uv run python github_search_exporter.py -q ai -n 10`.

## Contributing

Contributions via Issues or Pull Requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

## License

Released under the [MIT License](LICENSE).

