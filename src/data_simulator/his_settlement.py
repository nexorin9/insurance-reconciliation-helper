"""
HIS结算数据生成器
模拟医院结算系统导出的数据
"""

import random
import csv
from datetime import datetime, timedelta
from typing import List, Dict
from .departments import get_departments


# 费用项目定义
FEE_ITEMS = [
    {"code": "F001", "name": "西药费", "base_price_range": (10, 500)},
    {"code": "F002", "name": "中药费", "base_price_range": (20, 300)},
    {"code": "F003", "name": "手术费", "base_price_range": (500, 5000)},
    {"code": "F004", "name": "检查费", "base_price_range": (50, 800)},
    {"code": "F005", "name": "化验费", "base_price_range": (20, 400)},
    {"code": "F006", "name": "治疗费", "base_price_range": (30, 600)},
    {"code": "F007", "name": "护理费", "base_price_range": (10, 100)},
    {"code": "F008", "name": "床位费", "base_price_range": (30, 150)},
    {"code": "F009", "name": "材料费", "base_price_range": (50, 2000)},
    {"code": "F010", "name": "其他费", "base_price_range": (5, 100)},
]


def generate_admission_id(seed: int) -> str:
    """生成住院号"""
    random.seed(seed)
    year = 2025
    month = random.randint(1, 12)
    day = random.randint(1, 28)
    seq = random.randint(1, 999)
    return f"AH{year}{month:02d}{day:02d}{seq:03d}"


def generate_his_settlement_record(
    admission_id: str,
    dept_code: str,
    dept_name: str,
    billing_date: datetime,
    seed: int
) -> Dict:
    """生成单条HIS结算记录"""
    random.seed(seed)

    # 随机选择费用项目
    fee_item = random.choice(FEE_ITEMS)
    base_price = random.uniform(*fee_item["base_price_range"])

    # 生成数量（整数，部分项目可能有多次计费）
    quantity = random.randint(1, 10) if random.random() > 0.3 else 1

    # 计算金额（保留2位小数）
    unit_price = round(base_price, 2)
    total_amount = round(unit_price * quantity, 2)

    return {
        "admission_id": admission_id,
        "dept_code": dept_code,
        "dept_name": dept_name,
        "fee_item_code": fee_item["code"],
        "fee_item_name": fee_item["name"],
        "quantity": quantity,
        "unit_price": unit_price,
        "total_amount": total_amount,
        "billing_date": billing_date.strftime("%Y-%m-%d %H:%M:%S"),
        "operator_id": f"OP{random.randint(1000, 9999)}",
        "record_id": f"HIS{admission_id[-8:]}{fee_item['code']}{random.randint(100, 999)}",
    }


def generate_his_settlements(
    num_records: int = 100,
    num_depts: int = 5,
    months: int = 3,
    output_file: str = None
) -> List[Dict]:
    """
    生成HIS结算数据

    Args:
        num_records: 生成的记录数
        num_depts: 涉及的科室数
        months: 时间跨度（月数）
        output_file: 输出CSV文件路径

    Returns:
        HIS结算记录列表
    """
    departments = get_departments()
    selected_depts = random.sample(departments, min(num_depts, len(departments)))

    # 生成时间范围
    end_date = datetime(2026, 3, 31)
    start_date = end_date - timedelta(days=months * 30)

    records = []
    seed_base = random.randint(10000, 99999)

    for i in range(num_records):
        seed = seed_base + i

        # 随机选择科室
        dept = random.choice(selected_depts)

        # 随机生成计费日期
        days_offset = random.randint(0, (end_date - start_date).days)
        billing_date = start_date + timedelta(days=days_offset)

        # 生成住院号（同一患者可能多次计费）
        patient_seed = (i // 10) + seed_base
        admission_id = generate_admission_id(patient_seed)

        record = generate_his_settlement_record(
            admission_id=admission_id,
            dept_code=dept["dept_code"],
            dept_name=dept["dept_name"],
            billing_date=billing_date,
            seed=seed
        )
        records.append(record)

    # 按日期排序
    records.sort(key=lambda x: x["billing_date"])

    # 输出到CSV
    if output_file:
        with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
            fieldnames = [
                "admission_id", "dept_code", "dept_name", "fee_item_code",
                "fee_item_name", "quantity", "unit_price", "total_amount",
                "billing_date", "operator_id", "record_id"
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(records)

    return records


if __name__ == "__main__":
    print("生成HIS结算数据示例...")
    records = generate_his_settlements(num_records=20)
    print(f"生成了 {len(records)} 条HIS结算记录")
    for r in records[:3]:
        print(f"  {r['admission_id']} | {r['dept_name']} | {r['fee_item_name']} | {r['total_amount']}元")