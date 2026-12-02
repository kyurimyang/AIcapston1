"""Graphviz로 UML 클래스(3칸) 그리기 도구."""
import html
import subprocess

FILL = {"boundary": "#E8F1F0", "control": "#FFF8E6", "entity": "#FFFFFF", "interface": "#F7F2FF",
        "component": "#F1F1F1", "class": "#FFF8E6", "data": "#FFFFFF", "enum": "#F7F2FF"}


def label(name, st, attrs=(), ops=(), kind=None):
    e = html.escape
    kind = kind or st
    head = (f'<FONT POINT-SIZE="10">&laquo;{e(st)}&raquo;</FONT><BR/>' if st else "") + f"<B>{e(name)}</B>"
    br = '<BR ALIGN="LEFT"/>'
    a = br.join(e(x) for x in attrs) + (br if attrs else "")
    o = br.join(e(x) for x in ops) + (br if ops else "")
    rows = f'<TR><TD BGCOLOR="{FILL.get(kind, "#FFFFFF")}">{head}</TD></TR>'
    rows += f'<TR><TD ALIGN="LEFT" BALIGN="LEFT">{a or " "}</TD></TR>'
    if kind != "enum":
        rows += f'<TR><TD ALIGN="LEFT" BALIGN="LEFT">{o or " "}</TD></TR>'
    return f'<<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="5" BGCOLOR="white">{rows}</TABLE>>'


EDGE = {
    "dep": 'style=dashed, arrowhead=vee',                       # 의존
    "real": 'style=dashed, arrowhead=onormal',                  # 실현 (구현 → 인터페이스)
    "gen": 'arrowhead=onormal',                                 # 일반화
    "assoc": 'arrowhead=none',                                  # 연관
    "nav": 'arrowhead=vee',                                     # 방향 연관
    "comp": 'dir=back, arrowtail=diamond, arrowhead=none',      # 합성 (◆ 쪽이 전체)
    "agg": 'dir=back, arrowtail=odiamond, arrowhead=none',      # 집약
}


def render(name, title, clusters, edges, graph_attr="", out_png=None, ranks=()):
    """clusters: [(cluster_title or None, [(id, label), ...], style)]
       edges: [(a, b, kind, label, taillabel, headlabel, extra)]"""
    L = [f'digraph {name} {{',
         f'  graph [fontname="Noto Sans CJK KR", fontsize=18, label="{title}", labelloc=t, pad=0.3, dpi=170, {graph_attr}];',
         '  node [shape=plain, fontname="Noto Sans CJK KR", fontsize=11];',
         '  edge [fontname="Noto Sans CJK KR", fontsize=10, color="#444444", arrowsize=0.8];']
    for i, (ct, nodes, style) in enumerate(clusters):
        if ct:
            L.append(f'  subgraph cluster_{i} {{ label="{ct}"; style="rounded,dashed"; color="#888888"; fontsize=14; {style}')
        for nid, lab in nodes:
            L.append(f'    {nid} [label={lab}];')
        if ct:
            L.append('  }')
    for r in ranks:
        L.append('  { rank=same; ' + '; '.join(r) + '; }')
    for i in range(len(ranks) - 1):
        L.append(f'  {ranks[i][0]} -> {ranks[i+1][0]} [style=invis];')
    for e in edges:
        a, b, k = e[:3]
        lab, tl, hl, extra = (list(e[3:]) + ["", "", "", ""])[:4]
        attrs = EDGE[k]
        for n_, v in (("label", lab), ("taillabel", tl), ("headlabel", hl)):
            if v:
                attrs += f', {n_}="{v}"'
        if extra:
            attrs += ", " + extra
        L.append(f'  {a} -> {b} [{attrs}];')
    L.append('}')
    dot = f"{name}.dot"
    open(dot, "w", encoding="utf-8").write("\n".join(L))
    subprocess.run(["dot", "-Tpng", dot, "-o", out_png or f"{name}.png"], check=True)
