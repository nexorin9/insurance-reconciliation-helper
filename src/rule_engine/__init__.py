"""
规则引擎模块
"""

from .rules import (
    DiffType,
    DiffRecord,
    Rule,
    STANDARD_FEE_MAPPING,
    check_mapping_diff,
    check_cycle_diff,
    check_precision_diff,
    check_amount_diff,
    get_all_rules,
    get_rule_by_type,
)

from .matcher import (
    MatchingKey,
    build_matching_index,
    match_records,
    detect_diffs,
    run_matching,
)

__all__ = [
    "DiffType",
    "DiffRecord",
    "Rule",
    "STANDARD_FEE_MAPPING",
    "check_mapping_diff",
    "check_cycle_diff",
    "check_precision_diff",
    "check_amount_diff",
    "get_all_rules",
    "get_rule_by_type",
    "MatchingKey",
    "build_matching_index",
    "match_records",
    "detect_diffs",
    "run_matching",
]