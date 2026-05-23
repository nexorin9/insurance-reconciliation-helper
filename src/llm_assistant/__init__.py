"""
LLM辅助模块
"""

from .draft_generator import (
    APPEAL_TEMPLATES,
    generate_appeal_text,
    generate_appeals_for_diffs,
    call_mock_llm,
)

from .dept_appeal import (
    generate_dept_appeal_summary,
    generate_dept_appeals,
)

__all__ = [
    "APPEAL_TEMPLATES",
    "generate_appeal_text",
    "generate_appeals_for_diffs",
    "call_mock_llm",
    "generate_dept_appeal_summary",
    "generate_dept_appeals",
]