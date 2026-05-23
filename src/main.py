"""
Insurance Reconciliation Helper - Python CLI入口
整合所有模块，支持 --generate-data、--reconcile、--draft、--all 参数
"""

import argparse
import sys
import os

# 确保src模块在路径中
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.data_simulator import generate_data, load_data
from src.rule_engine import run_matching
from src.reconciliation import generate_reconciliation_summary, generate_dept_reports
from src.llm_assistant import generate_appeals_for_diffs, generate_dept_appeals


def cmd_generate_data(args):
    """生成模拟数据"""
    print("=" * 50)
    print("医保结算差异台账 - 数据生成")
    print("=" * 50)

    his_records, ins_records = generate_data(
        num_records=args.records,
        num_depts=args.depts,
        months=args.months,
        output_dir=args.input_dir,
    )

    print(f"\n生成完成!")
    print(f"  HIS结算记录: {len(his_records)} 条")
    print(f"  医保回传记录: {len(ins_records)} 条")
    print(f"  输出目录: {args.input_dir}/")


def cmd_reconcile(args):
    """执行对账"""
    print("=" * 50)
    print("医保结算差异台账 - 对账执行")
    print("=" * 50)

    # 加载或生成数据
    his_file = os.path.join(args.input_dir, "his_settlements.csv")
    ins_file = os.path.join(args.input_dir, "insurance_returns.csv")

    if not os.path.exists(his_file) or not os.path.exists(ins_file):
        print("[对账] 数据文件不存在，自动生成...")
        his_records, ins_records = generate_data(
            num_records=100,
            num_depts=5,
            months=3,
            output_dir=args.input_dir,
        )
    else:
        his_records, ins_records = load_data(args.input_dir)

    print(f"[对账] HIS记录: {len(his_records)} 条")
    print(f"[对账] 医保记录: {len(ins_records)} 条")

    # 执行差异检测
    diff_output = os.path.join(args.output_dir, "diff_records.csv")
    print("\n[对账] 执行差异检测...")
    diffs = run_matching(his_records, ins_records, output_file=diff_output)

    if diffs:
        # 生成分层汇总表
        summary_output = os.path.join(args.output_dir, "reconciliation_summary.csv")
        generate_reconciliation_summary(diffs, output_file=summary_output)

        # 生成科室报告
        dept_reports_dir = os.path.join(args.output_dir, "dept_reports")
        generate_dept_reports(diffs, output_dir=dept_reports_dir)

    print(f"\n[对账] 完成!")
    print(f"  差异记录: {len(diffs)} 条")
    print(f"  输出目录: {args.output_dir}/")


def cmd_draft(args):
    """生成申诉草稿"""
    print("=" * 50)
    print("医保结算差异台账 - 申诉材料生成")
    print("=" * 50)

    # 检查API Key
    has_api_key = bool(os.environ.get("OPENAI_API_KEY"))
    use_mock = not has_api_key

    if use_mock:
        print("[申诉草稿] 未检测到OPENAI_API_KEY，使用Mock模式")
    else:
        print("[申诉草稿] 检测到OPENAI_API_KEY")

    # 加载或生成数据
    his_file = os.path.join(args.input_dir, "his_settlements.csv")
    ins_file = os.path.join(args.input_dir, "insurance_returns.csv")

    if not os.path.exists(his_file) or not os.path.exists(ins_file):
        print("[申诉草稿] 数据文件不存在，自动生成...")
        his_records, ins_records = generate_data(
            num_records=100,
            num_depts=5,
            months=3,
            output_dir=args.input_dir,
        )
    else:
        his_records, ins_records = load_data(args.input_dir)

    # 执行差异检测
    diff_output = os.path.join(args.output_dir, "diff_records.csv")
    print("[申诉草稿] 执行差异检测...")
    diffs = run_matching(his_records, ins_records, output_file=diff_output)

    if not diffs:
        print("[申诉草稿] 未发现差异，无申诉材料生成")
        return

    # 生成申诉材料
    single_appeals_dir = os.path.join(args.output_dir, "single_appeals")
    generate_appeals_for_diffs(diffs, output_dir=single_appeals_dir)

    dept_appeals_dir = os.path.join(args.output_dir, "dept_appeals")
    generate_dept_appeals(diffs, output_dir=dept_appeals_dir, use_mock=use_mock)

    print(f"\n[申诉草稿] 完成!")
    print(f"  差异记录: {len(diffs)} 条")
    print(f"  输出目录: {args.output_dir}/")


