"""
医保结算口径差异检测规则定义
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass
from enum import Enum


class DiffType(Enum):
    """差异类型枚举"""
    MAPPING = "mapping"           # 费用项目映射差异
    CYCLE = "cycle"               # 计费周期差异
    PRECISION = "precision"       # 数量精度差异
    AMOUNT = "amount"             # 金额差异


@dataclass
class Rule:
    """规则定义"""
    name: str
    diff_type: DiffType
    description: str
    check_func: callable
    threshold: float = 0.0


@dataclass
class DiffRecord:
    """差异记录"""
    admission_id: str
    dept_code: str
    dept_name: str
    fee_item_code: str
    fee_item_name: str
    diff_type: str
    his_value: any
    insurance_value: any
    diff_amount: float
    description: str


# 费用项目标准映射表（HIS -> 医保）
# 正常情况下应该是1:1映射
STANDARD_FEE_MAPPING = {
    "F001": "F001",  # 西药费 -> 西药费
    "F002": "F002",  # 中药费 -> 中药费
    "F003": "F003",  # 手术费 -> 手术费
    "F004": "F004",  # 检查费 -> 检查费
    "F005": "F005",  # 化验费 -> 化验费
    "F006": "F006",  # 治疗费 -> 治疗费
    "F007": "F007",  # 护理费 -> 护理费
    "F008": "F008",  # 床位费 -> 床位费
    "F009": "F009",  # 材料费 -> 材料费
    "F010": "F010",  # 其他费 -> 其他费
}


def check_mapping_diff(his_record: Dict, insurance_record: Dict) -> Tuple[bool, Dict]:
    """
    检测费用项目映射差异

    Returns:
        (is_diff, details)
    """
    his_fee_code = his_record["fee_item_code"]
    ins_fee_code = insurance_record["insurance_fee_item_code"]
    standard_code = STANDARD_FEE_MAPPING.get(his_fee_code, his_fee_code)

    is_diff = ins_fee_code != standard_code

    details = {
        "his_fee_code": his_fee_code,
        "insurance_fee_code": ins_fee_code,
        "standard_fee_code": standard_code,
        "his_fee_name": his_record["fee_item_name"],
        "insurance_fee_name": insurance_record.get("insurance_fee_item_name", ""),
    }

    return is_diff, details


def check_cycle_diff(his_record: Dict, insurance_record: Dict, threshold_days: int = 3) -> Tuple[bool, Dict]:
    """
    检测计费周期差异

    Returns:
        (is_diff, details)
    """
    from datetime import datetime

    his_date_str = his_record["billing_date"]
    ins_date_str = insurance_record["insurance_billing_date"]

    # 解析日期（格式：YYYY-MM-DD HH:MM:SS）
    try:
        his_date = datetime.strptime(his_date_str, "%Y-%m-%d %H:%M:%S")
        ins_date = datetime.strptime(ins_date_str, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        # 尝试其他格式
        try:
            his_date = datetime.strptime(his_date_str.split()[0], "%Y-%m-%d")
            ins_date = datetime.strptime(ins_date_str.split()[0], "%Y-%m-%d")
        except:
            return False, {"error": "日期格式解析失败"}

    days_diff = abs((ins_date - his_date).days)

    is_diff = days_diff > 0 and days_diff <= threshold_days

    details = {
        "his_date": his_date_str,
        "insurance_date": ins_date_str,
        "days_diff": days_diff,
        "threshold_days": threshold_days,
    }

    return is_diff, details


def check_precision_diff(his_record: Dict, insurance_record: Dict) -> Tuple[bool, Dict]:
    """
    检测数量精度差异

    Returns:
        (is_diff, details)
    """
    his_qty = his_record["quantity"]
    ins_qty = insurance_record["insurance_quantity"]

    # 如果HIS是整数，医保是浮点数且与整数值有差异
    if isinstance(his_qty, int) and isinstance(ins_qty, float):
        is_diff = abs(ins_qty - his_qty) > 0.001
    elif isinstance(his_qty, (int, float)) and isinstance(ins_qty, (int, float)):
        is_diff = abs(ins_qty - his_qty) > 0.001
    else:
        is_diff = False

    details = {
        "his_quantity": his_qty,
        "insurance_quantity": ins_qty,
        "qty_diff": abs(ins_qty - his_qty) if isinstance(his_qty, (int, float)) and isinstance(ins_qty, (int, float)) else 0,
    }

    return is_diff, details


def check_amount_diff(his_record: Dict, insurance_record: Dict, threshold_pct: float = 0.01) -> Tuple[bool, Dict]:
    """
    检测金额差异

    Returns:
        (is_diff, details)
    """
    his_amount = float(his_record["total_amount"])
    ins_amount = float(insurance_record["insurance_total_amount"])

    diff = abs(ins_amount - his_amount)
    diff_pct = diff / his_amount if his_amount > 0 else 0

    is_diff = diff_pct > threshold_pct

    details = {
        "his_amount": his_amount,
        "insurance_amount": ins_amount,
        "diff": diff,
        "diff_pct": diff_pct,
    }

    return is_diff, details


def get_all_rules() -> List[Rule]:
    """获取所有规则"""
    rules = [
        Rule(
            name="费用项目映射规则",
            diff_type=DiffType.MAPPING,
            description="检测HIS费用项目与医保费用项目的映射差异",
            check_func=check_mapping_diff,
        ),
        Rule(
            name="计费周期规则",
            diff_type=DiffType.CYCLE,
            description="检测HIS计费日期与医保计费日期的周期差异",
            check_func=check_cycle_diff,
        ),
        Rule(
            name="数量精度规则",
            diff_type=DiffType.PRECISION,
            description="检测HIS数量与医保数量的精度差异（整数vs小数）",
            check_func=check_precision_diff,
        ),
        Rule(
            name="金额差异规则",
            diff_type=DiffType.AMOUNT,
            description="检测HIS金额与医保金额的差异（超过阈值）",
            check_func=check_amount_diff,
        ),
    ]
    return rules


def get_rule_by_type(diff_type: DiffType) -> Rule:
    """根据差异类型获取规则"""
    rules = get_all_rules()
    for rule in rules:
        if rule.diff_type == diff_type:
            return rule
    return None


if __name__ == "__main__":
    print("医保结算口径差异检测规则定义")
    print("=" * 50)

    rules = get_all_rules()
    for rule in rules:
        print(f"\n规则: {rule.name}")
        print(f"  类型: {rule.diff_type.value}")
        print(f"  说明: {rule.description}")

    print("\n" + "=" * 50)
    print(f"共 {len(rules)} 条规则")