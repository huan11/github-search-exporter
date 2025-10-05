# Contributing Guide

> 中文版: [CONTRIBUTING_zh.md](CONTRIBUTING_zh.md)

Thank you for your interest in GitHub Search Exporter! We welcome contributions and encourage you to get involved through the steps below.

## Quick Start

1. Fork the repository and clone it locally.
2. Install dependencies:
   ```bash
   uv sync
   ```
3. Run a sample command to confirm everything works:
   ```bash
   uv run python github_search_exporter.py -q ai -n 10
   ```

## Development Guidelines

- Use Python 3.12 or newer.
- Follow PEP 8 style conventions; enable formatters and linters in your editor when possible.
- Document new or changed functionality and add tests or demo commands when appropriate.

## Submitting Changes

1. Create a dedicated branch for each feature or fix.
2. Write concise commit messages that describe the intent of the change.
3. Run `uv lock` to refresh the lock file whenever dependencies change.
4. Update `README.md` (and localized docs) when CLI behaviour or options change.

## Reporting Issues

When opening an issue, please include:

- Steps or commands to reproduce the problem
- Expected behaviour vs. actual behaviour
- Environment details (OS, Python version, etc.)
- Any relevant error messages or stack traces

We appreciate your help in making the tool better for everyone!

