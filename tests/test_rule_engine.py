"""
规则引擎单元测试
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest
from src.rule_engine import (
    check_mapping_diff,
    check_cycle_diff,
    check_precision_diff,
    check_amount_diff,
    get_all_rules,
    DiffRecord,
)


class TestMappingDiff:
    """费用项目映射差异检测测试"""

    def test_no_mapping_diff(self):
        """测试无映射差异"""
        his_record = {"fee_item_code": "F001", "fee_item_name": "西药费"}
        ins_record = {"insurance_fee_item_code": "F001"}
        is_diff, details = check_mapping_diff(his_record, ins_record)
        assert not is_diff

    def test_with_mapping_diff(self):
        """测试有映射差异"""
        his_record = {"fee_item_code": "F001", "fee_item_name": "西药费"}
        ins_record = {"insurance_fee_item_code": "F009"}  # 映射为材料费
        is_diff, details = check_mapping_diff(his_record, ins_record)
        assert is_diff
        assert details["his_fee_code"] == "F001"
        assert details["insurance_fee_code"] == "F009"


class TestCycleDiff:
    """计费周期差异检测测试"""

    def test_no_cycle_diff(self):
        """测试无周期差异（同一天）"""
        his_record = {"billing_date": "2025-03-15 10:30:00"}
        ins_record = {"insurance_billing_date": "2025-03-15 14:00:00"}
        is_diff, details = check_cycle_diff(his_record, ins_record)
        assert not is_diff

    def test_with_cycle_diff(self):
        """测试有周期差异（差2天）"""
        his_record = {"billing_date": "2025-03-15 10:30:00"}
        ins_record = {"insurance_billing_date": "2025-03-17 10:30:00"}
        is_diff, details = check_cycle_diff(his_record, ins_record)
        assert is_diff
        assert details["days_diff"] == 2


class TestPrecisionDiff:
    """数量精度差异检测测试"""

    def test_no_precision_diff(self):
        """测试无精度差异"""
        his_record = {"quantity": 5}
        ins_record = {"insurance_quantity": 5.0}
        is_diff, details = check_precision_diff(his_record, ins_record)
        assert not is_diff

    def test_with_precision_diff(self):
        """测试有精度差异"""
        his_record = {"quantity": 5}
        ins_record = {"insurance_quantity": 5.5}
        is_diff, details = check_precision_diff(his_record, ins_record)
        assert is_diff
        assert details["his_quantity"] == 5
        assert details["insurance_quantity"] == 5.5


class TestAmountDiff:
    """金额差异检测测试"""

    def test_no_amount_diff(self):
        """测试无金额差异"""
        his_record = {"total_amount": 1000.0}
        ins_record = {"insurance_total_amount": 1000.0}
        is_diff, details = check_amount_diff(his_record, ins_record)
        assert not is_diff

    def test_with_amount_diff(self):
        """测试有金额差异"""
        his_record = {"total_amount": 1000.0}
        ins_record = {"insurance_total_amount": 1100.0}
        is_diff, details = check_amount_diff(his_record, ins_record)
        assert is_diff
        assert details["diff"] == 100.0


class TestRules:
    """规则测试"""

    def test_get_all_rules(self):
        """测试获取所有规则"""
        rules = get_all_rules()
        assert len(rules) == 4
        assert all(hasattr(r, "name") for r in rules)
        assert all(hasattr(r, "diff_type") for r in rules)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])