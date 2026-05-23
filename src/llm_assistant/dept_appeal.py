"""
科室申诉汇总生成器
对每个科室的差异台账，生成科室级申诉汇总材料草稿
"""

import os
from typing import List, Dict
from collections import defaultdict

from ..rule_engine import DiffRecord
from .draft_generator import generate_appeal_text, call_mock_llm


def generate_dept_appeal_summary(
    dept_code: str,
    dept_name: str,
    diffs: List[DiffRecord],
    use_mock: bool = True,
) -> str:
    """
    生成科室级申诉汇总材料

    Args:
        dept_code: 科室代码
        dept_name: 科室名称
        diffs: 该科室所有差异记录
        use_mock: 是否使用mock LLM

    Returns:
        科室申诉汇总材料文本
    """
    # 按差异类型分组统计
    by_type = defaultdict(list)
    for diff in diffs:
        by_type[diff.diff_type].append(diff)

    # 汇总各类型差异数量和金额
    type_summary = []
    for diff_type, type_diffs in by_type.items():
        total_amount = sum(d.diff_amount for d in type_diffs)
        type_summary.append({
            "type": diff_type,
            "count": len(type_diffs),
            "amount": total_amount,
        })

    # 按金额排序
    type_summary.sort(key=lambda x: x["amount"], reverse=True)

    # 构建汇总文本
    lines = [
        "# " + dept_name + "医保结算差异申诉汇总",
        "",
        "**科室代码：** " + dept_code,
        "**科室名称：** " + dept_name,
        "**差异总条数：** " + str(len(diffs)) + " 条",
        "**差异总金额：** " + f"{sum(d.diff_amount for d in diffs):.2f}" + " 元",
        "",
        "## 差异类型分布",
        "",
        "| 差异类型 | 条数 | 差异金额 |",
        "|----------|------|----------|",
    ]

    for item in type_summary:
        type_name_map = {
            "mapping": "费用项目映射差异",
            "cycle": "计费周期差异",
            "precision": "数量精度差异",
            "amount": "金额差异",
        }
        type_name = type_name_map.get(item["type"], item["type"])
        lines.append("| " + type_name + " | " + str(item['count']) + " | " + f"{item['amount']:.2f}元" + " |")

    lines.append("")
    lines.append("## 差异概述")
    lines.append("")

    # 生成各类型差异的概述
    for item in type_summary:
        diff_type = item["type"]
        type_diffs = by_type[diff_type]
        type_name_map = {
            "mapping": "费用项目映射差异",
            "cycle": "计费周期差异",
            "precision": "数量精度差异",
            "amount": "金额差异",
        }
        type_name = type_name_map.get(diff_type, diff_type)

        lines.append("### " + type_name)
        lines.append("")
        lines.append("共 " + str(item['count']) + " 条，差异金额 " + f"{item['amount']:.2f}" + " 元。")
        lines.append("")

        # 列出前3条详情
        for diff in type_diffs[:3]:
            lines.append("- 住院号 " + diff.admission_id + "：" + diff.description)
        if len(type_diffs) > 3:
            lines.append("- ... 还有 " + str(len(type_diffs) - 3) + " 条类似差异")
        lines.append("")

    lines.append("## 申诉理由")
    lines.append("")

    # 调用LLM生成申诉理由（如果是mock模式则用预设文本）
    if use_mock:
        total_amount = sum(d.diff_amount for d in diffs)
        type_items = []
        for s in type_summary:
            type_items.append(s["type"] + str(s["count"]) + "条")
        type_dist = ", ".join(type_items)
        llm_prompt = "科室" + dept_name + "医保结算存在" + str(len(diffs)) + "条差异，总金额" + \
            f"{total_amount:.2f}元。\n差异类型分布：" + type_dist + "。\n请用对账说明语气生成申诉理由。"
        appeal_reason = call_mock_llm(llm_prompt)
    else:
        appeal_reason = "经核查，上述差异系我院信息系统与医保平台对接过程中产生的口径差异，非主观故意。建议结合系统整改措施予以认可。"

    lines.append(appeal_reason)
    lines.append("")
    lines.append("## 整改措施")
    lines.append("")
    lines.append("1. 信息科已排查系统对接问题，更新费用项目对照表；")
    lines.append("2. 医保办加强日清日结对账，发现问题及时反馈；")
    lines.append("3. 计划于下月完成全量历史数据排查。")
    lines.append("")
    lines.append("## 附件清单")
    lines.append("")
    lines.append("1. 科室差异明细表（" + dept_code + "_差异明细.csv）")
    lines.append("2. 单项申诉材料（见各单项.txt文件）")
    lines.append("")
    lines.append("---")
    lines.append("*本汇总由系统自动生成，生成时间：自动获取*")

    return "\n".join(lines)


def generate_dept_appeals(
    diffs: List[DiffRecord],
    output_dir: str = "data/dept_appeals",
    use_mock: bool = True,
) -> List[str]:
    """
    为每个科室生成申诉汇总材料

    Returns:
        生成的科室申诉文件路径列表
    """
    os.makedirs(output_dir, exist_ok=True)

    # 按科室分组
    dept_diffs = defaultdict(list)
    for diff in diffs:
        dept_diffs[(diff.dept_code, diff.dept_name)].append(diff)

    output_files = []
    for (dept_code, dept_name), dept_diff_list in dept_diffs.items():
        # 生成科室申诉汇总
        content = generate_dept_appeal_summary(
            dept_code=dept_code,
            dept_name=dept_name,
            diffs=dept_diff_list,
            use_mock=use_mock,
        )

        # 写入文件
        filename = dept_code + "_" + dept_name + "_申诉汇总.md"
        filepath = os.path.join(output_dir, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        output_files.append(filepath)
        print("[科室申诉] " + dept_name + ": " + str(len(dept_diff_list)) + " 条差异 -> " + filepath)

    return output_files


if __name__ == "__main__":
    print("科室申诉汇总生成器测试")
    print("=" * 50)

    from ..data_simulator import generate_data
    from ..rule_engine import run_matching

    his, ins = generate_data(num_records=50, output_dir="data")
    diffs = run_matching(his, ins, output_file="data/diff_records.csv")

    if diffs:
        files = generate_dept_appeals(diffs)
        print("\n生成了 " + str(len(files)) + " 份科室申诉汇总")
    else:
        print("无差异记录")