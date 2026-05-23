"""
差异汇总表生成器
按科室、按费用项目类型、按差异类型生成分层汇总表
"""

import csv
import os
from typing import List, Dict
from collections import defaultdict

from ..rule_engine import DiffRecord


def summarize_by_department(diffs: List[DiffRecord]) -> List[Dict]:
    """
    按科室汇总差异

    Returns:
        [{dept_code, dept_name, diff_count, diff_amount, diff_type_distribution}, ...]
    """
    dept_summary = defaultdict(lambda: {
        "dept_code": "",
        "dept_name": "",
        "diff_count": 0,
        "diff_amount": 0.0,
        "mapping_diff_count": 0,
        "cycle_diff_count": 0,
        "precision_diff_count": 0,
        "amount_diff_count": 0,
    })

    for diff in diffs:
        key = diff.dept_code
        info = dept_summary[key]
        info["dept_code"] = diff.dept_code
        info["dept_name"] = diff.dept_name
        info["diff_count"] += 1
        info["diff_amount"] += diff.diff_amount

        # 统计各类型差异
        if diff.diff_type == "mapping":
            info["mapping_diff_count"] += 1
        elif diff.diff_type == "cycle":
            info["cycle_diff_count"] += 1
        elif diff.diff_type == "precision":
            info["precision_diff_count"] += 1
        elif diff.diff_type == "amount":
            info["amount_diff_count"] += 1

    result = list(dept_summary.values())
    result.sort(key=lambda x: x["diff_amount"], reverse=True)
    return result


def summarize_by_fee_item(diffs: List[DiffRecord]) -> List[Dict]:
    """
    按费用项目类型汇总差异
    """
    fee_summary = defaultdict(lambda: {
        "fee_item_code": "",
        "fee_item_name": "",
        "diff_count": 0,
        "diff_amount": 0.0,
    })

    for diff in diffs:
        key = diff.fee_item_code
        info = fee_summary[key]
        info["fee_item_code"] = diff.fee_item_code
        info["fee_item_name"] = diff.fee_item_name
        info["diff_count"] += 1
        info["diff_amount"] += diff.diff_amount

    result = list(fee_summary.values())
    result.sort(key=lambda x: x["diff_count"], reverse=True)
    return result


def summarize_by_diff_type(diffs: List[DiffRecord]) -> List[Dict]:
    """
    按差异类型汇总
    """
    type_summary = defaultdict(lambda: {
        "diff_type": "",
        "diff_count": 0,
        "diff_amount": 0.0,
    })

    for diff in diffs:
        info = type_summary[diff.diff_type]
        info["diff_type"] = diff.diff_type
        info["diff_count"] += 1
        info["diff_amount"] += diff.diff_amount

    result = list(type_summary.values())
    result.sort(key=lambda x: x["diff_count"], reverse=True)
    return result


def generate_reconciliation_summary(
    diffs: List[DiffRecord],
    output_file: str = "data/reconciliation_summary.csv",
) -> Dict[str, List]:
    """
    生成分层汇总表

    Returns:
        {
            "by_department": [...],
            "by_fee_item": [...],
            "by_diff_type": [...],
        }
    """
    os.makedirs(os.path.dirname(output_file) or ".", exist_ok=True)

    # 按科室汇总
    by_dept = summarize_by_department(diffs)

    # 按费用项目汇总
    by_fee = summarize_by_fee_item(diffs)

    # 按差异类型汇总
    by_type = summarize_by_diff_type(diffs)

    # 输出到CSV
    with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
        # 汇总表头部
        f.write("=== 医保结算差异汇总表 ===\n")

        # 按科室汇总
        f.write("\n【按科室汇总】\n")
        if by_dept:
            fieldnames = [
                "dept_code", "dept_name", "diff_count",
                "mapping_diff_count", "cycle_diff_count",
                "precision_diff_count", "amount_diff_count",
                "diff_amount"
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(by_dept)
        else:
            f.write("无差异记录\n")

        # 按费用项目汇总
        f.write("\n【按费用项目汇总】\n")
        if by_fee:
            fieldnames = ["fee_item_code", "fee_item_name", "diff_count", "diff_amount"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(by_fee)
        else:
            f.write("无差异记录\n")

        # 按差异类型汇总
        f.write("\n【按差异类型汇总】\n")
        if by_type:
            fieldnames = ["diff_type", "diff_count", "diff_amount"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(by_type)
        else:
            f.write("无差异记录\n")

    print(f"[汇总表] 已生成: {output_file}")

    return {
        "by_department": by_dept,
        "by_fee_item": by_fee,
        "by_diff_type": by_type,
    }


if __name__ == "__main__":
    # 测试
    print("差异汇总表生成器测试")
    print("=" * 50)

    # 生成测试数据
    from ..data_simulator import generate_data
    from ..rule_engine import run_matching

    his, ins = generate_data(num_records=50, output_dir="data")
    diffs = run_matching(his, ins, output_file="data/diff_records.csv")

    if diffs:
        summary = generate_reconciliation_summary(diffs)
        print(f"\n汇总结果:")
        print(f"  科室数: {len(summary['by_department'])}")
        print(f"  费用项目数: {len(summary['by_fee_item'])}")
        print(f"  差异类型数: {len(summary['by_diff_type'])}")
    else:
        print("无差异记录")