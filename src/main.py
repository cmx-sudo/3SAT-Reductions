import argparse
import os
import sys


if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.sat_parser import parse_file, formula_str
from src.reduction import reduce_vc, reduce_is
from src.visualizer import draw


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST_DIR = os.path.join(ROOT, "test")
OUT_DIR = os.path.join(ROOT, "output")

# 默认要跑的 4 个用例：(task, 输入文件, 输出文件, 描述)
CASES = [
    ("vc", "vc_lecture.txt", "vc_lecture.png", "任务1 课件例子 (pnp3)"),
    ("vc", "vc_custom.txt",  "vc_custom.png",  "任务1 自设计 (5 个子句)"),
    ("is", "is_lecture.txt", "is_lecture.png", "任务2 课件例子"),
    ("is", "is_custom.txt",  "is_custom.png",  "任务2 自设计 (5 个子句)"),
]


def run_one(task, in_path, out_path):
    clauses = parse_file(in_path)
    text = formula_str(clauses)

    if task == "vc":
        G, labels, budget = reduce_vc(clauses)
        budget_name = "k"
    else:
        G, labels, budget = reduce_is(clauses)
        budget_name = "n"

    print("  公式:", text)
    print(f"  节点 {G.number_of_nodes()}，边 {G.number_of_edges()}，"
          f"{budget_name} = {budget}")

    draw(G, labels, budget, task, text, out_path)
    print("  保存:", out_path)


def main():
    p = argparse.ArgumentParser(description="3SAT 归约：点覆盖 / 独立集")
    p.add_argument("--task", choices=["vc", "is", "all"], default="all",
                   help="vc=点覆盖, is=独立集, all=跑全部用例")
    p.add_argument("--input")
    p.add_argument("--output")
    args = p.parse_args()

    if args.task == "all":
        print("=" * 60)
        print(" 3SAT 归约 - 跑全部测试用例")
        print("=" * 60)
        for task, fn_in, fn_out, desc in CASES:
            in_path = os.path.join(TEST_DIR, fn_in)
            out_path = os.path.join(OUT_DIR, fn_out)
            print(f"\n[{desc}]")
            print("  输入:", in_path)
            if not os.path.exists(in_path):
                print("  ! 找不到输入文件，跳过")
                continue
            run_one(task, in_path, out_path)
        print("\n完成。")
        return

    if not args.input:
        p.error("--task vc/is 时必须指定 --input")

    in_path = args.input
    out_path = args.output
    if not out_path:
        base = os.path.splitext(os.path.basename(in_path))[0]
        suffix = "_vc.png" if args.task == "vc" else "_is.png"
        out_path = os.path.join(OUT_DIR, base + suffix)

    print("任务:", "点覆盖" if args.task == "vc" else "独立集")
    print("输入:", in_path)
    run_one(args.task, in_path, out_path)


if __name__ == "__main__":
    main()
