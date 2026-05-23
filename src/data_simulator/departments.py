"""
科室基础数据生成模块
模拟15个科室的基础信息
"""

import random
from typing import List, Dict

# 科室类型枚举
DEPT_TYPES = [
    "内科", "外科", "妇产科", "儿科", "骨科",
    "神经科", "心内科", "肿瘤科", "眼科", "耳鼻喉科",
    "口腔科", "皮肤科", "急诊科", "ICU", "中医科"
]

# 科室基础数据
DEPARTMENTS = [
    {"dept_code": "D001", "dept_name": "心内科", "dept_type": "内科"},
    {"dept_code": "D002", "dept_name": "神经内科", "dept_type": "内科"},
    {"dept_code": "D003", "dept_name": "呼吸内科", "dept_type": "内科"},
    {"dept_code": "D004", "dept_name": "消化内科", "dept_type": "内科"},
    {"dept_code": "D005", "dept_name": "普通外科", "dept_type": "外科"},
    {"dept_code": "D006", "dept_name": "骨科", "dept_type": "外科"},
    {"dept_code": "D007", "dept_name": "神经外科", "dept_type": "外科"},
    {"dept_code": "D008", "dept_name": "妇产科", "dept_type": "妇产科"},
    {"dept_code": "D009", "dept_name": "儿科", "dept_type": "儿科"},
    {"dept_code": "D010", "dept_name": "ICU", "dept_type": "ICU"},
    {"dept_code": "D011", "dept_name": "急诊科", "dept_type": "急诊科"},
    {"dept_code": "D012", "dept_name": "肿瘤科", "dept_type": "肿瘤科"},
    {"dept_code": "D013", "dept_name": "眼科", "dept_type": "眼科"},
    {"dept_code": "D014", "dept_name": "中医科", "dept_type": "中医科"},
    {"dept_code": "D015", "dept_name": "口腔科", "dept_type": "口腔科"},
]


def get_departments() -> List[Dict]:
    """获取所有科室基础数据"""
    return DEPARTMENTS.copy()


def get_department_by_code(dept_code: str) -> Dict:
    """根据科室代码获取科室信息"""
    for dept in DEPARTMENTS:
        if dept["dept_code"] == dept_code:
            return dept.copy()
    return None


def get_departments_by_type(dept_type: str) -> List[Dict]:
    """根据科室类型获取科室列表"""
    return [dept.copy() for dept in DEPARTMENTS if dept["dept_type"] == dept_type]


def get_random_departments(n: int = 5) -> List[Dict]:
    """随机获取n个科室"""
    return random.sample(DEPARTMENTS, min(n, len(DEPARTMENTS)))


if __name__ == "__main__":
    print("科室基础数据:")
    for dept in DEPARTMENTS:
        print(f"  {dept['dept_code']}: {dept['dept_name']} ({dept['dept_type']})")
    print(f"\n共 {len(DEPARTMENTS)} 个科室")