"""
差异匹配器
对比HIS结算与医保回传，检测口径差异
"""

import csv
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, field

from .rules import (
    DiffType,
    DiffRecord,
    check_mapping_diff,
    check_cycle_diff,
    check_precision_diff,
    check_amount_diff,
    STANDARD_FEE_MAPPING,
)


@dataclass
class MatchingKey:
    """配对键"""
    admission_id: str
    fee_item_code: str
    his_record_id: str = ""


def build_matching_index(his_records: List[Dict]) -> Dict[str, Dict]:
    """
    构建HIS记录索引，快速查找配对

    Returns:
        {(admission_id, fee_item_code): his_record}
    """
    index = {}
    for record in his_records:
        key = MatchingKey(
            admission_id=record["admission_id"],
            fee_item_code=record["fee_item_code"],
            his_record_id=record.get("record_id", ""),
        )
        index_key = f"{key.admission_id}_{key.fee_item_code}"
        if index_key not in index:
            index[index_key] = record
    return index


def match_records(
    his_records: List[Dict],
    insurance_records: List[Dict],
) -> List[Tuple[Dict, Dict]]:
    """
    配对HIS结算记录与医保回传记录

    配对逻辑：
    1. 按住院号 + HIS费用项目代码 匹配
    2. 优先匹配日期接近的记录

    Returns:
        [(his_record, insurance_record), ...]
    """
    # 按住院号分组
    his_by_admission = {}
    for record in his_records:
        adm_id = record["admission_id"]
        if adm_id not in his_by_admission:
            his_by_admission[adm_id] = []
        his_by_admission[adm_id].append(record)

    # 按住院号分组医保记录
    ins_by_admission = {}
    for record in insurance_records:
        adm_id = record["admission_id"]
        if adm_id not in ins_by_admission:
            ins_by_admission[adm_id] = []
        ins_by_admission[adm_id].append(record)

    matches = []
    matched_ins_indices = set()

    for adm_id, his_list in his_by_admission.items():
        if adm_id not in ins_by_admission:
            continue

        ins_list = ins_by_admission[adm_id]

        for his_record in his_list:
            his_fee_code = his_record["fee_item_code"]

            # 查找相同费用项目的医保记录
            best_match = None
            best_match_idx = -1

            for i, ins_record in enumerate(ins_list):
                if i in matched_ins_indices:
                    continue

                # 检查费用项目代码是否对应
                ins_his_fee_code = ins_record.get("his_fee_item_code", "")

                # 匹配逻辑：HIS费用项目代码 == 医保记录中的HIS费用项目代码
                if ins_his_fee_code == his_fee_code:
                    best_match = ins_record
                    best_match_idx = i
                    break

            if best_match is not None:
                matches.append((his_record, best_match))
                matched_ins_indices.add(best_match_idx)

    return matches


