"""
LLM辅助模块主入口
"""

import os
import sys
from typing import List, Dict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.data_simulator import load_data, generate_data
from src.rule_engine import run_matching
from src.llm_assistant import (
    generate_appeals_for_diffs,
    generate_dept_appeals,
)


def check_api_key() -> bool:
    """检查是否配置了OpenAI API Key"""
    return bool(os.environ.get("OPENAI_API_KEY"))


def generate_drafts(
    input_dir: str = "data",
    output_dir: str = "data",
    generate_if_missing: bool = True,
) -> List[str]:
    """
    生成申诉材料草稿

    Returns:
        生成的文件路径列表
    """
    # 检查API Key
    has_api_key = check_api_key()
    use_mock = not has_api_key

    if use_mock:
        print("[申诉草稿] 未检测到OPENAI_API_KEY，使用Mock模式生成")
    else:
        print("[申诉草稿] 检测到OPENAI_API_KEY，将使用真实LLM生成")

    # 加载或生成数据
    his_file = os.path.join(input_dir, "his_settlements.csv")
    ins_file = os.path.join(input_dir, "insurance_returns.csv")

    if not os.path.exists(his_file) or not os.path.exists(ins_file):
        if generate_if_missing:
            print("[申诉草稿] 数据文件不存在，自动生成...")
            his_records, ins_records = generate_data(
                num_records=100,
                num_depts=5,
                months=3,
                output_dir=input_dir,
            )
        else:
            raise FileNotFoundError(f"数据文件不存在")
    else:
        his_records, ins_records = load_data(input_dir)

    # 执行差异检测
    diff_output = os.path.join(output_dir, "diff_records.csv")
    print("[申诉草稿] 执行差异检测...")
    diffs = run_matching(his_records, ins_records, output_file=diff_output)

    if not diffs:
        print("[申诉草稿] 未发现差异，无申诉材料生成")
        return []

    # 生成单项申诉材料
    single_appeals_dir = os.path.join(output_dir, "single_appeals")
    print("[申诉草稿] 生成单项申诉材料...")
    single_files = generate_appeals_for_diffs(diffs, output_dir=single_appeals_dir)

    # 生成科室汇总申诉材料
    dept_appeals_dir = os.path.join(output_dir, "dept_appeals")
    print("[申诉草稿] 生成科室申诉汇总...")
    dept_files = generate_dept_appeals(diffs, output_dir=dept_appeals_dir, use_mock=use_mock)

    all_files = single_files + dept_files

    print(f"\n[申诉草稿] 完成!")
    print(f"  差异记录: {len(diffs)} 条")
    print(f"  生成文件: {len(all_files)} 个")

    return all_files


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description="医保结算申诉材料生成器")
    parser.add_argument(
        "--input-dir", "-i",
        default="data",
        help="输入数据目录"
    )
    parser.add_argument(
        "--output-dir", "-o",
        default="data",
        help="输出目录"
    )
    parser.add_argument(
        "--no-generate",
        action="store_true",
        help="数据不存在时不自动生成"
    )

    args = parser.parse_args()

    try:
        files = generate_drafts(
            input_dir=args.input_dir,
            output_dir=args.output_dir,
            generate_if_missing=not args.no_generate,
        )
        print(f"\n生成了 {len(files)} 份申诉材料")

    except FileNotFoundError as e:
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()