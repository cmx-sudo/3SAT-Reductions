# 3SAT-Reductions

计算复杂性第二次编程作业。

把 3SAT 公式分别归约到 **点覆盖 (Node Cover)** 和 **独立集 (Independent Set)**，
并把归约得到的图画成 png。

## 跑

```bash
pip install -r requirements.txt
python -m src.main
```

跑完会在 `output/` 下生成 4 张图：

```
vc_lecture.png   任务1 · 课件例子
vc_custom.png    任务1 · 自设计 (5 个子句)
is_lecture.png   任务2 · 课件例子
is_custom.png    任务2 · 自设计 (5 个子句)
```

单独跑某个用例：

```bash
python -m src.main --task vc --input test/vc_lecture.txt
python -m src.main --task is --input test/is_custom.txt --output output/foo.png
```

## 输入格式

每行 1 个子句，恰好 3 个文字，空格分开；负文字前面加 `-`：

```
x y z
-x -y -z
x -y z
-x y -z
```

允许空行；`#` 开头的行视作注释（程序会跳过）。

## 目录结构

```
3SAT-Reductions/
├── src/                    # 源代码
│   ├── __init__.py
│   ├── sat_parser.py       # 读 txt，解析成子句列表
│   ├── reduction.py        # 建图 + 设预算 (点覆盖 k=2m / 独立集 n=m)
│   ├── visualizer.py       # 用 networkx + matplotlib 画图存 png
│   └── main.py             # 入口（默认跑全部 4 个用例）
│
├── test/                   # 3SAT 输入文件 (txt)
│   ├── vc_lecture.txt      # 任务1 · 课件例子 (4 个子句)
│   ├── vc_custom.txt       # 任务1 · 自设计 (5 个子句, 4 个变量)
│   ├── is_lecture.txt      # 任务2 · 课件例子 (3 个子句)
│   └── is_custom.txt       # 任务2 · 自设计 (5 个子句, 4 个变量)
│
├── output/                 # 程序跑出来的图片
│   ├── vc_lecture.png
│   ├── vc_custom.png
│   ├── is_lecture.png
│   └── is_custom.png
│
├── docs/
│   └── report.md           # 实验报告
│
├── requirements.txt        
├── .gitignore
└── README.md
