"""
数据模拟层模块
生成模拟的HIS结算数据和医保回传数据
"""

from .departments import (
    DEPARTMENTS,
    DEPT_TYPES,
    get_departments,
    get_department_by_code,
    get_departments_by_type,
    get_random_departments,
)

from .his_settlement import (
    FEE_ITEMS,
    generate_admission_id,
    generate_his_settlement_record,
    generate_his_settlements,
)

from .insurance_return import (
    HIS_TO_INSURANCE_FEE_MAPPING,
    get_insurance_fee_code,
    adjust_billing_date,
    adjust_quantity,
    generate_insurance_return_record,
    generate_insurance_returns,
)

from .generator import (
    generate_data,
    load_data,
    ensure_data_dir,
)

__all__ = [
    "DEPARTMENTS",
    "DEPT_TYPES",
    "get_departments",
    "get_department_by_code",
    "get_departments_by_type",
    "get_random_departments",
    "FEE_ITEMS",
    "generate_admission_id",
    "generate_his_settlement_record",
    "generate_his_settlements",
    "HIS_TO_INSURANCE_FEE_MAPPING",
    "get_insurance_fee_code",
    "adjust_billing_date",
    "adjust_quantity",
    "generate_insurance_return_record",
    "generate_insurance_returns",
    "generate_data",
    "load_data",
    "ensure_data_dir",
]