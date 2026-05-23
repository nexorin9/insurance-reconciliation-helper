"""
医保平台回传数据生成器
模拟医保系统的返回数据（含口径差异）
"""

import random
import csv
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from .his_settlement import (
    generate_admission_id,
    generate_his_settlement_record,
    FEE_ITEMS,
)


# HIS费用项目 -> 医保费用项目的映射表（用于植入映射差）
HIS_TO_INSURANCE_FEE_MAPPING = {
    "F001": ["F001", "F001", "F009"],  # 西药费可能映射为西药费或材料费(20%情况)
    "F002": ["F002", "F002"],           # 中药费基本一致
    "F003": ["F003", "F003"],           # 手术费基本一致
    "F004": ["F004", "F004"],           # 检查费基本一致
    "F005": ["F005", "F005"],           # 化验费基本一致
    "F006": ["F006", "F006"],           # 治疗费基本一致
    "F007": ["F007", "F007"],           # 护理费基本一致
    "F008": ["F008", "F008"],           # 床位费基本一致
    "F009": ["F009", "F009"],           # 材料费基本一致
    "F010": ["F010", "F010"],           # 其他费基本一致
}


def get_insurance_fee_code(his_fee_code: str, apply_mapping_diff: bool = True) -> str:
    """
    根据HIS费用项目代码获取医保费用项目代码
    植入20%映射差异
    """
    if not apply_mapping_diff:
        return his_fee_code

    possible_codes = HIS_TO_INSURANCE_FEE_MAPPING.get(his_fee_code, [his_fee_code])
    return random.choice(possible_codes)


def adjust_billing_date(his_date: datetime, apply_cycle_diff: bool = True) -> datetime:
    """
    调整计费日期（用于植入计费周期差异15%）
    医保可能按不同周期汇总
    """
    if not apply_cycle_diff:
        return his_date

    if random.random() < 0.15:
        # 15%概率：日期偏移1-3天（周期差异）
        offset = random.randint(1, 3)
        if random.random() > 0.5:
            offset = -offset
        return his_date + timedelta(days=offset)
    return his_date


def adjust_quantity(
    quantity: int,
    apply_precision_diff: bool = True,
    is_decimal: bool = False
) -> float:
    """
    调整数量（用于植入数量精度差异10%）
    HIS通常用整数，医保可能保留2位小数或反过来
    """
    if not apply_precision_diff:
        return float(quantity)

    if random.random() < 0.10:
        # 10%概率：精度差异
        if is_decimal:
            return float(quantity)  # 保持原样
        else:
            # 整数转带小数（保留到0.5）
            return float(quantity) + random.choice([0.0, 0.5])
    return float(quantity)


def generate_insurance_return_record(
    his_record: Dict,
    seed: int,
    apply_mapping_diff: bool = True,
    apply_cycle_diff: bool = True,
    apply_precision_diff: bool = True,
) -> Dict:
    """
    根据HIS记录生成对应的医保回传记录
    植入三种口径差异
    """
    random.seed(seed)

    # 获取医保费用项目代码（可能与HIS不同）
    insurance_fee_code = get_insurance_fee_code(
        his_record["fee_item_code"],
        apply_mapping_diff=apply_mapping_diff
    )

    # 查找医保费用项目名称
    insurance_fee_name = his_record["fee_item_name"]
    for item in FEE_ITEMS:
        if item["code"] == insurance_fee_code:
            insurance_fee_name = item["name"]
            break

    # 调整计费日期
    adjusted_date = adjust_billing_date(
        datetime.strptime(his_record["billing_date"], "%Y-%m-%d %H:%M:%S"),
        apply_cycle_diff=apply_cycle_diff
    )

    # 调整数量
    adjusted_quantity = adjust_quantity(
        his_record["quantity"],
        apply_precision_diff=apply_precision_diff,
        is_decimal=False
    )

    # 医保金额可能不同（因为映射关系变化）
    # 医保回传金额按自身规则计算
    unit_price = his_record["unit_price"]
    total_amount = round(unit_price * adjusted_quantity, 2)

    return {
        "admission_id": his_record["admission_id"],
        "dept_code": his_record["dept_code"],
        "dept_name": his_record["dept_name"],
        "his_fee_item_code": his_record["fee_item_code"],
        "insurance_fee_item_code": insurance_fee_code,
        "his_fee_item_name": his_record["fee_item_name"],
        "insurance_fee_item_name": insurance_fee_name,
        "his_quantity": his_record["quantity"],
        "insurance_quantity": adjusted_quantity,
        "unit_price": unit_price,
        "his_total_amount": his_record["total_amount"],
        "insurance_total_amount": total_amount,
        "his_billing_date": his_record["billing_date"],
        "insurance_billing_date": adjusted_date.strftime("%Y-%m-%d %H:%M:%S"),
        "record_id": f"INS{his_record['record_id'][3:]}",  # 医保记录号前缀不同
    }


def generate_insurance_returns(
    his_records: List[Dict],
    mapping_diff_rate: float = 0.20,
    cycle_diff_rate: float = 0.15,
    precision_diff_rate: float = 0.10,
    output_file: str = None
) -> List[Dict]:
    """
    根据HIS结算记录列表生成对应的医保回传数据

    Args:
        his_records: HIS结算记录列表
        mapping_diff_rate: 映射差异比例
        cycle_diff_rate: 计费周期差异比例
        precision_diff_rate: 数量精度差异比例
        output_file: 输出CSV文件路径

    Returns:
        医保回传记录列表
    """
    records = []
    seed_base = random.randint(10000, 99999)

    for i, his_record in enumerate(his_records):
        seed = seed_base + i

        # 判断是否应用各类差异
        apply_mapping = random.random() < mapping_diff_rate
        apply_cycle = random.random() < cycle_diff_rate
        apply_precision = random.random() < precision_diff_rate

        record = generate_insurance_return_record(
            his_record=his_record,
            seed=seed,
            apply_mapping_diff=apply_mapping,
            apply_cycle_diff=apply_cycle,
            apply_precision_diff=apply_precision,
        )
        records.append(record)

    # 按日期排序
    records.sort(key=lambda x: x["insurance_billing_date"])

    # 输出到CSV
    if output_file:
        with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
            fieldnames = [
                "admission_id", "dept_code", "dept_name",
                "his_fee_item_code", "insurance_fee_item_code",
                "his_fee_item_name", "insurance_fee_item_name",
                "his_quantity", "insurance_quantity",
                "unit_price", "his_total_amount", "insurance_total_amount",
                "his_billing_date", "insurance_billing_date",
                "record_id",
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(records)

    return records


if __name__ == "__main__":
    from .his_settlement import generate_his_settlements

    print("生成HIS结算数据...")
    his_records = generate_his_settlements(num_records=10)
    print(f"生成了 {len(his_records)} 条HIS结算记录")

    print("\n生成医保回传数据...")
    ins_records = generate_insurance_returns(his_records)
    print(f"生成了 {len(ins_records)} 条医保回传记录")

    # 对比示例
    print("\n对比示例（HIS vs 医保）:")
    for i in range(min(3, len(his_records))):
        his = his_records[i]
        ins = ins_records[i]
        print(f"  住院号: {his['admission_id']}")
        print(f"  HIS: {his['fee_item_name']} x {his['quantity']} = {his['total_amount']}元")
        print(f"  医保: {ins['insurance_fee_item_name']} x {ins['insurance_quantity']} = {ins['insurance_total_amount']}元")
        print()