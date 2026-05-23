"""
台账生成器主入口
整合汇总表和科室报告
"""

import os
import sys
from typing import List, Dict, Tuple

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.data_simulator import load_data, generate_data
from src.rule_engine import run_matching
from src.reconciliation import (
    generate_reconciliation_summary,
    generate_dept_reports,
)


def generate_reconciliation(
    input_dir: str = "data",
    output_dir: str = "data",
    generate_if_missing: bool = True,
) -> Tuple[List[Dict], Dict]:
    """
    生成完整台账

    Returns:
        (diffs, summary)
    """
    his_file = os.path.join(input_dir, "his_settlements.csv")
    ins_file = os.path.join(input_dir, "insurance_returns.csv")

    # 检查或生成数据
    if not os.path.exists(his_file) or not os.path.exists(ins_file):
        if generate_if_missing:
            print("[台账] 数据文件不存在，自动生成...")
            his_records, ins_records = generate_data(
                num_records=100,
                num_depts=5,
                months=3,
                output_dir=input_dir,
            )
        else:
            raise FileNotFoundError(
                f"数据文件不存在: {his_file} 或 {ins_file}"
            )
    else:
        his_records, ins_records = load_data(input_dir)

    print(f"[台账] HIS记录: {len(his_records)} 条")
    print(f"[台账] 医保记录: {len(ins_records)} 条")

    # 执行差异检测
    diff_output = os.path.join(output_dir, "diff_records.csv")
    print("[台账] 执行差异检测...")
    diffs = run_matching(his_records, ins_records, output_file=diff_output)

    if not diffs:
        print("[台账] 未发现差异!")
        return [], {}

    # 生成分层汇总表
    summary_output = os.path.join(output_dir, "reconciliation_summary.csv")
    print("[台账] 生成分层汇总表...")
    summary = generate_reconciliation_summary(diffs, output_file=summary_output)

    # 生成科室级报告
    dept_reports_dir = os.path.join(output_dir, "dept_reports")
    print("[台账] 生成科室级报告...")
    dept_files = generate_dept_reports(diffs, output_dir=dept_reports_dir)

    print(f"\n[台账] 完成!")
    print(f"  差异记录: {len(diffs)} 条")
    print(f"  汇总表: {summary_output}")
    print(f"  科室报告: {len(dept_files)} 个")

    return diffs, summary


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description="医保结算台账生成器")
    parser.add_argument(
        "--input-dir", "-i",
        default="data",
        help="输入数据目录"
    )
    parser.add_argument(
        "--output-dir", "-o",
        default="data",
        help="输出目录"
    )
    parser.add_argument(
        "--no-generate",
        action="store_true",
        help="数据不存在时不自动生成"
    )

    args = parser.parse_args()

    try:
        diffs, summary = generate_reconciliation(
            input_dir=args.input_dir,
            output_dir=args.output_dir,
            generate_if_missing=not args.no_generate,
        )

        if diffs:
            print(f"\n汇总统计:")
            print(f"  科室数: {len(summary.get('by_department', []))}")
            print(f"  费用项目数: {len(summary.get('by_fee_item', []))}")
            print(f"  差异类型数: {len(summary.get('by_diff_type', []))}")
        else:
            print("未发现差异")

    except FileNotFoundError as e:
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()