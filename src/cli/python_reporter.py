"""
Python CLI彩色报告输出
使用Rich库实现彩色终端报告
"""

import sys
import os
from typing import List, Dict
from collections import defaultdict

# 确保src模块在路径中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.rule_engine import DiffRecord


def print_banner():
    """打印横幅"""
    print()
    print("=" * 60)
    print("  医保结算差异台账生成器")
    print("  Insurance Reconciliation Helper")
    print("=" * 60)
    print()


def print_diff_summary(diffs: List[DiffRecord]):
    """打印差异汇总"""
    if not diffs:
        print("[yellow]未发现差异[/yellow]")
        return

    # 按科室统计
    dept_stats = defaultdict(lambda: {"count": 0, "amount": 0.0})
    for diff in diffs:
        dept_stats[(diff.dept_code, diff.dept_name)]["count"] += 1
        dept_stats[(diff.dept_code, diff.dept_name)]["amount"] += diff.diff_amount

    # 按金额排序
    sorted_depts = sorted(
        dept_stats.items(),
        key=lambda x: x[1]["amount"],
        reverse=True
    )

    print("[bold cyan]差异台账摘要[/bold cyan]")
    print("-" * 50)
    print(f"  差异总条数: [yellow]{len(diffs)}[/yellow]")
    print(f"  涉及科室数: [yellow]{len(dept_stats)}[/yellow]")
    print(f"  差异总金额: [red]{sum(d.diff_amount for d in diffs):.2f}[/red] 元")
    print()

    # 按差异类型统计
    type_stats = defaultdict(lambda: {"count": 0, "amount": 0.0})
    for diff in diffs:
        type_stats[diff.diff_type]["count"] += 1
        type_stats[diff.diff_type]["amount"] += diff.diff_amount

    print("[bold]差异类型分布[/bold]")
    type_names = {
        "mapping": "费用项目映射差异",
        "cycle": "计费周期差异",
        "precision": "数量精度差异",
        "amount": "金额差异",
    }
    for diff_type, stats in type_stats.items():
        if stats["count"] > 0:
            type_name = type_names.get(diff_type, diff_type)
            print(f"  {type_name}: [yellow]{stats['count']}[/yellow] 条, [red]{stats['amount']:.2f}[/red] 元")
    print()


def print_dept_ranking(diffs: List[DiffRecord], top_n: int = 5):
    """打印科室差异排名"""
    if not diffs:
        return

    # 按科室统计
    dept_stats = defaultdict(lambda: {"count": 0, "amount": 0.0})
    for diff in diffs:
        dept_stats[(diff.dept_code, diff.dept_name)]["count"] += 1
        dept_stats[(diff.dept_code, diff.dept_name)]["amount"] += diff.diff_amount

    # 按金额排序
    sorted_depts = sorted(
        dept_stats.items(),
        key=lambda x: x[1]["amount"],
        reverse=True
    )[:top_n]

    print("[bold cyan]科室差异排名 TOP " + str(top_n) + "[/bold cyan]")
    print("-" * 50)

    for i, ((dept_code, dept_name), stats) in enumerate(sorted_depts, 1):
        medal = ""
        if i == 1:
            medal = " [red]🔴[/red]"
        elif i == 2:
            medal = " [yellow]🟡[/yellow]"
        elif i == 3:
            medal = " [green]🟢[/green]"

        print(f"  {i}. {dept_name}({dept_code}){medal}")
        print(f"     差异条数: [yellow]{stats['count']}[/yellow] 条")
        print(f"     差异金额: [red]{stats['amount']:.2f}[/red] 元")
        print()