def detect_diffs(his_record: Dict, insurance_record: Dict) -> List[DiffRecord]:
    """
    检测单对记录的所有差异

    Returns:
        [DiffRecord, ...] - 如果没有差异则返回空列表
    """
    diffs = []

    # 1. 检测费用项目映射差异
    is_mapping_diff, mapping_details = check_mapping_diff(his_record, insurance_record)
    if is_mapping_diff:
        diffs.append(DiffRecord(
            admission_id=his_record["admission_id"],
            dept_code=his_record["dept_code"],
            dept_name=his_record["dept_name"],
            fee_item_code=his_record["fee_item_code"],
            fee_item_name=his_record["fee_item_name"],
            diff_type=DiffType.MAPPING.value,
            his_value=mapping_details["his_fee_code"],
            insurance_value=mapping_details["insurance_fee_code"],
            diff_amount=0,
            description=f"费用项目映射差异：HIS项目({mapping_details['his_fee_name']}) vs 医保项目({mapping_details['insurance_fee_name']})",
        ))

    # 2. 检测计费周期差异
    is_cycle_diff, cycle_details = check_cycle_diff(his_record, insurance_record)
    if is_cycle_diff:
        diffs.append(DiffRecord(
            admission_id=his_record["admission_id"],
            dept_code=his_record["dept_code"],
            dept_name=his_record["dept_name"],
            fee_item_code=his_record["fee_item_code"],
            fee_item_name=his_record["fee_item_name"],
            diff_type=DiffType.CYCLE.value,
            his_value=cycle_details["his_date"],
            insurance_value=cycle_details["insurance_date"],
            diff_amount=0,
            description=f"计费周期差异：HIS日期({cycle_details['his_date']}) vs 医保日期({cycle_details['insurance_date']})，相差{cycle_details['days_diff']}天",
        ))

    # 3. 检测数量精度差异
    is_precision_diff, precision_details = check_precision_diff(his_record, insurance_record)
    if is_precision_diff:
        diffs.append(DiffRecord(
            admission_id=his_record["admission_id"],
            dept_code=his_record["dept_code"],
            dept_name=his_record["dept_name"],
            fee_item_code=his_record["fee_item_code"],
            fee_item_name=his_record["fee_item_name"],
            diff_type=DiffType.PRECISION.value,
            his_value=precision_details["his_quantity"],
            insurance_value=precision_details["insurance_quantity"],
            diff_amount=0,
            description=f"数量精度差异：HIS数量({precision_details['his_quantity']}) vs 医保数量({precision_details['insurance_quantity']})",
        ))

    # 4. 检测金额差异
    is_amount_diff, amount_details = check_amount_diff(his_record, insurance_record)
    if is_amount_diff:
        diffs.append(DiffRecord(
            admission_id=his_record["admission_id"],
            dept_code=his_record["dept_code"],
            dept_name=his_record["dept_name"],
            fee_item_code=his_record["fee_item_code"],
            fee_item_name=his_record["fee_item_name"],
            diff_type=DiffType.AMOUNT.value,
            his_value=amount_details["his_amount"],
            insurance_value=amount_details["insurance_amount"],
            diff_amount=amount_details["diff"],
            description=f"金额差异：HIS金额({amount_details['his_amount']}) vs 医保金额({amount_details['insurance_amount']})，差异额{amount_details['diff']:.2f}元",
        ))

    return diffs


def run_matching(
    his_records: List[Dict],
    insurance_records: List[Dict],
    output_file: str = None,
) -> List[DiffRecord]:
    """
    执行完整的匹配和差异检测流程

    Returns:
        差异记录列表
    """
    # 1. 配对记录
    matches = match_records(his_records, insurance_records)
    print(f"[差异检测] 配对成功: {len(matches)} 对记录")

    # 2. 检测差异
    all_diffs = []
    for his_record, ins_record in matches:
        diffs = detect_diffs(his_record, ins_record)
        all_diffs.extend(diffs)

    print(f"[差异检测] 发现差异: {len(all_diffs)} 条")

    # 按差异类型统计
    diff_by_type = {}
    for diff in all_diffs:
        if diff.diff_type not in diff_by_type:
            diff_by_type[diff.diff_type] = 0
        diff_by_type[diff.diff_type] += 1

    for diff_type, count in diff_by_type.items():
        print(f"  - {diff_type}: {count} 条")

    # 3. 输出到CSV
    if output_file and all_diffs:
        with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
            fieldnames = [
                "admission_id", "dept_code", "dept_name",
                "fee_item_code", "fee_item_name",
                "diff_type", "his_value", "insurance_value",
                "diff_amount", "description",
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for diff in all_diffs:
                writer.writerow({
                    "admission_id": diff.admission_id,
                    "dept_code": diff.dept_code,
                    "dept_name": diff.dept_name,
                    "fee_item_code": diff.fee_item_code,
                    "fee_item_name": diff.fee_item_name,
                    "diff_type": diff.diff_type,
                    "his_value": str(diff.his_value),
                    "insurance_value": str(diff.insurance_value),
                    "diff_amount": diff.diff_amount,
                    "description": diff.description,
                })

        print(f"[差异检测] 差异记录已保存到: {output_file}")

    return all_diffs


if __name__ == "__main__":
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

    from src.data_simulator import generate_data, load_data

    # 生成测试数据
    print("生成测试数据...")
    his_records, ins_records = generate_data(
        num_records=50,
        num_depts=5,
        months=2,
        output_dir="data",
    )

    print("\n运行差异检测...")
    diffs = run_matching(his_records, ins_records, output_file="data/diff_records.csv")
    print(f"\n共发现 {len(diffs)} 条差异记录")