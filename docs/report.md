<style>  
/* 注入 CSS 覆盖 Markdown PDF 插件的默认样式以美化排版 */  
body {  
    font-family: "Helvetica Neue", "PingFang SC", "Microsoft YaHei", sans-serif;  
    font-size: 15px;      /* 增大正文字体 */  
    line-height: 1.7;     /* 拉大行距以便于阅读 */  
    color: #333;  
}
h1, h2, h3, h4 {  
    color: #2c3e50;  
    margin-top: 1.5em;    /* 标题上方留白 */  
    margin-bottom: 0.8em; /* 标题下方留白 */  
    border-bottom: none;  
}
h1 { font-size: 2em; border-bottom: 2px solid #eaecef; padding-bottom: 10px; }  
h2 { font-size: 1.5em; border-bottom: 1px solid #eaecef; padding-bottom: 8px; }  
h3 { font-size: 1.25em; }  
p, ul, ol {  
    margin-bottom: 1.2em; /* 段落和列表组底部留白 */  
}
li {  
    margin-bottom: 0.4em; /* 列表项内部留白 */  
}
pre, code {  
    font-family: Consolas, "Courier New", monospace;  
    font-size: 14px;  
}
</style>

# 计算复杂性实验报告：3SAT 归约

**小组成员**：陈茗萱、田正颢、詹伟翔<br>  
**日期**：2026年5月11日

---

## 项目环境配置与运行指南 (Project Setup)

### 环境依赖

本项目使用 Python 编写，主要的第三方依赖为 `networkx` 和 `matplotlib`。

1. 请确保已安装 Python 3.7 或更高版本。  
2. 建议使用 `pip` 安装依赖：  
   ```bash  
   pip install -r requirements.txt  
   ```

### 运行方式

项目入口是 `src/main.py`。默认执行以下命令即可全自动通过测试案例并渲染对应图片，图片会生成在 `output/` 文件夹下。

```bash  
python -m src.main  
```

如果需要测试单个由用户提供的 `.txt` 文件：

```bash  
python -m src.main --task vc --input test/your_file.txt --output output/res.png  
```

---

## 1. 任务 1：3SAT 归约到点覆盖 (Vertex Cover, VC)

### 1.1 归约思路

为了将 3SAT 问题归约到点覆盖问题（Vertex Cover），我们给定了包含 $m$ 个子句的 3CNF 公式，构造一个无向图 $G=(V, E)$ 和一个整数 $k$，使得原始公式可满足当且仅当图 $G$ 中存在大小不超过 $k$ 的点覆盖。

1. **构造三角形（子句小组件）**：对于原公式中的 $m$ 个子句，每个子句包含 3 个文字。对于每个子句，我们在图中创建 3 个顶点代表这 3 个文字，并将它们两两相连形成一个三角形（即 $K_3$ 子图）。  
2. **连接互补文字（冲突边）**：遍历图中所有的顶点，如果在不同子句中的两个顶点所代表的文字是逻辑互补的（例如 $x$ 和 $\neg x$），则在它们之间添加一条无向边，防止它们同时不被覆盖。  
3. **设置预算 $k$**：由于每个子句构成的三角形至少需要 2 个顶点才能覆盖该三角形内部的 3 条边，对于 $m$ 个子句，点覆盖的大小最小为 $2m$。因此我们设定点覆盖的阈值 $k = 2m$。若存在满足该大小的点覆盖，则剩下的未被选入点覆盖的 $m$ 个顶点刚好可以使原公式满足（每个子句至少挑出一个真文字）。

### 1.2 关键代码展示及说明

归约的核心逻辑在 `src/reduction.py` 文件中，通过 `build_graph` 及其被调用的组装函数实现：

```python  
def build_graph(clauses):  
    G = nx.Graph()  
    labels, lit_of = {}, {}  
    # 1. 为每个子句的3个文字创建图节点  
    for ci, clause in enumerate(clauses):  
        for li, lit in enumerate(clause):  
            v = (ci, li)  
            G.add_node(v)  
            lit_of[v] = lit  
            labels[v] = f"C{ci+1}:{lit_str(lit)}"

    # 2. 同一子句内三个点两两相连 (形成三角形)  
    for ci in range(len(clauses)):  
        G.add_edge((ci, 0), (ci, 1), kind="clause")  
        G.add_edge((ci, 0), (ci, 2), kind="clause")  
        G.add_edge((ci, 1), (ci, 2), kind="clause")

    # 3. 跨子句的互补文字之间加边  
    nodes = list(lit_of.keys())  
    for i in range(len(nodes)):  
        for j in range(i + 1, len(nodes)):  
            u, v = nodes[i], nodes[j]  
            if u[0] == v[0]: continue  # 跳过同子句内的节点  
            if is_complement(lit_of[u], lit_of[v]):  
                G.add_edge(u, v, kind="complement")  
    return G, labels

def reduce_vc(clauses):  
    G, labels = build_graph(clauses)  
    return G, labels, 2 * len(clauses)   # 预算 k = 2m  
```

### 1.3 课件测试用例运行结果

**输入公式**：`(x ∨ y ∨ z) ∧ (¬x ∨ ¬y ∨ ¬z) ∧ (x ∨ ¬y ∨ z) ∧ (¬x ∨ y ∨ ¬z)`  
包含 4 个子句，因此节点数为 12，目标预算 $k = 2 \times 4 = 8$。生成的节点数为 12，边数为 24。

**可视化结果**：  
![课件例子VC](../output/vc_lecture.png)

### 1.4 自设计测试用例运行结果与可满足性简评

**输入公式**（自定义了5个子句和4个变量）：`(x ∨ y ∨ z) ∧ (¬x ∨ y ∨ w) ∧ (x ∨ ¬y ∨ ¬z) ∧ (¬w ∨ y ∨ z) ∧ (¬x ∨ ¬y ∨ ¬w)`  
包含 5 个子句，因此节点数为 15，目标预算 $k = 2 \times 5 = 10$。生成的节点数为 15，边数为 29。

**可满足性简评 (Case Insight)**：  
该输入公式是可以满足的。例如取赋值 $x=True, y=True, z=False, w=False$，可以验证原公式中每个子句都能被满足。在点覆盖视角中，这对应于在构造的 15 个节点中确实能够挑选出一个大小不超过 10 的集合，使得所有的相连边都被覆盖。未进入此集合的 5 个点恰好代表了一种使原公式为真的赋值情形。

**可视化结果**：  
![自设计例子VC](../output/vc_custom.png)

---

## 2. 任务 2：3SAT 归约到独立集 (Independent Set, IS)

### 2.1 归约思路

3SAT 到独立集的归约构造过程，其底层的图结构与点覆盖（VC）的归约**完全同构**。区别仅仅在于对于问题的求解定义及预算 $n$ 的设置：

1. **图构造**：图的构造依然是将每一个子句转为一个三角形，每个三角形内部两两相连。横跨子句且互补的文字之间也添加冲突边连线。  
2. **独立集映射逻辑**：独立集要求所选的顶点集合中，任意两个顶点之间**不能有连边**。这意味着：  
   - 每个子句（三角形）内部最多只能选出 1 个顶点，因为三角内部任何两点都有边。  
   - 互补的文字不能同时被选中，因为互补点之间也有冲突连边。  
   - 如果我们能在这样的图中找到一个大小为 $m$ 的独立集（必须在 $m$ 个孤立三角形中各挑选出 1 个节点），就意味着我们为每个子句挑出了 1 个“为真”的文字，并且绝对没有自相矛盾（互斥赋值被冲突边避免）。  
3. **设置预算 $n$**：目标预算设为 $n = m$（即找出大小等于子句数的独立集）。

### 2.2 关键代码展示及说明

同样调用了底层的图构造方法 `build_graph`，唯一的差别在导出返回时修改了设定的 Budget 预算阈值。

```python  
def reduce_is(clauses):  
    G, labels = build_graph(clauses)  
    return G, labels, len(clauses)       # 预算 n = m  
```

我们在结构上保持了底层的耦合统一。绘图和计算模块在获取 `n = m` 后会在图下方标示“在此图寻找大小为 $n$ 的独立集？”的问题。

### 2.3 课件测试用例运行结果

**输入公式**：`(x ∨ y ∨ ¬z) ∧ (¬x ∨ ¬y ∨ z) ∧ (¬x ∨ y ∨ ¬z)`  
包含 3 个子句，节点数为 9，目标预算 $n = m = 3$。生成的边数为 15。

**可视化结果**：  
![课件例子IS](../output/is_lecture.png)

### 2.4 自设计测试用例运行结果与可满足性简评

**输入公式**（自定义了5个子句包含4变量）：`(x ∨ y ∨ ¬z) ∧ (¬x ∨ y ∨ w) ∧ (x ∨ ¬y ∨ z) ∧ (¬w ∨ ¬y ∨ ¬z) ∧ (x ∨ w ∨ ¬y)`  
包含 5 个子句，节点数为 15，目标预算 $n = m = 5$。生成的边数为 28。

**可满足性简评 (Case Insight)**：  
该输入公式是可满足的。例如当给定赋值 $x=True, y=True, z=True, w=False$，可以使得所有子句中都至少包含一个 T 的文字。此时对应于我们在构造图中，确实能够在 5 个三角形小组件中分别挑出 1 个互不相连的节点（总计 5 个节点），它们之间不存在连边冲突，完美满足大小至少为 $n=5$ 的独立集条件。

**可视化结果**：  
![自设计例子IS](../output/is_custom.png)

---

## 3. 设计亮点与理论扩展分析

### 3.1 模块高鲁棒性与输入处理 (Data Handling)

本项目在代码结构中特别增强了对于读入输入的兼容和鲁棒性。

- 在 `src/sat_parser.py` 代码中，使用列表生成和判断自动跳过空行和以 `#` 开头的注释行，这意味着测试样例能够携带可读的备注。  
- 解析时对于错误的情况（不足三个文字、空输入等情况）利用异常捕捉抛出了清晰的 `ValueError` 提示，而非让程序崩溃引发难懂的底层调用栈异常。  
- 通过引入 `namedtuple` 数据结构和正负标记 `neg=True` 完美解耦了带有负号的字符串输入。

### 3.2 可视化策略与极坐标布局 (Visualization & Layout)

有别于通常依赖默认无序自动生成的网络渲染布局，本实验运用了精密的几何数学算法重构了视图呈现：

- 我们使用极坐标计算出环形的坐标布局，将所有的子句变成“顶点朝外、均匀分布的等边三角形”。大圆环作为布局主脊，令所有小组件围绕原点整齐且无重叠。  
- 图中的黑实线用以显现“子句内部结构约束”，红虚线突显了“互斥变量冲突约束”。并对图表的字体做了专门的中文字体加载回退。  
- 该布局法让图同构具有了直观的对称性并能应对可缩放的公式大小（自适应 $m$ 的变化），极大提升了图论可视化的直观感受与排版体验。

### 3.3 VC 与 IS 的对偶性分析 (Duality Analysis)

通过本次实验的编程和绘图，能更深刻地从图的对称和选取直观上理解到：“点覆盖”与“独立集”在判定本质上其实是同一个图论问题的**双面对偶**。  
由于我们在两项任务中使用了完全相同的一张归约建边图，我们可以发现：

- **独立集寻找的顶点**本质上就是在为给定的 3SAT 公式挑选不互相冲突且为 `True` 的那些文字表达。  
- 而**点覆盖要求包含至少一条边的端点**这就意味着，如果一个图中存在大小为 $n=m$ 的独立集 $I$，那么其余顶点构成的集合 $V \setminus I$ 必然是一个大小为 $V - m = 3m - m = 2m$ 的点覆盖（即达到了 $k=2m$ 约束要求）。因为独立集里没有相连边，该图所有的边都必然有一端落在 $V \setminus I$ 中。从代数上的补集关系解释了为何这两种图模型能在复杂性归约视角进行完全同构证明映射。
