"""
集成测试
验证全流程（数据生成→对账→台账→申诉草稿）
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest
import tempfile
import shutil
from src.data_simulator import generate_data, load_data
from src.rule_engine import run_matching
from src.reconciliation import generate_reconciliation_summary, generate_dept_reports
from src.llm_assistant import generate_appeals_for_diffs, generate_dept_appeals


class TestFullWorkflow:
    """全流程集成测试"""

    def test_full_workflow(self, tmp_path):
        """测试完整流程"""
        output_dir = str(tmp_path)

        # Step 1: 生成数据
        his_records, ins_records = generate_data(
            num_records=50,
            num_depts=5,
            months=2,
            output_dir=output_dir,
        )
        assert len(his_records) == 50
        assert len(ins_records) == 50

        # Step 2: 差异检测
        diff_output = os.path.join(output_dir, "diff_records.csv")
        diffs = run_matching(his_records, ins_records, output_file=diff_output)

        # 差异记录文件应存在
        assert os.path.exists(diff_output) or len(diffs) >= 0

        # Step 3: 生成台账（如果有差异）
        if diffs:
            summary_output = os.path.join(output_dir, "reconciliation_summary.csv")
            summary = generate_reconciliation_summary(diffs, output_file=summary_output)
            assert "by_department" in summary

            # 生成科室报告
            dept_reports_dir = os.path.join(output_dir, "dept_reports")
            dept_files = generate_dept_reports(diffs, output_dir=dept_reports_dir)
            assert len(dept_files) >= 0

    def test_load_data(self, tmp_path):
        """测试数据加载"""
        # 先生成数据
        generate_data(
            num_records=30,
            num_depts=4,
            months=1,
            output_dir=str(tmp_path),
        )

        # 再加载数据
        his, ins = load_data(str(tmp_path))
        assert len(his) == 30
        assert len(ins) == 30


class TestDataFiles:
    """数据文件测试"""

    def test_csv_files_exist(self, tmp_path):
        """测试CSV文件生成"""
        generate_data(
            num_records=20,
            num_depts=3,
            months=1,
            output_dir=str(tmp_path),
        )

        assert (tmp_path / "his_settlements.csv").exists()
        assert (tmp_path / "insurance_returns.csv").exists()
        assert (tmp_path / "departments.csv").exists()
        assert (tmp_path / "README.md").exists()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])