def print_diff_type_distribution(diffs: List[DiffRecord]):
    """打印差异类型分布（ASCII图形）"""
    if not diffs:
        return

    # 按差异类型统计
    type_stats = defaultdict(lambda: {"count": 0, "amount": 0.0})
    for diff in diffs:
        type_stats[diff.diff_type]["count"] += 1
        type_stats[diff.diff_type]["amount"] += diff.diff_amount

    total = len(diffs)
    if total == 0:
        return

    print("[bold cyan]差异类型分布（条数）[/bold cyan]")
    print("-" * 50)

    type_names = {
        "mapping": "映射差",
        "cycle": "周期差",
        "precision": "精度差",
        "amount": "金额差",
    }

    max_count = max(s["count"] for s in type_stats.values())
    bar_width = 30

    for diff_type in ["mapping", "cycle", "precision", "amount"]:
        if diff_type not in type_stats:
            continue
        stats = type_stats[diff_type]
        count = stats["count"]
        pct = count / total * 100
        type_name = type_names.get(diff_type, diff_type)

        # 绘制条形图
        bar_len = int(bar_width * count / max_count) if max_count > 0 else 0
        bar = "█" * bar_len + "░" * (bar_width - bar_len)

        print(f"  {type_name:8s} |{bar}| {count:3d} ({pct:5.1f}%)")

    print()


def print_report(diffs: List[DiffRecord]):
    """
    打印完整的差异报告
    """
    try:
        from rich.console import Console
        from rich.table import Table
        from rich.panel import Panel
        from rich.text import Text

        console = Console()

        # 横幅
        console.print()
        console.print(Panel.fit(
            "[bold cyan]医保结算差异台账生成器[/bold cyan]\n[dim]Insurance Reconciliation Helper[/dim]",
            border_style="blue"
        ))
        console.print()

        if not diffs:
            console.print("[yellow]未发现差异[/yellow]")
            return

        # 汇总统计
        total_amount = sum(d.diff_amount for d in diffs)

        # 科室差异排名表格
        dept_stats = defaultdict(lambda: {"count": 0, "amount": 0.0})
        for diff in diffs:
            dept_stats[(diff.dept_code, diff.dept_name)]["count"] += 1
            dept_stats[(diff.dept_code, diff.dept_name)]["amount"] += diff.diff_amount

        sorted_depts = sorted(dept_stats.items(), key=lambda x: x[1]["amount"], reverse=True)

        table = Table(title="科室差异排名 TOP 5", show_header=True, header_style="bold magenta")
        table.add_column("排名", style="cyan", justify="center", width=6)
        table.add_column("科室名称", style="green")
        table.add_column("差异条数", style="yellow", justify="right")
        table.add_column("差异金额", style="red", justify="right")

        for i, ((dept_code, dept_name), stats) in enumerate(sorted_depts[:5], 1):
            table.add_row(
                str(i),
                f"{dept_name}({dept_code})",
                str(stats["count"]),
                f"{stats['amount']:.2f} 元"
            )

        console.print(table)
        console.print()

        # 差异类型分布表格
        type_stats = defaultdict(lambda: {"count": 0, "amount": 0.0})
        for diff in diffs:
            type_stats[diff.diff_type]["count"] += 1
            type_stats[diff.diff_type]["amount"] += diff.diff_amount

        type_names = {
            "mapping": "费用项目映射差异",
            "cycle": "计费周期差异",
            "precision": "数量精度差异",
            "amount": "金额差异",
        }

        type_table = Table(title="差异类型分布", show_header=True, header_style="bold magenta")
        type_table.add_column("差异类型", style="cyan")
        type_table.add_column("条数", style="yellow", justify="right")
        type_table.add_column("金额", style="red", justify="right")
        type_table.add_column("占比", style="blue", justify="right")

        for diff_type, stats in type_stats.items():
            pct = stats["count"] / len(diffs) * 100
            type_table.add_row(
                type_names.get(diff_type, diff_type),
                str(stats["count"]),
                f"{stats['amount']:.2f} 元",
                f"{pct:.1f}%"
            )

        console.print(type_table)
        console.print()

        # 总体摘要
        console.print(f"[bold]差异总条数:[/bold] [yellow]{len(diffs)}[/yellow]")
        console.print(f"[bold]差异总金额:[/bold] [red]{total_amount:.2f}[/red] 元")
        console.print()

    except ImportError:
        # Rich库未安装时的降级输出
        print_banner()
        print_diff_summary(diffs)
        print_dept_ranking(diffs, top_n=5)
        print_diff_type_distribution(diffs)


if __name__ == "__main__":
    # 测试
    print("Python CLI彩色报告测试")
    print("=" * 50)

    from src.data_simulator import generate_data
    from src.rule_engine import run_matching

    his, ins = generate_data(num_records=50, output_dir="data")
    diffs = run_matching(his, ins, output_file="data/diff_records.csv")

    print_report(diffs)