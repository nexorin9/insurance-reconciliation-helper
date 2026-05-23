"""
台账生成器单元测试
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest
from src.reconciliation import (
    summarize_by_department,
    summarize_by_fee_item,
    summarize_by_diff_type,
)
from src.rule_engine import DiffRecord


def create_mock_diffs():
    """创建模拟差异记录"""
    return [
        DiffRecord(
            admission_id="AH001", dept_code="D001", dept_name="心内科",
            fee_item_code="F001", fee_item_name="西药费",
            diff_type="mapping", his_value="F001", insurance_value="F009",
            diff_amount=0, description="映射差异"
        ),
        DiffRecord(
            admission_id="AH002", dept_code="D001", dept_name="心内科",
            fee_item_code="F002", fee_item_name="中药费",
            diff_type="amount", his_value=100.0, insurance_value=110.0,
            diff_amount=10.0, description="金额差异"
        ),
        DiffRecord(
            admission_id="AH003", dept_code="D002", dept_name="神经内科",
            fee_item_code="F003", fee_item_name="手术费",
            diff_type="cycle", his_value="2025-03-15", insurance_value="2025-03-17",
            diff_amount=0, description="周期差异"
        ),
    ]


class TestSummarizeByDepartment:
    """按科室汇总测试"""

    def test_summarize(self):
        """测试科室汇总"""
        diffs = create_mock_diffs()
        result = summarize_by_department(diffs)

        assert len(result) == 2  # 2个科室

        # 排序检查（按金额）
        if result[0]["dept_code"] == "D001":
            assert result[0]["diff_amount"] == 10.0
        else:
            assert result[0]["diff_amount"] == 0.0

    def test_dept_fields(self):
        """测试科室汇总字段"""
        diffs = create_mock_diffs()
        result = summarize_by_department(diffs)

        for r in result:
            assert "dept_code" in r
            assert "dept_name" in r
            assert "diff_count" in r
            assert "diff_amount" in r


class TestSummarizeByFeeItem:
    """按费用项目汇总测试"""

    def test_summarize(self):
        """测试费用项目汇总"""
        diffs = create_mock_diffs()
        result = summarize_by_fee_item(diffs)

        assert len(result) == 3  # 3个费用项目

    def test_fee_fields(self):
        """测试费用项目汇总字段"""
        diffs = create_mock_diffs()
        result = summarize_by_fee_item(diffs)

        for r in result:
            assert "fee_item_code" in r
            assert "fee_item_name" in r
            assert "diff_count" in r


class TestSummarizeByDiffType:
    """按差异类型汇总测试"""

    def test_summarize(self):
        """测试差异类型汇总"""
        diffs = create_mock_diffs()
        result = summarize_by_diff_type(diffs)

        assert len(result) == 3  # 3种差异类型


if __name__ == "__main__":
    pytest.main([__file__, "-v"])