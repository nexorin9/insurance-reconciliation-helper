"""
数据模拟主入口
整合科室基础数据、HIS结算数据、医保回传数据，输出到data/目录
"""

import os
import csv
from datetime import datetime
from typing import List, Dict, Tuple

from .departments import get_departments
from .his_settlement import generate_his_settlements
from .insurance_return import generate_insurance_returns


def ensure_data_dir(data_dir: str = "data") -> None:
    """确保data目录存在"""
    os.makedirs(data_dir, exist_ok=True)
    # 创建子目录
    for subdir in ["dept_reports", "dept_appeals"]:
        os.makedirs(os.path.join(data_dir, subdir), exist_ok=True)


def generate_data(
    num_records: int = 100,
    num_depts: int = 5,
    months: int = 3,
    output_dir: str = "data",
    mapping_diff_rate: float = 0.20,
    cycle_diff_rate: float = 0.15,
    precision_diff_rate: float = 0.10,
) -> Tuple[List[Dict], List[Dict]]:
    """
    生成完整的模拟数据

    Args:
        num_records: HIS结算记录数
        num_depts: 涉及的科室数
        months: 时间跨度（月数）
        output_dir: 输出目录
        mapping_diff_rate: 费用项目映射差异比例
        cycle_diff_rate: 计费周期差异比例
        precision_diff_rate: 数量精度差异比例

    Returns:
        (HIS结算记录列表, 医保回传记录列表)
    """
    ensure_data_dir(output_dir)

    # 1. 生成HIS结算数据
    his_output = os.path.join(output_dir, "his_settlements.csv")
    his_records = generate_his_settlements(
        num_records=num_records,
        num_depts=num_depts,
        months=months,
        output_file=his_output
    )
    print(f"[数据生成] HIS结算数据: {len(his_records)} 条 -> {his_output}")

    # 2. 生成医保回传数据
    ins_output = os.path.join(output_dir, "insurance_returns.csv")
    ins_records = generate_insurance_returns(
        his_records=his_records,
        mapping_diff_rate=mapping_diff_rate,
        cycle_diff_rate=cycle_diff_rate,
        precision_diff_rate=precision_diff_rate,
        output_file=ins_output
    )
    print(f"[数据生成] 医保回传数据: {len(ins_records)} 条 -> {ins_output}")

    # 3. 生成科室数据说明文件
    dept_output = os.path.join(output_dir, "departments.csv")
    departments = get_departments()
    with open(dept_output, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=["dept_code", "dept_name", "dept_type"])
        writer.writeheader()
        writer.writerows(departments)
    print(f"[数据生成] 科室基础数据: {len(departments)} 条 -> {dept_output}")

    # 4. 生成数据格式说明
    readme_content = f"""# 数据文件说明

本目录包含医保结算差异台账生成器的模拟数据。

## 文件列表

- `departments.csv` - 科室基础数据（{len(departments)}个科室）
- `his_settlements.csv` - HIS结算数据（{len(his_records)}条记录）
- `insurance_returns.csv` - 医保平台回传数据（{len(ins_records)}条记录）

## 数据格式

### departments.csv
| 字段 | 类型 | 说明 |
|------|------|------|
| dept_code | 字符串 | 科室代码，如 D001 |
| dept_name | 字符串 | 科室名称 |
| dept_type | 字符串 | 科室类型（内科/外科/妇产科等）|

### his_settlements.csv
| 字段 | 类型 | 说明 |
|------|------|------|
| admission_id | 字符串 | 住院号 |
| dept_code | 字符串 | 科室代码 |
| dept_name | 字符串 | 科室名称 |
| fee_item_code | 字符串 | 费用项目代码 |
| fee_item_name | 字符串 | 费用项目名称 |
| quantity | 整数 | 数量 |
| unit_price | 浮点数 | 单价 |
| total_amount | 浮点数 | 总金额 |
| billing_date | 字符串 | 计费时间 |
| operator_id | 字符串 | 操作员ID |
| record_id | 字符串 | 记录ID |

### insurance_returns.csv
| 字段 | 类型 | 说明 |
|------|------|------|
| admission_id | 字符串 | 住院号 |
| dept_code | 字符串 | 科室代码 |
| dept_name | 字符串 | 科室名称 |
| his_fee_item_code | 字符串 | HIS费用项目代码 |
| insurance_fee_item_code | 字符串 | 医保费用项目代码 |
| his_fee_item_name | 字符串 | HIS费用项目名称 |
| insurance_fee_item_name | 字符串 | 医保费用项目名称 |
| his_quantity | 整数 | HIS数量 |
| insurance_quantity | 浮点数 | 医保数量 |
| unit_price | 浮点数 | 单价 |
| his_total_amount | 浮点数 | HIS总金额 |
| insurance_total_amount | 浮点数 | 医保总金额 |
| his_billing_date | 字符串 | HIS计费时间 |
| insurance_billing_date | 字符串 | 医保计费时间 |
| record_id | 字符串 | 医保记录ID |

## 差异说明

本数据已植入三种口径差异用于测试：

1. **费用项目映射差异（{mapping_diff_rate*100:.0f}%）**：HIS费用项目与医保费用项目映射不一致
2. **计费周期差异（{cycle_diff_rate*100:.0f}%）**：计费日期存在1-3天偏移
3. **数量精度差异（{precision_diff_rate*100:.0f}%）**：数量从整数变为带小数

生成时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
    readme_output = os.path.join(output_dir, "README.md")
    with open(readme_output, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    print(f"[数据生成] 数据说明文件 -> {readme_output}")

    return his_records, ins_records


def load_data(data_dir: str = "data") -> Tuple[List[Dict], List[Dict]]:
    """
    从data目录加载模拟数据

    Returns:
        (HIS结算记录列表, 医保回传记录列表)
    """
    his_file = os.path.join(data_dir, "his_settlements.csv")
    ins_file = os.path.join(data_dir, "insurance_returns.csv")

    his_records = []
    ins_records = []

    # 读取HIS数据
    if os.path.exists(his_file):
        with open(his_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            his_records = list(reader)
            # 转换数值类型
            for r in his_records:
                r['quantity'] = int(r['quantity'])
                r['unit_price'] = float(r['unit_price'])
                r['total_amount'] = float(r['total_amount'])

    # 读取医保数据
    if os.path.exists(ins_file):
        with open(ins_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            ins_records = list(reader)
            # 转换数值类型
            for r in ins_records:
                r['his_quantity'] = int(r['his_quantity'])
                r['insurance_quantity'] = float(r['insurance_quantity'])
                r['unit_price'] = float(r['unit_price'])
                r['his_total_amount'] = float(r['his_total_amount'])
                r['insurance_total_amount'] = float(r['insurance_total_amount'])

    return his_records, ins_records


if __name__ == "__main__":
    print("=" * 50)
    print("医保结算差异台账 - 数据生成器")
    print("=" * 50)
    print()

    his_records, ins_records = generate_data(
        num_records=100,
        num_depts=5,
        months=3,
        output_dir="data",
    )

    print()
    print("=" * 50)
    print(f"数据生成完成！")
    print(f"  HIS结算记录: {len(his_records)} 条")
    print(f"  医保回传记录: {len(ins_records)} 条")
    print("=" * 50)