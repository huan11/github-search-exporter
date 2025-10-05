#!/usr/bin/env python3
"""
GitHub 搜索结果导出工具
使用 GitHub REST API 安全地获取搜索结果并导出
"""

import argparse
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd
import requests


def sanitize_component(value: Optional[str], fallback: str, max_length: int = 50) -> str:
    """Sanitize text for safe filename components."""
    if value is None:
        value = ""
    value = value.strip().lower()
    if not value:
        value = fallback
    value = re.sub(r"\s+", "-", value, flags=re.UNICODE)
    value = re.sub(r"[^\w-]", "", value, flags=re.UNICODE)
    value = value.strip("-_") or fallback
    if len(value) > max_length:
        value = value[:max_length].rstrip("-_") or fallback
    return value


def build_output_prefix(args) -> str:
    """Construct output filename prefix using search parameters."""
    components = []

    if not args.no_timestamp:
        components.append(datetime.now().strftime("%Y%m%d_%H%M%S"))

    base_label = args.output if args.output else "github_search_results"
    components.append(sanitize_component(base_label, "github_search_results"))

    components.append(f"q-{sanitize_component(args.query, 'query')}")

    lang_component = sanitize_component(args.language, "any")
    components.append(f"lang-{lang_component}")

    sort_component = sanitize_component(args.sort, "stars")
    order_component = sanitize_component(args.order, "desc")
    components.append(f"sort-{sort_component}-{order_component}")

    components.append(f"n{args.number}")

    return "_".join(filter(None, components))


def ensure_output_directory(path: Path) -> Path:
    """Ensure the export directory exists and return it."""
    path.mkdir(parents=True, exist_ok=True)
    return path


