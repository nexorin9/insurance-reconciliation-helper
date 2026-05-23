"""
申诉材料草稿生成器
LLM辅助生成对账说明语气申诉材料（弱LLM，仅措辞生成）
"""

import os
import random
from typing import List, Dict, Optional
from dataclasses import dataclass

from ..rule_engine import DiffRecord


# 申诉材料模板（对账说明语气，不用法庭隐喻）
APPEAL_TEMPLATES = {
    "mapping": """## {fee_item_name}费用项目映射差异说明

住院号：{admission_id}
科室：{dept_name}

**情况说明：**
经核查，本次结算中{his_value}项目与医保回传{insurance_value}项目存在映射口径差异。该差异系我院信息系统与医保平台在费用项目对照过程中，由于部分项目编码对照不完整导致的系统性问题。

**差异原因：**
根据《关于规范医疗服务价格管理工作的通知》要求，医疗机构应严格执行医疗服务价格项目规范。我院信息科已排查系统对接日志，确认该差异为两岸项目编码映射规则不一致所致。

**整改措施：**
1. 信息科已更新费用项目对照表，确保与医保平台最新编码规则一致；
2. 医保办将加强对账审核，发现类似问题及时反馈；
3. 计划于{next_month}月前完成全量历史数据排查。

**经办人：** {operator}
**复核人：**
**联系电话：**
""",
    "cycle": """## 计费周期差异说明

住院号：{admission_id}
科室：{dept_name}

**情况说明：**
本次结算发现HIS系统计费日期与医保平台回传日期存在差异。HIS系统记录计费日期为{his_value}，医保平台回传日期为{insurance_value}，相差{days_diff}天。

**差异原因：**
经查，系医保信息系统与HIS系统时间同步机制存在延迟，导致部分计费记录在日期归属上产生差异。该差异不影响患者实际费用，仅为账务处理时间点不同。

**整改措施：**
1. 信息科已调整HIS系统时间同步机制，确保与医保平台时钟一致；
2. 收费窗口加强对医保回传数据的时效性核对；
3. 建立日清日结对账机制，及时发现并纠正类似问题。

**经办人：** {operator}
**复核人：**
**联系电话：**
""",
    "precision": """## 数量精度差异说明

住院号：{admission_id}
科室：{dept_name}

**情况说明：**
本次结算发现HIS系统记录数量与医保回传数量存在精度差异。HIS系统记录数量为{his_value}，医保平台回传数量为{insurance_value}。

**差异原因：**
经核查，该差异系HIS系统与医保信息系统在数量字段精度处理规则不一致所致。HIS系统按整数统计，医保平台按项目明细保留小数。

**整改措施：**
1. 信息科将统一数量字段精度处理规则；
2. 医保办在月度对账中增加精度核对项目；
3. 与医保主管部门沟通明确精度处理标准。

**经办人：** {operator}
**复核人：**
**联系电话：**
""",
    "amount": """## 金额差异说明

住院号：{admission_id}
科室：{dept_name}

**情况说明：**
本次结算发现HIS系统结算金额与医保回传金额存在差异。HIS结算金额为{his_value}元，医保回传金额为{insurance_value}元，差异金额为{diff_amount:.2f}元。

**差异原因：**
经初步分析，该差异可能由以下原因导致：
1. 费用项目映射差异导致的计价规则不同；
2. 计费周期差异导致的汇总口径不同；
3. 数量精度差异导致的计算结果偏差。

具体原因需进一步核查原始计费明细。

**整改措施：**
1. 医保办联系相关科室核实患者费用明细；
2. 如确属系统问题，协调信息科排查整改；
3. 在结算系统中增加差异预警机制。

**经办人：** {operator}
**复核人：**
**联系电话：**
""",
}


def generate_appeal_text(
    diff: DiffRecord,
    operator: str = "医保办",
    next_month: str = None,
) -> str:
    """
    为单条差异记录生成申诉材料文本

    Args:
        diff: 差异记录
        operator: 经办人
        next_month: 计划完成月份

    Returns:
        申诉材料文本
    """
    import datetime

    if next_month is None:
        now = datetime.datetime.now()
        next_month_dt = now + datetime.timedelta(days=30)
        next_month = next_month_dt.strftime("%Y年%m月")

    template = APPEAL_TEMPLATES.get(
        diff.diff_type,
        APPEAL_TEMPLATES["amount"]
    )

    # 计算天数差（如果是周期差异）
    days_diff = 0
    if diff.diff_type == "cycle":
        try:
            from datetime import datetime
            his_date = datetime.strptime(str(diff.his_value), "%Y-%m-%d %H:%M:%S")
            ins_date = datetime.strptime(str(diff.insurance_value), "%Y-%m-%d %H:%M:%S")
            days_diff = abs((ins_date - his_date).days)
        except:
            days_diff = 0

    return template.format(
        admission_id=diff.admission_id,
        dept_name=diff.dept_name,
        fee_item_name=diff.fee_item_name,
        his_value=diff.his_value,
        insurance_value=diff.insurance_value,
        diff_amount=diff.diff_amount,
        days_diff=days_diff,
        operator=operator,
        next_month=next_month,
    )


def generate_appeals_for_diffs(
    diffs: List[DiffRecord],
    output_dir: str = "data/dept_appeals",
    use_mock: bool = True,
) -> List[str]:
    """
    为每条差异记录生成申诉材料

    Args:
        diffs: 差异记录列表
        output_dir: 输出目录
        use_mock: 是否使用mock LLM（True时直接返回模板内容）

    Returns:
        生成的申诉材料文件路径列表
    """
    os.makedirs(output_dir, exist_ok=True)

    output_files = []

    for diff in diffs:
        # 生成文件名
        filename = f"{diff.admission_id}_{diff.fee_item_code}_{diff.diff_type}.txt"
        filepath = os.path.join(output_dir, filename)

        # 生成申诉材料
        text = generate_appeal_text(diff)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(text)

        output_files.append(filepath)

    print(f"[申诉草稿] 生成了 {len(output_files)} 份申诉材料 -> {output_dir}/")

    return output_files


# Mock LLM生成器（用于无API Key情况）
MOCK_LLM_RESPONSES = [
    "根据医保结算相关规范，建议在申诉材料中详细说明差异原因及整改措施。",
    "经核查，该差异系系统对接口径不一致所致，建议补充情况说明。",
    "建议在申诉材料中附上原始计费明细，以便医保部门核查。",
    "该差异属于口径差异范畴，可在申诉中说明系统原因。",
]


def call_mock_llm(prompt: str) -> str:
    """Mock LLM调用（无API Key时使用）"""
    return random.choice(MOCK_LLM_RESPONSES)


if __name__ == "__main__":
    print("申诉材料草稿生成器测试")
    print("=" * 50)

    from ..data_simulator import generate_data
    from ..rule_engine import run_matching

    his, ins = generate_data(num_records=30, output_dir="data")
    diffs = run_matching(his, ins, output_file="data/diff_records.csv")

    if diffs:
        files = generate_appeals_for_diffs(diffs)
        print(f"\n生成了 {len(files)} 份申诉材料")

        # 显示第一份
        if files:
            print("\n示例（第一份申诉材料）:")
            with open(files[0], 'r', encoding='utf-8') as f:
                print(f.read()[:500])
    else:
        print("无差异记录")