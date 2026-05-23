"""
科室级差异台账
按科室分组，输出该科室所有差异明细
"""

import csv
import os
from typing import List, Dict
from collections import defaultdict

from ..rule_engine import DiffRecord


def generate_dept_reports(
    diffs: List[DiffRecord],
    output_dir: str = "data/dept_reports",
) -> List[str]:
    """
    为每个科室生成分差异台账

    Returns:
        生成的科室报告文件路径列表
    """
    os.makedirs(output_dir, exist_ok=True)

    # 按科室分组
    dept_diffs = defaultdict(list)
    for diff in diffs:
        dept_diffs[diff.dept_code].append(diff)

    output_files = []
    for dept_code, dept_diff_list in dept_diffs.items():
        dept_name = dept_diff_list[0].dept_name if dept_diff_list else dept_code
        filename = f"{dept_code}_{dept_name}.csv"
        filepath = os.path.join(output_dir, filename)

        # 按差异类型排序
        dept_diff_list.sort(key=lambda x: (x.diff_type, x.admission_id))

        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            fieldnames = [
                "admission_id", "fee_item_code", "fee_item_name",
                "diff_type", "his_value", "insurance_value",
                "diff_amount", "description"
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for diff in dept_diff_list:
                writer.writerow({
                    "admission_id": diff.admission_id,
                    "fee_item_code": diff.fee_item_code,
                    "fee_item_name": diff.fee_item_name,
                    "diff_type": diff.diff_type,
                    "his_value": str(diff.his_value),
                    "insurance_value": str(diff.insurance_value),
                    "diff_amount": diff.diff_amount,
                    "description": diff.description,
                })

        output_files.append(filepath)
        print(f"[科室台账] {dept_name}({dept_code}): {len(dept_diff_list)} 条差异 -> {filepath}")

    return output_files


def get_dept_summary(dept_code: str, dept_name: str, diffs: List[DiffRecord]) -> Dict:
    """
    获取科室差异摘要

    Returns:
        {
            "dept_code": str,
            "dept_name": str,
            "total_diffs": int,
            "total_amount": float,
            "by_type": {...},
            "top_fee_items": [...],
        }
    """
    dept_diffs = [d for d in diffs if d.dept_code == dept_code]

    # 按类型统计
    by_type = defaultdict(int)
    by_fee_item = defaultdict(lambda: {"count": 0, "amount": 0.0})

    total_amount = 0.0
    for diff in dept_diffs:
        by_type[diff.diff_type] += 1
        by_fee_item[diff.fee_item_name]["count"] += 1
        by_fee_item[diff.fee_item_name]["amount"] += diff.diff_amount
        total_amount += diff.diff_amount

    # 按金额排序的费用项目
    top_items = sorted(
        by_fee_item.items(),
        key=lambda x: x[1]["amount"],
        reverse=True
    )[:5]

    return {
        "dept_code": dept_code,
        "dept_name": dept_name,
        "total_diffs": len(dept_diffs),
        "total_amount": total_amount,
        "by_type": dict(by_type),
        "top_fee_items": top_items,
    }


if __name__ == "__main__":
    # 测试
    print("科室级差异台账生成器测试")
    print("=" * 50)

    from ..data_simulator import generate_data
    from ..rule_engine import run_matching

    his, ins = generate_data(num_records=50, output_dir="data")
    diffs = run_matching(his, ins, output_file="data/diff_records.csv")

    if diffs:
        files = generate_dept_reports(diffs)
        print(f"\n生成了 {len(files)} 个科室报告")
    else:
        print("无差异记录")