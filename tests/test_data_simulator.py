"""
数据模拟层单元测试
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest
from src.data_simulator import (
    get_departments,
    get_department_by_code,
    get_departments_by_type,
    generate_his_settlements,
    generate_admission_id,
    generate_data,
)


class TestDepartments:
    """科室基础数据测试"""

    def test_get_departments(self):
        """测试获取所有科室"""
        depts = get_departments()
        assert len(depts) == 15
        assert all("dept_code" in d for d in depts)
        assert all("dept_name" in d for d in depts)

    def test_get_department_by_code(self):
        """测试按代码获取科室"""
        dept = get_department_by_code("D001")
        assert dept is not None
        assert dept["dept_name"] == "心内科"

        dept = get_department_by_code("INVALID")
        assert dept is None

    def test_get_departments_by_type(self):
        """测试按类型获取科室"""
        neike = get_departments_by_type("内科")
        assert len(neike) == 4  # 心内、神内、呼吸、消化学

        waike = get_departments_by_type("外科")
        assert len(waike) == 3  # 普外、骨科、神外


class TestHISSettlement:
    """HIS结算数据生成器测试"""

    def test_generate_admission_id(self):
        """测试住院号生成"""
        id1 = generate_admission_id(12345)
        id2 = generate_admission_id(12345)
        assert id1 == id2  # 相同种子应生成相同ID
        assert id1.startswith("AH")

    def test_generate_his_settlements_fields(self):
        """测试HIS结算记录字段完整性"""
        records = generate_his_settlements(num_records=10, num_depts=3, months=1)
        assert len(records) == 10

        for r in records:
            required_fields = [
                "admission_id", "dept_code", "dept_name",
                "fee_item_code", "fee_item_name",
                "quantity", "unit_price", "total_amount",
                "billing_date", "operator_id", "record_id"
            ]
            for field in required_fields:
                assert field in r, f"Missing field: {field}"

    def test_generate_his_settlements_quantity(self):
        """测试数量合理性"""
        records = generate_his_settlements(num_records=20, num_depts=5, months=2)
        for r in records:
            assert r["quantity"] >= 1
            assert r["unit_price"] > 0
            assert r["total_amount"] > 0

    def test_generate_to_file(self, tmp_path):
        """测试输出到CSV"""
        output_file = tmp_path / "test_his.csv"
        records = generate_his_settlements(
            num_records=10,
            num_depts=3,
            months=1,
            output_file=str(output_file)
        )
        assert output_file.exists()
        assert len(records) == 10


class TestDataGenerator:
    """数据生成主入口测试"""

    def test_generate_data(self, tmp_path):
        """测试完整数据生成"""
        his, ins = generate_data(
            num_records=20,
            num_depts=4,
            months=2,
            output_dir=str(tmp_path),
        )
        assert len(his) == 20
        assert len(ins) == 20

        # 检查文件生成
        assert (tmp_path / "his_settlements.csv").exists()
        assert (tmp_path / "insurance_returns.csv").exists()
        assert (tmp_path / "departments.csv").exists()
        assert (tmp_path / "README.md").exists()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])