# 把归约出来的图画成 png。

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import networkx as nx


_FONT_CANDIDATES = [
    "PingFang SC", "Heiti SC", "Heiti TC", "Songti SC", "STHeiti", "STSong",
    "Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Arial Unicode MS",
    "Hiragino Sans GB",
]
_available = {f.name for f in font_manager.fontManager.ttflist}
_chosen = [n for n in _FONT_CANDIDATES if n in _available]
if _chosen:
    plt.rcParams["font.sans-serif"] = _chosen + plt.rcParams["font.sans-serif"]
plt.rcParams["axes.unicode_minus"] = False


def layout(m):
    """m 个子句的三角形均匀放在大圆上，每个三角形顶点朝外。"""
    pos = {}
    if m == 1:
        R = 0.0
    elif m == 2:
        R = 2.4
    else:
        R = max(3.2, 1.05 * m)
    r = 0.85

    for ci in range(m):
        if m == 1:
            theta = math.pi / 2
            cx, cy = 0.0, 0.0
        else:
            theta = math.pi / 2 + 2 * math.pi * ci / m
            cx, cy = R * math.cos(theta), R * math.sin(theta)
        for li in range(3):
            a = theta + 2 * math.pi * li / 3
            pos[(ci, li)] = (cx + r * math.cos(a), cy + r * math.sin(a))
    return pos


def draw(G, labels, budget, kind, formula_text, save_path):
    """kind 为 'vc' 或 'is'。"""
    m = len({u[0] for u in G.nodes})
    pos = layout(m)

    w = max(10, 1.8 * m + 6.5)
    h = max(8, 1.4 * m + 4.5)
    fig, ax = plt.subplots(figsize=(w, h))

    if kind == "vc":
        ax.set_title("3SAT → 点覆盖（Node Cover）归约", fontsize=15, pad=14)
        question = f"点覆盖问题：在上图中是否存在大小不超过 k = {budget} 的点覆盖？"
    else:
        ax.set_title("3SAT → 独立集（Independent Set）归约", fontsize=15, pad=14)
        question = f"独立集问题：在上图中是否存在大小至少为 n = {budget} 的独立集？"

    clause_e = [(u, v) for u, v, d in G.edges(data=True) if d["kind"] == "clause"]
    comp_e   = [(u, v) for u, v, d in G.edges(data=True) if d["kind"] == "complement"]

    # 子句内边：黑实线；互补边：红虚线
    nx.draw_networkx_edges(G, pos, edgelist=clause_e, ax=ax,
                           width=1.6, edge_color="#1f2937", style="solid")
    nx.draw_networkx_edges(G, pos, edgelist=comp_e, ax=ax,
                           width=1.4, edge_color="#c0392b", style="dashed")
    nx.draw_networkx_nodes(G, pos, ax=ax, node_shape="o",
                           node_size=1500, node_color="#eef5ff",
                           edgecolors="#1f2937", linewidths=1.2)
    nx.draw_networkx_labels(G, pos, labels=labels, ax=ax, font_size=10)

    legend = [
        plt.Line2D([0], [0], color="#1f2937", lw=1.6, ls="solid", label="子句内部边"),
        plt.Line2D([0], [0], color="#c0392b", lw=1.4, ls="dashed", label="互补文字之间的边"),
    ]
    ax.legend(handles=legend, loc="upper left",
              bbox_to_anchor=(1.0, 1.0), frameon=False, fontsize=10)

    ax.axis("off")
    ax.margins(0.18)

    fig.text(0.5, 0.085, "输入 3SAT 公式：" + formula_text,
             ha="center", fontsize=11)
    fig.text(0.5, 0.025, question,
             ha="center", fontsize=12, color="#0b3d91")
    fig.subplots_adjust(left=0.04, right=0.82, top=0.92, bottom=0.20)

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    fig.savefig(save_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
