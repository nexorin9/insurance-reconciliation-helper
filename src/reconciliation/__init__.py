"""
台账生成器模块
"""

from .table_generator import (
    summarize_by_department,
    summarize_by_fee_item,
    summarize_by_diff_type,
    generate_reconciliation_summary,
)

from .dept_report import (
    generate_dept_reports,
    get_dept_summary,
)

__all__ = [
    "summarize_by_department",
    "summarize_by_fee_item",
    "summarize_by_diff_type",
    "generate_reconciliation_summary",
    "generate_dept_reports",
    "get_dept_summary",
]