def cmd_all(args):
    """执行全流程"""
    print("=" * 50)
    print("医保结算差异台账 - 全流程执行")
    print("=" * 50)

    # Step 1: 生成数据
    print("\n[Step 1/4] 生成模拟数据...")
    his_records, ins_records = generate_data(
        num_records=args.records,
        num_depts=args.depts,
        months=args.months,
        output_dir=args.input_dir,
    )
    print(f"  HIS记录: {len(his_records)} 条")
    print(f"  医保记录: {len(ins_records)} 条")

    # Step 2: 执行对账
    print("\n[Step 2/4] 执行差异检测...")
    diff_output = os.path.join(args.output_dir, "diff_records.csv")
    diffs = run_matching(his_records, ins_records, output_file=diff_output)
    print(f"  差异记录: {len(diffs)} 条")

    if diffs:
        # Step 3: 生成台账
        print("\n[Step 3/4] 生成差异台账...")
        summary_output = os.path.join(args.output_dir, "reconciliation_summary.csv")
        generate_reconciliation_summary(diffs, output_file=summary_output)

        dept_reports_dir = os.path.join(args.output_dir, "dept_reports")
        generate_dept_reports(diffs, output_dir=dept_reports_dir)
        print(f"  台账生成完成")

        # Step 4: 生成申诉材料
        print("\n[Step 4/4] 生成申诉材料...")
        has_api_key = bool(os.environ.get("OPENAI_API_KEY"))
        use_mock = not has_api_key

        single_appeals_dir = os.path.join(args.output_dir, "single_appeals")
        generate_appeals_for_diffs(diffs, output_dir=single_appeals_dir)

        dept_appeals_dir = os.path.join(args.output_dir, "dept_appeals")
        generate_dept_appeals(diffs, output_dir=dept_appeals_dir, use_mock=use_mock)
        print(f"  申诉材料生成完成")

    print("\n" + "=" * 50)
    print("全流程执行完成!")
    print(f"  输出目录: {args.output_dir}/")
    print("=" * 50)


def main():
    """主入口"""
    parser = argparse.ArgumentParser(
        description="医保结算差异台账生成器 - 自动对比HIS结算数据与医保平台回传数据，生成差异台账对照表",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python -m src.main --generate-data                    # 生成模拟数据
  python -m src.main --reconcile                        # 执行对账
  python -m src.main --draft                            # 生成申诉材料
  python -m src.main --all                              # 执行全流程
  python -m src.main --all --records 200 --depts 8      # 自定义参数执行全流程
        """
    )

    parser.add_argument(
        "--input-dir", "-i",
        default="data",
        help="输入数据目录（包含HIS结算CSV和医保回传CSV）"
    )
    parser.add_argument(
        "--output-dir", "-o",
        default="data",
        help="输出目录（生成差异记录和台账）"
    )
    parser.add_argument(
        "--records", "-r",
        type=int,
        default=100,
        help="生成的HIS结算记录数（默认100）"
    )
    parser.add_argument(
        "--depts", "-d",
        type=int,
        default=5,
        help="涉及的科室数量（默认5）"
    )
    parser.add_argument(
        "--months", "-m",
        type=int,
        default=3,
        help="时间跨度月数（默认3）"
    )

    # 互斥命令组
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--generate-data",
        action="store_true",
        help="仅生成模拟数据"
    )
    group.add_argument(
        "--reconcile",
        action="store_true",
        help="仅执行对账（需要已有数据或自动生成）"
    )
    group.add_argument(
        "--draft",
        action="store_true",
        help="仅生成申诉材料（需要已有数据或自动生成）"
    )
    group.add_argument(
        "--all",
        action="store_true",
        help="执行全流程（生成数据→对账→台账→申诉材料）"
    )

    args = parser.parse_args()

    if args.generate_data:
        cmd_generate_data(args)
    elif args.reconcile:
        cmd_reconcile(args)
    elif args.draft:
        cmd_draft(args)
    elif args.all:
        cmd_all(args)


if __name__ == "__main__":
    main()