class GitHubSearchExporter:
    """GitHub 搜索导出器"""

    BASE_URL = "https://api.github.com/search/repositories"
    RATE_LIMIT_DELAY = 2  # 每次请求间隔2秒,安全限流

    def __init__(self, token: Optional[str] = None):
        """
        初始化导出器

        Args:
            token: GitHub Personal Access Token (可选,但强烈推荐使用)
        """
        self.token = token
        self.headers = {
            "Accept": "application/vnd.github.v3+json"
        }
        if token:
            self.headers["Authorization"] = f"token {token}"

    def search_repositories(
        self,
        query: str,
        max_results: int = 1000,
        sort: str = "stars",
        order: str = "desc",
        language: Optional[str] = None,
    ) -> List[Dict]:
        """
        搜索 GitHub 仓库

        Args:
            query: 搜索关键词
            max_results: 最大结果数量 (最多1000)
            sort: 排序字段 (stars, forks, updated)
            order: 排序方向 (desc, asc)

        Returns:
            仓库列表
        """
        max_results = min(max_results, 1000)  # API 限制最多1000条
        per_page = 100  # 每页最多100条
        total_pages = (max_results + per_page - 1) // per_page

        all_repos = []

        print(f"🔍 开始搜索关键词: '{query}'")
        print(f"📊 排序方式: {sort} ({order})")
        if language:
            print(f"🌐 语言过滤: {language}")
        print(f"🎯 目标获取: {max_results} 条结果")
        print("-" * 60)

        for page in range(1, total_pages + 1):
            search_query = query
            if language:
                search_query = f"{query} language:{language}"

            params = {
                "q": search_query,
                "sort": sort,
                "order": order,
                "per_page": per_page,
                "page": page
            }

            try:
                print(f"📥 正在获取第 {page}/{total_pages} 页...", end=" ")
                response = requests.get(
                    self.BASE_URL,
                    headers=self.headers,
                    params=params,
                    timeout=30
                )

                # 检查 rate limit
                remaining = response.headers.get('X-RateLimit-Remaining')
                if remaining:
                    print(f"(剩余请求数: {remaining})", end=" ")

                if response.status_code == 403:
                    print("\n⚠️  达到 API 速率限制,请稍后再试或使用 Personal Access Token")
                    break
                elif response.status_code == 422:
                    print("\n⚠️  只能获取前1000条结果 (GitHub API 限制)")
                    break
                elif response.status_code != 200:
                    print(f"\n❌ 请求失败: {response.status_code}")
                    print(response.text)
                    break

                data = response.json()
                repos = data.get("items", [])

                if not repos:
                    print("\n✅ 已获取所有结果")
                    break

                all_repos.extend(repos)
                print(f"✓ 获取了 {len(repos)} 条")

                # 检查是否已经获取足够的结果
                if len(all_repos) >= max_results:
                    all_repos = all_repos[:max_results]
                    print(f"\n✅ 已达到目标数量: {max_results} 条")
                    break

                # 限流保护
                if page < total_pages:
                    time.sleep(self.RATE_LIMIT_DELAY)

            except Exception as e:
                print(f"\n❌ 发生错误: {str(e)}")
                break

        print("-" * 60)
        print(f"✅ 总共获取了 {len(all_repos)} 条结果")

        return all_repos

    def extract_repo_info(self, repos: List[Dict]) -> List[Dict]:
        """
        提取仓库关键信息

        Args:
            repos: 原始仓库数据

        Returns:
            精简的仓库信息列表
        """
        extracted = []

        for repo in repos:
            info = {
                "排名": len(extracted) + 1,
                "仓库名称": repo.get("full_name", ""),
                "描述": repo.get("description", ""),
                "Star数": repo.get("stargazers_count", 0),
                "Fork数": repo.get("forks_count", 0),
                "语言": repo.get("language", ""),
                "创建时间": repo.get("created_at", ""),
                "更新时间": repo.get("updated_at", ""),
                "开源协议": repo.get("license", {}).get("name", "") if repo.get("license") else "",
                "主页": repo.get("homepage", ""),
                "仓库URL": repo.get("html_url", ""),
                "作者": repo.get("owner", {}).get("login", ""),
                "作者类型": repo.get("owner", {}).get("type", ""),
            }
            extracted.append(info)

        return extracted

    def export_to_csv(self, repos: List[Dict], filename: str = "github_search_results.csv"):
        """导出为 CSV 文件"""
        df = pd.DataFrame(self.extract_repo_info(repos))
        df.to_csv(filename, index=False, encoding="utf-8-sig")
        print(f"📄 CSV 文件已保存: {filename}")
        return filename

    def export_to_json(self, repos: List[Dict], filename: str = "github_search_results.json"):
        """导出为 JSON 文件"""
        data = self.extract_repo_info(repos)
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"📄 JSON 文件已保存: {filename}")
        return filename

    def export_to_excel(self, repos: List[Dict], filename: str = "github_search_results.xlsx"):
        """导出为 Excel 文件"""
        df = pd.DataFrame(self.extract_repo_info(repos))
        df.to_excel(filename, index=False)
        print(f"📄 Excel 文件已保存: {filename}")
        return filename

    def print_results(self, repos: List[Dict], limit: int = 10):
        """在控制台打印结果"""
        data = self.extract_repo_info(repos)[:limit]

        print(f"\n{'='*80}")
        print(f"前 {limit} 条搜索结果预览")
        print(f"{'='*80}\n")

        for item in data:
            print(f"🏆 排名 #{item['排名']}")
            print(f"📦 仓库: {item['仓库名称']}")
            print(f"⭐ Stars: {item['Star数']:,}  |  🔱 Forks: {item['Fork数']:,}  |  💻 语言: {item['语言']}")
            print(f"📝 描述: {item['描述'][:100]}{'...' if len(str(item['描述'])) > 100 else ''}")
            print(f"🔗 链接: {item['仓库URL']}")
            print("-" * 80)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="GitHub 搜索结果导出工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 搜索关键词 'ai' 并导出前10条结果
  python github_search_exporter.py -q ai -n 10

  # 使用 token 搜索并导出1000条结果为 CSV
  python github_search_exporter.py -q "machine learning" -n 1000 -t YOUR_TOKEN -f csv

  # 导出为 JSON 格式
  python github_search_exporter.py -q python -n 100 -f json
        """
    )

    parser.add_argument(
        "-q", "--query",
        help="搜索关键词 (可留空,运行时会提示)"
    )

    parser.add_argument(
        "-n", "--number",
        type=int,
        help="结果数量 (默认: 10, 最大: 1000)"
    )

    parser.add_argument(
        "-t", "--token",
        help="GitHub Personal Access Token (可选但推荐)"
    )

    parser.add_argument(
        "-f", "--format",
        choices=["csv", "json", "both", "preview", "excel", "all"],
        default="preview",
        help="导出格式 (默认: preview 仅预览)"
    )

    parser.add_argument(
        "-o", "--output",
        help="输出文件名前缀 (默认: github_search_results)"
    )

    parser.add_argument(
        "--output-dir",
        help="导出目录 (默认: 程序运行目录下的 exports 文件夹)"
    )

    parser.add_argument(
        "--preview",
        action="store_true",
        help="导出时仍然显示前10条预览"
    )

    parser.add_argument(
        "--no-timestamp",
        action="store_true",
        help="禁用在输出文件名前追加时间戳"
    )

    parser.add_argument(
        "--sort",
        choices=["stars", "forks", "updated"],
        help="排序字段 (默认: stars, 运行时可选择)"
    )

    parser.add_argument(
        "--order",
        choices=["desc", "asc"],
        default="desc",
        help="排序方向 (默认: desc)"
    )

    parser.add_argument(
        "-l", "--language",
        help="过滤的编程语言 (可选,例如: python)"
    )

    args = parser.parse_args()
    interactive = sys.stdin.isatty()

    def prompt_query() -> str:
        while True:
            user_input = input("请输入搜索关键词: ").strip()
            if user_input:
                return user_input
            print("关键词不能为空,请重新输入。")

    def prompt_language(default: Optional[str]) -> Optional[str]:
        prompt = "请选择语言过滤(留空表示不限)"
        if default:
            prompt += f" [{default}]"
        prompt += ": "
        value = input(prompt).strip()
        return value or default

    def prompt_sort(default: Optional[str]) -> str:
        choices = {"stars", "forks", "updated"}
        current = default or "stars"
        while True:
            value = input(
                f"请选择排序字段(stars/forks/updated) [{current}]: "
            ).strip()
            if not value:
                return current
            if value in choices:
                return value
            print("输入无效,请在 stars、forks、updated 中选择。")

    def prompt_number(default: int = 10) -> int:
        current = default
        while True:
            value = input(
                f"请输入结果数量(1-1000) [{current}]: "
            ).strip()
            if not value:
                return current
            if value.isdigit():
                number = int(value)
                if 1 <= number <= 1000:
                    return number
            print("输入无效,请输入 1-1000 范围内的整数。")

    def ensure_number(number: Optional[int]) -> int:
        if number is None:
            return 10
        if 1 <= number <= 1000:
            return number
        parser.error("结果数量必须在 1 到 1000 之间。")

    # Prompt missing values
    if not args.query:
        if interactive:
            args.query = prompt_query()
        else:
            parser.error("缺少搜索关键词,请通过 -q/--query 指定。")

    if interactive:
        if args.language is None:
            args.language = prompt_language(args.language)
        else:
            args.language = args.language.strip()

        if args.sort is None:
            args.sort = prompt_sort(args.sort)

        if args.number is None:
            args.number = prompt_number()
    else:
        args.language = (args.language or "").strip()
        args.sort = args.sort or "stars"

    args.number = ensure_number(args.number)

    # 创建导出器
    exporter = GitHubSearchExporter(token=args.token)

    # 搜索仓库
    repos = exporter.search_repositories(
        query=args.query,
        max_results=args.number,
        sort=args.sort,
        order=args.order,
        language=args.language,
    )

    if not repos:
        print("❌ 没有找到任何结果")
        return

    # 仅在需要时打印预览
    if args.format == "preview" or args.preview:
        exporter.print_results(repos, limit=min(10, len(repos)))

    # 导出文件
    if args.format != "preview":
        export_dir = Path(args.output_dir).expanduser() if args.output_dir else Path.cwd() / "exports"
        ensure_output_directory(export_dir)
        output_prefix = export_dir / build_output_prefix(args)

        if args.format in ["csv", "both", "all"]:
            exporter.export_to_csv(repos, f"{output_prefix}.csv")

        if args.format in ["json", "both", "all"]:
            exporter.export_to_json(repos, f"{output_prefix}.json")

        if args.format in ["excel", "all"]:
            exporter.export_to_excel(repos, f"{output_prefix}.xlsx")

        print(f"\n✅ 导出完成!")


if __name__ == "__main__":
    main()
