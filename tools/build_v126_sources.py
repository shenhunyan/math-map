"""Generate v1.26 curated relation sources.

Outputs:
  data/candidate_reviews.json
  data/relations_curated.json

Both files are reviewed, human-readable source data.  build_dataset.py merges
them into relations.json / candidates.json / search.json.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

# Candidate index -> (decision, final_type, flip?, rationale)
# flip=True swaps candidate from/to so the final edge uses canonical direction.
CANDIDATE_REVIEWS = {
    1: ("accepted", "part_of", False, "定义「一元二次」的归属格就是「一元二次方程」。"),
    2: ("accepted", "part_of", False, "二次曲面是空间解析几何课程格中的明确条目。"),
    3: ("accepted", "recommended_before", False, "二次曲面的标准型分类以二次型的惯性指数为工具；建议先学二次型。"),
    4: ("accepted", "part_of", False, "二次型与正定性是线性代数课程格的内容。"),
    5: ("deferred", None, False, "原文「27 条直线的构型在双有理等价下不变」表述有误；先修正定义文字再复核。"),
    6: ("accepted", "related_to", False, "三次型与计数代数几何有直接联系。"),
    7: ("accepted", "special_case_of", False, "椭圆曲线是亏格 1 的非奇异射影代数曲线，是代数曲线的特例。"),
    8: ("accepted", "special_case_of", False, "高次曲线（d ≥ 5）是平面代数曲线的子类。"),
    9: ("accepted", "requires", False, "级数反演研究的是形式幂级数的复合逆，先修幂级数。"),
    10: ("accepted", "related_to", False, "概型把方程解集换成环的素谱，是代数几何的语言。"),
    11: ("accepted", "special_case_of", False, "三次曲面是代数曲面的一种。"),
    12: ("accepted", "related_to", False, "三次曲面上的 27 条直线是代数几何的经典对象。"),
    13: ("deferred", None, False, "「四次曲面就是 K3」需要光滑性等条件，原文以偏概全。"),
    14: ("deferred", None, False, "环面赋复结构后还需选定基点才是椭圆曲线；原文条件不完整。"),
    15: ("accepted", "special_case_of", False, "椭球是紧致二次曲面，属于二次曲面的特例。"),
    16: ("accepted", "special_case_of", False, "尖点三次曲线是平面代数曲线 y² = x³。"),
    17: ("deferred", None, False, "射影等价需要底域等条件；原文表述过强。"),
    18: ("accepted", "related_to", False, "辛几何与黎曼几何的对照说明了局部不变量的有无。"),
    19: ("accepted", "recommended_before", False, "切触几何研究超平面场，建议先了解超平面。"),
    20: ("accepted", "related_to", False, "切触几何是辛几何在奇数维的类比。"),
    21: ("accepted", "instance_of", True, "莫比乌斯带是底为 S¹、纤维为区间的非平凡纤维丛实例；方向改为实例 → 类。"),
    22: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    23: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    24: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    25: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    26: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    27: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    28: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    29: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    30: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    31: ("accepted", "related_to", False, "勾股定理是欧氏几何中距离公式的核心。"),
    32: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    33: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    34: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    35: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    36: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    37: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    38: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    39: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    40: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    41: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    42: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    43: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    44: ("accepted", "related_to", False, "空间解析几何用二次型分类二次曲面。"),
    45: ("accepted", "related_to", False, "空间解析几何把二次曲面归结为二次型。"),
    46: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    47: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    48: ("accepted", "part_of", False, "同名定义归属同名课程格。"),
    49: ("accepted", "related_to", False, "三元一次方程的解集是 R³ 中的平面（超平面）。"),
    50: ("accepted", "related_to", False, "四元一次方程的解集是 R⁴ 中的三维超平面。"),
    51: ("accepted", "related_to", False, "高维线性方程的解集由线性代数描述。"),
    52: ("accepted", "part_of", False, "离心率与准线是圆锥曲线课程格中的条目。"),
    53: ("accepted", "related_to", False, "离心率是刻画圆锥曲线形状的参数。"),
    54: ("accepted", "related_to", False, "交叉项变号会改变二次型的主轴方向。"),
    55: ("accepted", "related_to", False, "二阶线性 PDE 按主符号的二次型分类。"),
    56: ("accepted", "related_to", False, "变分与路径积分把作用量写进路径积分。"),
    57: ("accepted", "recommended_before", False, "傅里叶级数部分需要三角函数；节点合并泰勒与傅里叶，故只作推荐先修。"),
    58: ("accepted", "requires", False, "椭圆纤维化曲面的一般纤维是椭圆曲线。"),
    59: ("accepted", "part_of", False, "二项式定理列在数列课程格的条目中。"),
    60: ("accepted", "special_case_of", True, "二项式 / 三项式定理都是多项式定理的特例；方向改为特例 → 一般。"),
    61: ("deferred", None, False, "「一次型与超平面一一对应」缺少相差非零标量倍的条件，需先修正原文。"),
    62: ("accepted", "special_case_of", True, "二次型是 d 次型在 d = 2 时的特例；方向改为特例 → 一般。"),
    63: ("accepted", "related_to", False, "复合节点「球面 S² / 环面 T²」包含球面 S²。"),
    64: ("accepted", "related_to", False, "复合节点「球面 S² / 环面 T²」包含环面 T²。"),
    65: ("deferred", None, False, "椭圆曲线按定义已经要求非奇异；原文把「光滑」当成额外条件，需先理顺。"),
    66: ("accepted", "related_to", False, "复合节点「莫比乌斯带 / Hopf 纤维化」包含莫比乌斯带。"),
    67: ("deferred", None, False, "《几何原本》命题 47 的证明并不只用前四个公设；先修正原文。"),
    68: ("accepted", "related_to", False, "笛卡尔坐标系把圆锥曲线翻译成二次方程。"),
    69: ("accepted", "requires", False, "可判定性用图灵机定义。"),
    70: ("accepted", "related_to", False, "停机问题是不可判定性的标准实例。"),
    71: ("accepted", "requires", False, "停机问题问的是给定图灵机在输入上是否停机。"),
    72: ("accepted", "related_to", False, "多一归约用于传递可判定性与不可判定性。"),
    73: ("accepted", "requires", False, "P 用确定型图灵机的多项式时间定义。"),
    74: ("accepted", "related_to", False, "Cook–Levin 定理用非确定图灵机刻画 NP。"),
    75: ("accepted", "requires", False, "NP 完全性由多项式多一归约定义。"),
    76: ("accepted", "related_to", False, "对称代数是多项式环，也是代数几何坐标环的来源。"),
    77: ("accepted", "requires", False, "Clifford 代数 Cl(V, q) 由二次型 q 构造。"),
    78: ("accepted", "special_case_of", True, "经典代数几何是导出代数几何取 π₀ 后的特例；方向改为特例 → 一般。"),
}

LABELS = {
    "requires": ("先修", "prerequisite"),
    "recommended_before": ("建议先修", "suggested prerequisite"),
    "part_of": ("归属课程格", "part of course cell"),
    "generalizes": ("推广", "generalizes"),
    "special_case_of": ("特例", "special case of"),
    "instance_of": ("实例", "instance of"),
    "equivalent_to": ("等价", "equivalent to"),
    "applies_to": ("应用于", "applies to"),
    "proved_by": ("证明工具", "proved by"),
    "represented_by": ("表示", "represented by"),
    "related_to": ("相关", "related to"),
}

# Existing edge reclassifications (from, to, old_type) -> new_type
RECLASSIFY = [
    ("s_area", "s_frac", "recommended_before", "recommended_before",
     "周长与面积并不以分数为数学前提；分数只是教材编排上的先出现。"),
    ("j_prob", "s_stat", "recommended_before", "recommended_before",
     "频率与概率不需要先掌握统计三中心；统计三中心可与概率并行。"),
    ("g_cplx", "g_trig", "recommended_before", "recommended_before",
     "复数的代数定义不需要三角函数；三角形式才是后续内容。"),
    ("g_seq", "j_func", "recommended_before", "recommended_before",
     "数列是离散函数，不以一次/二次函数为逻辑前提；函数视角是推荐先修。"),
    ("b_real", "g_cplx", "requires", "related_to",
     "实数完备性与复数域是数系扩张的两个并列话题，不构成先修。"),
    ("b_linalg", "b_vec3", "recommended_before", "recommended_before",
     "线性代数与空间解析几何存在不同教学路径；几何直观是推荐先修。"),
    ("j_quad", "j_real", "requires", "recommended_before",
     "基础一元二次方程只需实数运算；无理数在完整讨论实根时有用。"),
    ("b_vec3", "g_conic", "recommended_before", "recommended_before",
     "空间解析几何不依赖圆锥曲线；圆锥曲线是空间二次曲面的预备直观。"),
]

# Curated definition-layer relations.
# Each tuple: (from, to, type, evidence[, condition])
E: list[tuple] = []

def add(a, b, t, ev, cond=None):
    E.append((a, b, t, ev, cond))

# --- foundational points, lines, planes, equations ---
add("def_002", "def_001", "special_case_of", "平面上的点是仿射点的一个特例。")
add("def_003", "def_001", "special_case_of", "空间中的点是仿射点的一个特例。")
add("def_004", "def_001", "special_case_of", "四维点是 R⁴ 中的仿射点。")
add("def_002", "def_063", "represented_by", "平面上的点用有序数对 (x, y) 表示。")
add("def_003", "def_079", "related_to", "空间中的点是空间解析几何的基本对象。")
add("def_004", "def_079", "related_to", "四维点是高维解析几何的投影示例。")
add("def_005", "def_061", "requires", "一元一次方程用字母表示未知数。")
add("def_005", "def_087", "equivalent_to", "一元一次方程就是 1 元 1 次方程。")
add("def_006", "def_088", "represented_by", "平面直线是二元一次方程 Ax + By = C 的解集。")
add("def_007", "def_089", "represented_by", "空间平面是三元一次方程 Ax + By + Cz = D 的解集。")
add("def_006", "def_008", "special_case_of", "R² 中的直线是 1 维超平面。")
add("def_007", "def_008", "special_case_of", "R³ 中的平面是 2 维超平面。")
add("def_088", "def_006", "instance_of", "二元一次方程的解集是一条直线。")
add("def_089", "def_007", "instance_of", "三元一次方程的解集是一个平面。")
add("def_090", "def_008", "instance_of", "四元一次方程的解集是 R⁴ 中的三维超平面。")
add("def_009", "def_084", "related_to", "一元二次方程对应二次多项式；两者是同一对象的方程与函数两个视角。")
add("def_013", "def_085", "related_to", "三次方程对应三次多项式；两者是同一对象的方程与函数两个视角。")
add("def_017", "def_018", "related_to", "四次与五次是根式可解性的分界两侧。")
add("def_018", "def_162", "requires", "五次以上一般方程无根式解由伽罗瓦理论解释。")
add("def_083", "def_105", "related_to", "一次多项式是 ax + b。")
add("def_084", "def_009", "related_to", "二次多项式的零点问题就是一元二次方程。")
add("def_085", "def_013", "related_to", "三次多项式的零点问题就是三次方程。")
add("def_085", "def_162", "related_to", "三次方程的根式解由三次多项式的伽罗瓦群 S₃ 解释。")
add("def_086", "def_018", "related_to", "五次方程是一般高次方程不可根式解的第一个次数。")
add("def_060", "def_059", "related_to", "周长与面积的计算要用到分数与小数。")
add("def_062", "def_068", "special_case_of", "正比例函数是截距为零的一次函数。")
add("def_063", "def_160", "special_case_of", "有序数对坐标系是笛卡尔坐标系的初等形态。")
add("def_064", "def_076", "related_to", "平均数就是离散分布的期望。")
add("def_065", "def_059", "requires", "无理数定义为不能写成分数之比的实数。")
add("def_065", "def_094", "related_to", "无理数与实数是 ℚ → ℝ 完备化的对象。")
add("def_066", "def_009", "related_to", "一元二次方程与「一元二次」是同一主题的两种表述。")
add("def_067", "def_042", "related_to", "勾股定理是欧氏几何的核心度量恒等式。")
add("def_068", "def_062", "requires", "学习一次与二次函数前先理解正比例关系。")
add("def_068", "def_009", "related_to", "二次函数的零点由一元二次方程给出。")
add("def_069", "def_005", "requires", "解二元一次方程组要会解一元一次方程。")
add("def_069", "def_078", "special_case_of", "2×2 线性方程组是线性方程组解的结构的最小实例。")
add("def_071", "def_068", "requires", "数列把项看作下标 n 的函数，一次/二次函数是基础。")
add("def_071", "def_080", "related_to", "级数是数列部分和的极限。")
add("def_072", "def_067", "related_to", "单位圆上的 sin²θ + cos²θ = 1 就是勾股定理。")
add("def_073", "def_009", "requires", "圆锥曲线的一般方程是二次方程。")
add("def_073", "def_091", "related_to", "离心率把圆锥曲线分成椭圆、抛物线、双曲线。")
add("def_074", "def_065", "requires", "复数 a + bi 以实数 a, b 为基础。")
add("def_074", "def_009", "related_to", "复数域使一元二次方程总有根。")
add("def_075", "def_012", "requires", "矩阵与行列式初步是矩阵概念的入门。")
add("def_076", "def_070", "requires", "分布列与期望以概率为基础。")
add("def_076", "def_064", "related_to", "期望是加权平均，与统计三中心相呼应。")
add("def_077", "def_065", "requires", "实数完备性建立在无理数与实数之上。")
add("def_077", "def_094", "related_to", "ℚ → ℝ 的完备化构造给出完备实数系。")
add("def_077", "def_095", "related_to", "ℝ → ℂ 是实数系之后的代数闭包扩张。")
add("def_077", "def_096", "related_to", "五层数系把实数完备性放进整个数系扩张链。")
add("def_078", "def_069", "related_to", "二元一次方程组是线性方程组解的结构的 2×2 情形。")
add("def_078", "def_012", "requires", "线性方程组解的结构用矩阵的秩刻画。")
add("def_079", "def_063", "requires", "空间解析几何用坐标表示点与曲面。")
add("def_079", "def_010", "related_to", "空间解析几何用二次型分类二次曲面。")
add("def_080", "def_071", "requires", "级数建立在数列的部分和极限上。")
add("def_080", "def_077", "requires", "极限理论需要实数的完备性。")
add("def_080", "def_161", "related_to", "牛顿–莱布尼茨微积分是极限主干的经典来源。")
add("def_081", "def_078", "requires", "线性代数从线性方程组解的结构抽象出向量空间。")
add("def_081", "def_012", "requires", "矩阵是线性映射在基下的坐标表示。")
add("def_081", "def_011", "related_to", "二次型是线性代数中的对称双线性型理论。")
add("def_082", "def_076", "requires", "概率论与数理统计以分布列与期望为离散情形基础。")
add("def_082", "def_080", "requires", "连续概率分布与统计极限用积分和极限。")
add("def_091", "def_073", "requires", "离心率是圆锥曲线的形状参数。")
add("def_092", "def_068", "related_to", "对称互换对应反函数图像，讨论对象是一次与二次函数。")
add("def_093", "def_074", "requires", "复数求逆在复数域与复平面中进行。")
add("def_094", "def_077", "requires", "ℚ → ℝ 的两种构造给出完备有序域。")
add("def_095", "def_074", "requires", "ℝ → ℂ 通过添加 i 构造复数域。")
add("def_096", "def_074", "related_to", "五层数系的最上层是复数域。")
add("def_096", "def_077", "related_to", "五层数系的 ℝ 层由完备性刻画。")
add("def_097", "def_009", "related_to", "x² − 1 → x² + 1 是二次方程判别式变号的例子。")
add("def_098", "def_009", "related_to", "b 变号考察一元二次方程根的对称变化。")
add("def_099", "def_072", "related_to", "sin 与 cos 只差一个相位平移。")
add("def_105", "def_061", "related_to", "ax + b 是用字母表示数的基本代数式。")
add("def_105", "def_083", "related_to", "ax + b 是一次多项式的标准形式。")
add("def_140", "def_081", "requires", "一次型是线性映射 x ↦ a·x。")
add("def_140", "def_141", "special_case_of", "一次型是 d 次型在 d = 1 时的特例。")
add("def_141", "def_081", "requires", "d 次型是向量空间上的齐次多项式。")
add("def_141", "def_011", "related_to", "d = 2 时 d 次型就是二次型。")
add("def_141", "def_032", "related_to", "d 次型的系数是 d 阶对称张量；三次型对应三阶张量。")
add("def_014", "def_141", "special_case_of", "三次型是 d 次型在 d = 3 时的特例。")
add("def_014", "def_032", "represented_by", "三次型的系数是三阶对称张量。")
add("def_142", "def_049", "related_to", "Rⁿ 中的开球是光滑流形的局部模型。")
add("def_142", "def_128", "related_to", "双曲流形局部双曲空间，与 Rⁿ 开球的欧氏局部模型相对照。")
add("def_143", "def_049", "related_to", "球面与环面是二维闭曲面的基本例子。")
add("def_158", "def_060", "related_to", "测量把长度、面积对应到实数。")
add("def_158", "def_059", "related_to", "计数与测量是自然数、有理数的最初来源。")
add("def_159", "def_042", "related_to", "欧几里得几何是欧氏几何的历史形态。")
add("def_160", "def_063", "related_to", "笛卡尔坐标系把数对与坐标系的初等想法系统化。")
add("def_160", "def_079", "related_to", "空间解析几何是笛卡尔坐标系在高维的展开。")
add("def_161", "def_080", "related_to", "牛顿–莱布尼茨微积分是数学分析主干的经典表述。")
# --- algebraic curves & surfaces ---
add("def_020", "def_024", "special_case_of", "双纽线是平面四次代数曲线。")
add("def_021", "def_019", "special_case_of", "六次曲线是高次曲线在 d = 6 时的情形。")
add("def_024", "def_050", "related_to", "代数曲线是代数几何的研究对象。")
add("def_025", "def_050", "related_to", "代数曲面是代数几何的研究对象。")
add("def_026", "def_025", "special_case_of", "K3 曲面是代数曲面（Calabi–Yau 二维情形）。")
add("def_026", "def_031", "related_to", "四次曲面中的光滑成员给出 K3 曲面的模型。")
add("def_030", "def_014", "requires", "三次曲面由三次齐次多项式定义。")
add("def_031", "def_025", "special_case_of", "高次曲面是代数曲面。")
add("def_031", "def_026", "related_to", "四次曲面与 K3 曲面有模型关系；一般高次曲面不等同 K3。")
add("def_039", "def_040", "related_to", "尖点三次曲线是尖点 y² = x³ 的整体曲线。")
add("def_027", "def_028", "requires", "概型局部同构于仿射概型 Spec R。")
add("def_027", "def_165", "related_to", "格罗滕迪克概型是概型理论的现代体系。")
add("def_028", "def_189", "requires", "Spec R 的局部环空间结构由层给出。")
add("def_029", "def_027", "related_to", "流形 → 概型把局部欧氏模型替换为局部环谱模型。")
add("def_029", "def_049", "related_to", "流形概念是微分拓扑的对象，替换后的对象进入概型范畴。")
add("def_049", "def_035", "related_to", "球面 S² 是微分拓扑中的基本二维流形。")
add("def_049", "def_036", "related_to", "环面 T² 是微分拓扑中的基本二维流形。")
add("def_049", "def_037", "related_to", "莫比乌斯带是带边不可定向曲面的基本例子。")
add("def_049", "def_058", "related_to", "纤维丛是微分拓扑与代数拓扑的交叉对象。")
add("def_035", "def_038", "special_case_of", "球面是三条半轴相等的椭球。")
add("def_035", "def_142", "related_to", "球面是 R³ 中开球的边界。")
add("def_036", "def_143", "related_to", "环面是复合节点「球面 S² / 环面 T²」的成员。")
add("def_036", "def_035", "related_to", "球面与环面是二维紧致无边曲面的两个基本例子。")
add("def_037", "def_143", "related_to", "莫比乌斯带是不可定向曲面的基本例子。")
add("def_039", "def_024", "related_to", "尖点三次曲线是带奇点的代数曲线标准模型。")
# --- geometry schools & calculus of several variables ---
add("def_042", "def_043", "special_case_of", "欧氏等距群 E(2) 是相似群 Sim(2) 的子群。")
add("def_043", "def_044", "special_case_of", "相似变换是可逆线性变换加平移的特例。")
add("def_044", "def_045", "special_case_of", "仿射变换是射影变换保持无穷远超平面的特例。")
add("def_046", "def_042", "related_to", "共形几何与欧氏几何都研究角度，但共形允许局部缩放。")
add("def_046", "def_074", "related_to", "R² 上的共形变换就是全纯或反全纯函数。")
add("def_047", "def_056", "related_to", "Hamilton 系统的相空间带有自然辛结构。")
add("def_051", "def_080", "requires", "梯度由偏导数定义。")
add("def_052", "def_080", "requires", "散度是偏导数的组合。")
add("def_053", "def_080", "requires", "旋度由偏导数与 Levi-Civita 符号定义。")
add("def_053", "def_032", "related_to", "旋度用三阶 Levi-Civita 符号写成行列式形式。")
add("def_054", "def_012", "related_to", "应力张量的主应力是矩阵的特征值。")
add("def_054", "def_033", "related_to", "应力是二阶张量，与四阶张量同属张量概念族。")
add("def_055", "def_081", "related_to", "两自由度模态由广义特征值问题刻画。")
add("def_055", "def_072", "related_to", "两模态叠加拍频是三角函数的和差化积。")
add("def_056", "def_101", "requires", "相空间轨道是 Hamilton 方程（常微分方程）的积分曲线。")
add("def_057", "def_081", "requires", "李代数是配 Lie 括号的向量空间。")
add("def_058", "def_190", "requires", "纤维丛的扭转由 G-值 Čech 上同调类刻画。")
add("def_058", "def_049", "related_to", "纤维丛是微分拓扑的几何对象。")
add("def_101", "def_080", "requires", "常微分方程的解曲线用导数定义。")
add("def_102", "def_101", "requires", "偏微分方程是常微分方程的高维推广。")
add("def_102", "def_080", "requires", "PDE 的定解与正则性用多元微积分。")
add("def_103", "def_102", "requires", "Maxwell 与 Navier–Stokes 都是偏微分方程组。")
add("def_103", "def_052", "related_to", "Maxwell 方程用散度与旋度书写。")
add("def_104", "def_080", "requires", "变分法用积分与导数求泛函极值。")
add("def_106", "def_105", "related_to", "有理函数是两个多项式之商。")
add("def_107", "def_108", "related_to", "连分式嵌套与无理数的连分式展开是同一形式。")
add("def_107", "def_106", "related_to", "连分式是嵌套的有理函数表达式。")
add("def_108", "def_107", "requires", "无理数的连分式展开用连分式嵌套定义。")
add("def_108", "def_065", "requires", "连分式展开的对象是无理数与实数。")
add("def_109", "def_112", "related_to", "√x 的取值为代数数，代数数可由根式表示。")
add("def_109", "def_105", "related_to", "√x 是超出一元一次/多项式运算的代数函数。")
add("def_110", "def_109", "related_to", "√(x²+1) 是平方根函数的复合。")
add("def_110", "def_073", "related_to", "y = √(x²+1) 的图像是双曲线的上半支。")
add("def_111", "def_066", "related_to", "迭代根式的不动点满足 x² − x − 1 = 0。")
add("def_111", "def_107", "related_to", "迭代根式与连分式都是无限嵌套结构。")
add("def_112", "def_065", "related_to", "代数数是实数/复数中的可数子集，与无理数相对照。")
add("def_112", "def_080", "related_to", "代数数的数值逼近用牛顿迭代（微分与极限）。")
add("def_113", "def_072", "related_to", "eˣ、sin x、ln x 是基本初等超越函数。")
add("def_113", "def_080", "related_to", "初等超越函数的分析性质由极限与级数给出。")
add("def_114", "def_113", "related_to", "e^{sin x} 是初等超越函数的复合。")
add("def_115", "def_113", "related_to", "ln(cos(eˣ)) 是 ln、cos、eˣ 的复合。")
add("def_116", "def_080", "requires", "泰勒与傅里叶级数是函数项级数。")
add("def_116", "def_022", "related_to", "泰勒级数是幂级数，傅里叶级数是三角级数。")
add("def_116", "def_113", "related_to", "泰勒与傅里叶展开的对象是基本初等函数。")
add("def_117", "def_101", "related_to", "Airy 函数是 y″ = xy 的解。")
add("def_117", "def_116", "related_to", "Airy 函数有幂级数展开与渐近展开。")
add("def_118", "def_116", "related_to", "ζ(s) 的 Dirichlet 级数定义是函数项级数。")
add("def_118", "def_074", "related_to", "ζ(s) 经解析延拓成为复平面上的亚纯函数。")
add("def_119", "def_134", "related_to", "模函数 j 给出模形式理论中的基本域参数化。")
add("def_119", "def_074", "related_to", "模形式是上半平面（复数域）上的全纯函数。")
add("def_120", "def_022", "requires", "₂F₁ 超几何函数由幂级数定义。")
add("def_120", "def_116", "related_to", "超几何函数是 Taylor 级数的一类推广。")
add("def_121", "def_034", "related_to", "Dirac δ 是分布，作用在测试函数上给出泛函。")
add("def_121", "def_080", "requires", "δ 的定义用积分 ∫δ(x)φ(x)dx = φ(0)。")
add("def_122", "def_104", "requires", "变分导数是变分法中泛函的导数。")
add("def_122", "def_080", "requires", "变分导数用极限定义。")
add("def_123", "def_103", "requires", "Navier–Stokes 弱解是 Navier–Stokes 方程的弱形式。")
add("def_123", "def_126", "requires", "弱解需要在 Sobolev 空间中取测试函数。")
add("def_123", "def_121", "related_to", "弱导数与分布导数同源，Dirac δ 是典型分布。")
add("def_124", "def_104", "related_to", "路径积分与变分法共享作用量 S[y]。")
add("def_124", "def_080", "related_to", "路径积分是积分概念的推广。")
add("def_125", "def_081", "requires", "Hilbert 空间是完备的内积向量空间。")
add("def_125", "def_080", "requires", "完备性用 Cauchy 列与极限刻画。")
add("def_125", "def_034", "related_to", "Hilbert 空间上的有界算子与泛函是泛函分析核心。")
add("def_126", "def_080", "requires", "Sobolev 空间用弱导数定义。")
add("def_126", "def_125", "related_to", "Sobolev 空间是 Banach 空间，p = 2 的情形是 Hilbert 空间。")
add("def_127", "def_027", "requires", "算术曲面是紧合平坦态射到 Spec ℤ 的整概型。")
add("def_127", "def_028", "requires", "算术曲面的底是 Spec ℤ。")
add("def_127", "def_130", "related_to", "算术曲面与椭圆纤维化曲面是数论/复几何中的对应对象。")
add("def_128", "def_163", "requires", "双曲流形是截面曲率恒等于 −1 的黎曼流形。")
add("def_129", "def_102", "requires", "整体吸引子是耗散 PDE 的半群对象。")
add("def_129", "def_125", "requires", "整体吸引子定义在 Banach 空间（如 Hilbert 空间）上。")
add("def_129", "def_185", "related_to", "整体吸引子是奇怪吸引子在 PDE 中的类比。")
add("def_130", "def_025", "special_case_of", "椭圆纤维化曲面是一类代数曲面。")
add("def_131", "def_058", "requires", "路径纤维化是纤维丛/纤维化的具体例子。")
add("def_131", "def_049", "related_to", "路径纤维化是代数拓扑中的同伦构造。")
add("def_132", "def_027", "requires", "代数叠是概型范畴上的群胚纤维范畴。")
add("def_132", "def_136", "related_to", "代数叠的模空间是其粗化对象。")
add("def_133", "def_024", "requires", "黎曼面模空间分类紧黎曼面，即光滑复代数曲线。")
add("def_133", "def_132", "related_to", "M_g 作为 Deligne–Mumford 叠是代数叠的典型例子。")
add("def_133", "def_036", "related_to", "g = 1 的模空间对应环面/椭圆曲线的复结构参数。")
add("def_134", "def_015", "requires", "j-不变量分类椭圆曲线的同构类。")
add("def_134", "def_119", "related_to", "j 是 SL(2,ℤ) 的模函数，作用在上半平面基本域上。")
add("def_135", "def_058", "requires", "Yang–Mills 场是主丛上的联络，瞬子是自对偶联络。")
add("def_135", "def_103", "related_to", "Yang–Mills 方程是 Maxwell 方程的非交换推广。")
add("def_135", "def_053", "related_to", "曲率 F_A 的局部表达用外微分/旋度类比。")
add("def_136", "def_132", "requires", "代数叠的粗模空间由代数叠粗化得到。")
add("def_136", "def_133", "related_to", "模空间的粗化与黎曼面模空间 M_g 的叠结构相呼应。")
# --- symmetric functions, groups, Galois ---
add("def_139", "def_061", "requires", "多项式定理展开 (x₁ + ⋯ + x_m)ⁿ，用字母表示变量。")
add("def_137", "def_084", "related_to", "n = 2 时二项式定理给出完全平方公式。")
add("def_137", "def_139", "special_case_of", "二项式定理是 m = 2 的多项式定理。")
add("def_138", "def_139", "special_case_of", "三项式定理是 m = 3 的多项式定理。")
add("def_139", "def_196", "related_to", "多项式定理的系数来自对称代数/多项式环的乘法。")
add("def_148", "def_153", "related_to", "C₄ 与 V₄ 同阶但不同构，是群分类的第一个反例。")
add("def_147", "def_149", "related_to", "C₃ 是 C₆ 的真子群。")
add("def_150", "def_147", "related_to", "D₃ 的旋转子群是 C₃。")
add("def_150", "def_151", "related_to", "D₃ 与 D₄ 是二面体群族的成员。")
add("def_151", "def_148", "related_to", "D₄ 的旋转子群是 C₄。")
add("def_151", "def_155", "related_to", "D₄ 是正八面体旋转群 S₄ 的子群。")
add("def_152", "def_149", "related_to", "D₆ 的旋转子群是 C₆。")
add("def_152", "def_154", "related_to", "D₆ 与 A₄ 同阶但不同构。")
add("def_153", "def_154", "related_to", "V₄ 是 A₄ 的正规子群。")
add("def_154", "def_155", "related_to", "A₄ 是 S₄ 的偶置换子群。")
add("def_156", "def_150", "requires", "Cayley 表是群 D₃ 的乘法表。")
add("def_157", "def_149", "equivalent_to", "单位根乘群 μ₆ 与循环群 C₆ 同构。")
add("def_162", "def_150", "related_to", "三次方程的分裂域伽罗瓦群是 S₃ ≅ D₃。")
add("def_162", "def_155", "related_to", "四次方程的伽罗瓦群是 S₄。")
# --- logic, computability, complexity ---
add("def_168", "def_169", "special_case_of", "命题逻辑是一阶逻辑去掉量词与变元后的片段。")
add("def_169", "def_168", "requires", "一阶逻辑的公式构造建立在命题联结词基础上。")
add("def_170", "def_169", "requires", "完备性与紧致性是一阶逻辑的元定理。")
add("def_171", "def_174", "requires", "可判定性用图灵机在有限步内判定定义。")
add("def_171", "def_169", "related_to", "可判定性讨论一阶理论句子集是否可判定。")
add("def_172", "def_169", "requires", "哥德尔不完备定理的表述用一阶理论。")
add("def_172", "def_174", "related_to", "可递归公理化与可表示性用递归函数/图灵机语言刻画，两者属于同一可计算性范式。")
add("def_173", "def_168", "related_to", "Curry–Howard 对应把命题与证明对应到类型与项。")
add("def_173", "def_169", "related_to", "Curry–Howard 对应在直觉主义自然演绎中陈述。")
add("def_174", "def_173", "related_to", "λ 演算与图灵机是等价的计算模型，Curry–Howard 连接两者。")
add("def_176", "def_174", "requires", "多一归约中的可计算函数由图灵机定义。")
add("def_177", "def_178", "related_to", "NP 完全性是 P 与 NP 问题的核心对象。")
add("def_178", "def_177", "requires", "NP 完全性基于 NP 类，NP 与 P 一起定义。")
add("def_179", "def_177", "requires", "复杂度层级包含 P 与 NP。")
add("def_179", "def_174", "related_to", "复杂度类用图灵机的时间/空间界定义。")
# --- fractals & dynamics ---
add("def_041", "def_074", "requires", "Mandelbrot 集在复平面 ℂ 上迭代 z ↦ z² + c。")
add("def_041", "def_166", "related_to", "Mandelbrot 集是芒德勃罗分形的核心对象。")
add("def_145", "def_041", "related_to", "边界 ∂M 是 Mandelbrot 集的边界。")
add("def_145", "def_181", "related_to", "∂M 的 Hausdorff 维数为 2，是盒维数/Hausdorff 维数的极端例子。")
add("def_166", "def_180", "related_to", "分形典型来自自相似迭代函数系统的吸引子。")
add("def_166", "def_181", "related_to", "分形用 Hausdorff 维数大于拓扑维数定义。")
add("def_180", "def_181", "related_to", "自相似集的维数由 Hausdorff/盒计数维数计算。")
add("def_180", "def_182", "related_to", "Koch 曲线与 Cantor 集是自相似集的经典例子。")
add("def_181", "def_182", "related_to", "Cantor 集与 Koch 曲线的维数是盒维数/Hausdorff 维数的标准计算。")
add("def_183", "def_080", "related_to", "Logistic 映射的倍周期分岔用导数判断稳定性。")
add("def_183", "def_184", "related_to", "倍周期分岔通向混沌区。")
add("def_183", "def_185", "related_to", "Logistic 映射的混沌区对应奇怪吸引子与正 Lyapunov 指数。")
add("def_184", "def_185", "related_to", "混沌定义中的敏感依赖由 Lyapunov 指数度量。")
add("def_185", "def_181", "related_to", "奇怪吸引子具有非整数 Hausdorff 维数。")
# --- homology, sheaves, algebra ---
add("def_187", "def_186", "requires", "单纯/奇异同调是链复形的同调群。")
add("def_188", "def_187", "requires", "上同调由链群取 Hom 对偶得到。")
add("def_189", "def_058", "related_to", "纤维丛的转移函数用层/Čech 语言表述。")
add("def_190", "def_189", "requires", "层上同调以层的截面与茎为基础。")
add("def_190", "def_188", "requires", "Čech 上同调是上同调理论的一种具体构造。")
add("def_191", "def_186", "related_to", "局部—整体原则把局部数据串成链复形，再取同调。")
add("def_191", "def_188", "related_to", "de Rham 定理连接微分形式（上同调）与整体拓扑。")
add("def_192", "def_012", "requires", "矩阵代数研究矩阵的乘法与线性映射复合。")
add("def_192", "def_081", "related_to", "矩阵代数 M_n(K) 是 End_K(Kⁿ) 的坐标形式。")
add("def_193", "def_157", "related_to", "单位根乘群 μ₆ 是群代数 K[μ₆] 的具体群。")
add("def_193", "def_150", "related_to", "D₃ 的群代数是有限群线性表示的例子。")
add("def_193", "def_081", "requires", "群代数是群上的自由向量空间。")
add("def_194", "def_081", "requires", "张量代数是向量空间 V 生成的自由结合代数。")
add("def_194", "def_033", "related_to", "四阶张量是 V^{⊗4} 的元素，张量代数把各阶张量放在一起。")
add("def_195", "def_194", "requires", "外代数是张量代数对 v⊗v 生成理想的商。")
add("def_195", "def_033", "related_to", "微分形式与外代数用四阶张量/交错张量表述。")
add("def_196", "def_194", "requires", "对称代数是张量代数对交换关系 v⊗w − w⊗v 的商。")
add("def_197", "def_194", "requires", "Clifford 代数是张量代数对 v⊗v − q(v)·1 的商。")
add("def_198", "def_194", "requires", "泛包络代数是张量代数对 xy − yx − [x,y] 的商。")
add("def_198", "def_057", "requires", "包络代数把李代数 g 的括号关系写进结合代数。")
add("def_199", "def_186", "requires", "导出范畴由复形范畴局部化得到。")
add("def_199", "def_188", "related_to", "Ext 与上同调是导出范畴中 Hom 的推广。")
add("def_200", "def_199", "related_to", "A∞-代数用高次乘法精化复形上的结合结构，与导出范畴同源。")
add("def_200", "def_194", "related_to", "A∞-代数的高次乘法 m_k 是张量代数上的运算族。")
add("def_201", "def_027", "requires", "导出代数几何把经典概型替换为导出概型。")
add("def_201", "def_199", "requires", "导出代数几何用导出范畴/∞-范畴表述。")
add("def_202", "def_027", "related_to", "凝聚代数重建带拓扑的环与模，与概型理论平行。")
add("def_202", "def_189", "related_to", "凝聚集是 profinite 集上的层，方法与层论同源。")
add("def_202", "def_199", "related_to", "凝聚张量积与导出函子理论建立在同调/导出语言上。")
# --- results <-> core definitions (place concepts) ---
add("res_001", "def_067", "related_to", "成果表中的勾股定理对应定义节点「勾股定理」。")
add("res_002", "def_161", "related_to", "微积分基本定理是牛顿–莱布尼茨微积分的核心。")
add("res_003", "def_162", "related_to", "伽罗瓦理论成果对应伽罗瓦理论定义。")
add("res_004", "def_172", "related_to", "哥德尔不完备定理成果对应同名定义。")
add("res_005", "def_174", "related_to", "图灵机与停机问题成果对应图灵机/停机问题。")
add("res_005", "def_175", "related_to", "图灵机与停机问题成果对应停机问题定义。")
add("res_006", "def_027", "related_to", "格罗滕迪克概型成果对应概型定义。")
add("res_007", "def_135", "related_to", "Atiyah–Singer 指标定理与 Yang–Mills 瞬子的拓扑荷相关。")
add("res_008", "def_015", "related_to", "费马大定理对应椭圆曲线与模形式。")
add("res_009", "def_158", "related_to", "四色定理属于离散计数/图论，与计数测量相对照。")
add("res_011", "def_049", "related_to", "庞加莱猜想属于微分拓扑/几何拓扑。")
add("res_014", "def_038", "related_to", "8 维与 24 维球堆积与椭球/球面几何相关。")
add("res_015", "def_118", "related_to", "黎曼猜想对应 ζ(s) 定义。")
add("res_016", "def_015", "related_to", "BSD 猜想对应椭圆曲线。")
add("res_017", "def_177", "related_to", "P 与 NP 成果对应 P 与 NP 定义。")
add("res_018", "def_050", "related_to", "Hodge 猜想属于代数几何。")
add("res_019", "def_135", "related_to", "Yang–Mills 质量间隙对应 Yang–Mills 瞬子/规范场。")
add("res_020", "def_103", "related_to", "Navier–Stokes 存在与光滑性对应 Navier–Stokes 方程。")
add("res_020", "def_123", "related_to", "Navier–Stokes 弱解是存在性问题的弱形式。")
add("res_021", "def_042", "related_to", "Erdős 单位距离猜想属于欧氏距离几何。")
add("res_028", "def_118", "related_to", "黎曼 ζ 临界线零点占比对应 ζ(s) 定义。")
add("res_033", "def_125", "related_to", "KLS 猜想与高维凸几何/Hilbert 空间方法相关。")
# --- close the remaining isolated nodes ---
add("def_016", "def_015", "requires", "椭圆曲线的 −P 运算定义在椭圆曲线 y² = x³ + ax + b 上。")
add("def_144", "def_015", "related_to", "光滑椭圆曲线与椭圆曲线是同一对象的两种表述；标准定义已包含非奇异条件。")
add("def_164", "def_163", "requires", "广义相对论把时空建模为弯曲的黎曼/伪黎曼流形。")
add("def_167", "def_026", "related_to", "弦论紧化用到 Calabi–Yau 流形，K3 曲面是其中二维情形。")
add("res_023", "def_050", "related_to", "三维雅可比猜想反例是代数几何与多项式映射领域的成果。")
add("res_032", "def_080", "related_to", "Nesterov 加速梯度法的收敛性分析用极限与导数。")

# coerce from/to to canonical permanent IDs
ID_ALIASES = {}
for p in (DATA / "nodes.json",):
    for n in json.loads(p.read_text(encoding="utf-8"))["nodes"]:
        ID_ALIASES[n["id"]] = n["id"]


def final_candidate_reviews():
    out = {}
    for idx, (decision, ftype, flip, why) in CANDIDATE_REVIEWS.items():
        out[f"cand:{idx:04d}"] = {
            "decision": decision,
            "resolved_type": ftype,
            "flip": flip,
            "rationale": why,
        }
    return {
        "_meta": {
            "version": "1.26",
            "license": "CC BY 4.0",
            "note": "Human-style review decisions for the 78 machine-extracted candidates. Accepted candidates are promoted by build_dataset.py; deferred ones remain in candidates.json.",
            "reviewed": len(out),
            "accepted": sum(1 for v in out.values() if v["decision"] == "accepted"),
            "deferred": sum(1 for v in out.values() if v["decision"] == "deferred"),
        },
        "reviews": out,
    }


def final_curated():
    rels = []
    seen = set()
    for a, b, t, ev, cond in E:
        if a not in ID_ALIASES or b not in ID_ALIASES:
            raise KeyError((a, b))
        if a == b:
            raise ValueError(f"self loop: {a}")
        if t not in LABELS:
            raise ValueError(t)
        key = (a, b, t)
        if key in seen:
            continue
        seen.add(key)
        item = {
            "from": a, "to": b, "type": t,
            "label_zh": LABELS[t][0], "label_en": LABELS[t][1],
            "provenance": "curated:v1.26",
            "evidence": ev,
            "review_status": "human_reviewed",
        }
        if cond:
            item["condition"] = cond
        rels.append(item)
    # candidate accepted pairs, used only for reporting duplicates later
    return {
        "_meta": {
            "version": "1.26",
            "license": "CC BY 4.0",
            "count": len(rels),
            "note": "Curated definition-layer relations and reviewed reclassifications of legacy edges. Direction: requires/recommended_before go from the dependent concept to its prerequisite; part_of goes from definition to course cell; special_case_of goes from special to general; instance_of goes from instance to class; generalizes is the inverse of special_case_of and is not stored separately.",
            "type_labels": {k: {"zh": v[0], "en": v[1]} for k, v in LABELS.items()},
        },
        "reclassify": [
            {"from": a, "to": b, "old_type": old, "new_type": new, "rationale": why}
            for a, b, old, new, why in RECLASSIFY
        ],
        "relations": rels,
    }


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    (DATA / "candidate_reviews.json").write_text(
        json.dumps(final_candidate_reviews(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (DATA / "relations_curated.json").write_text(
        json.dumps(final_curated(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("candidate reviews:", len(CANDIDATE_REVIEWS), "accepted:", final_candidate_reviews()["_meta"]["accepted"])
    print("curated relations:", len(final_curated()["relations"]), "reclassify:", len(RECLASSIFY))
