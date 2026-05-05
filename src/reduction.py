# 3SAT 到点覆盖 / 独立集的归约。
# 两种归约用同一张图，区别只是预算：
#   点覆盖   k = 2m
#   独立集   n = m

import networkx as nx

from src.sat_parser import is_complement, lit_str


def build_graph(clauses):
    """按课件构造：每个子句 3 个点 + 子句内三角形 + 互补文字之间加边。"""
    G = nx.Graph()
    labels = {}
    lit_of = {}

    # 1. 节点
    for ci, clause in enumerate(clauses):
        for li, lit in enumerate(clause):
            v = (ci, li)
            G.add_node(v)
            labels[v] = f"C{ci+1}:{lit_str(lit)}"
            lit_of[v] = lit

    # 2. 同一子句内三个点两两相连
    for ci in range(len(clauses)):
        G.add_edge((ci, 0), (ci, 1), kind="clause")
        G.add_edge((ci, 0), (ci, 2), kind="clause")
        G.add_edge((ci, 1), (ci, 2), kind="clause")

    # 3. 互补文字之间加边（不同子句）
    nodes = list(lit_of.keys())
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            u, v = nodes[i], nodes[j]
            if u[0] == v[0]:
                continue
            if is_complement(lit_of[u], lit_of[v]):
                G.add_edge(u, v, kind="complement")

    return G, labels


def reduce_vc(clauses):
    G, labels = build_graph(clauses)
    return G, labels, 2 * len(clauses)   # k = 2m


def reduce_is(clauses):
    G, labels = build_graph(clauses)
    return G, labels, len(clauses)       # n = m
