# 读 3SAT 输入文件，解析成子句列表。
# 一个 literal 用 (var, neg) 表示，neg=True 表示负文字。

from collections import namedtuple

Literal = namedtuple("Literal", ["var", "neg"])


def parse_literal(tok):
    if tok.startswith("-"):
        return Literal(tok[1:], True)
    return Literal(tok, False)


def parse_file(path):
    clauses = []
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            s = line.strip()
            # 跳过空行和 # 开头的注释行
            if not s or s.startswith("#"):
                continue
            toks = s.split()
            if len(toks) != 3:
                raise ValueError(f"第 {i} 行不是 3 个文字: {s!r}")
            clauses.append([parse_literal(t) for t in toks])
    if not clauses:
        raise ValueError("公式为空")
    return clauses


def lit_str(lit):
    return ("¬" if lit.neg else "") + lit.var


def formula_str(clauses):
    return " ∧ ".join("(" + " ∨ ".join(lit_str(l) for l in c) + ")" for c in clauses)


def is_complement(a, b):
    return a.var == b.var and a.neg != b.neg
