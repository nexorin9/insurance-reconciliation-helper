"""
规则引擎主入口
加载规则配置，对接数据模拟层的CSV输出，输出差异检测结果
"""

import os
import sys
from typing import List, Dict, Tuple

# 确保src模块在路径中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.data_simulator import load_data, generate_data
from src.rule_engine import run_matching


def load_rules_config(config_dir: str = "config") -> Dict:
    """加载规则配置"""
    import json

    config_file = os.path.join(config_dir, "rules_default.json")

    if os.path.exists(config_file):
        with open(config_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    # 返回默认配置
    return {
        "mapping_diff_threshold": 0.0,
        "cycle_diff_threshold_days": 3,
        "precision_diff_threshold": 0.001,
        "amount_diff_threshold_pct": 0.01,
    }


def reconcile(
    input_dir: str = "data",
    output_dir: str = "data",
    generate_if_missing: bool = True,
) -> Tuple[List[Dict], List[Dict]]:
    """
    执行对账流程

    Args:
        input_dir: 输入数据目录（含HIS和医保CSV）
        output_dir: 输出差异记录目录
        generate_if_missing: 当输入数据不存在时，是否自动生成

    Returns:
        (his_records, ins_records)
    """
    his_file = os.path.join(input_dir, "his_settlements.csv")
    ins_file = os.path.join(input_dir, "insurance_returns.csv")

    # 检查数据文件是否存在
    if not os.path.exists(his_file) or not os.path.exists(ins_file):
        if generate_if_missing:
            print("[对账] 数据文件不存在，自动生成...")
            his_records, ins_records = generate_data(
                num_records=100,
                num_depts=5,
                months=3,
                output_dir=input_dir,
            )
        else:
            raise FileNotFoundError(
                f"数据文件不存在: {his_file} 或 {ins_file}\n"
                "请先运行数据生成命令: python -m src.main --generate-data"
            )
    else:
        # 加载数据
        print(f"[对账] 加载HIS数据: {his_file}")
        print(f"[对账] 加载医保数据: {ins_file}")
        his_records, ins_records = load_data(input_dir)

    print(f"[对账] HIS记录: {len(his_records)} 条")
    print(f"[对账] 医保记录: {len(ins_records)} 条")

    # 执行差异检测
    diff_output = os.path.join(output_dir, "diff_records.csv")
    print(f"\n[对账] 执行差异检测...")

    diffs = run_matching(
        his_records=his_records,
        insurance_records=ins_records,
        output_file=diff_output,
    )

    print(f"\n[对账] 完成！")
    print(f"  总HIS记录: {len(his_records)}")
    print(f"  总医保记录: {len(ins_records)}")
    print(f"  差异记录: {len(diffs)}")
    print(f"  差异明细已保存到: {diff_output}")

    return his_records, ins_records


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description="医保结算差异检测引擎")
    parser.add_argument(
        "--input-dir", "-i",
        default="data",
        help="输入数据目录（包含HIS和医保CSV）"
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
    parser.add_argument(
        "--rules-config",
        default="config",
        help="规则配置目录"
    )

    args = parser.parse_args()

    # 加载规则配置
    config = load_rules_config(args.rules_config)
    print(f"[规则引擎] 已加载规则配置")

    # 执行对账
    try:
        his_records, ins_records = reconcile(
            input_dir=args.input_dir,
            output_dir=args.output_dir,
            generate_if_missing=not args.no_generate,
        )
        print("\n对账完成！")
    except FileNotFoundError as e:
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()