"""강의노트(8장) 표기의 시퀀스 다이어그램 그리기 도구 (matplotlib).

- 액터: 사람 모양, 객체: ':이름' 상자 (밑줄), 분석 단계 객체는 boundary/control/entity 아이콘
- 생명선: 수직 점선, 제어 초점(활성 구간): 세로 막대
- 메시지: 실선 화살표(호출), 점선(응답), 자기 호출, create 메시지는 객체가 그 높이에서 생성됨
- 조각: loop / alt(else 구분선) / opt
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle

FP = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
fm.fontManager.addfont(FP)
plt.rcParams["font.family"] = fm.FontProperties(fname=FP).get_name()

FILL = "#FFF8E6"
LINE = "#333333"


def _icon(ax, kind, cx, cy, r=0.22):
    """boundary / control / entity 아이콘 (Jacobson 표기)."""
    ax.add_patch(Circle((cx, cy), r, fc=FILL, ec=LINE, lw=1.1, zorder=3))
    if kind == "boundary":
        ax.plot([cx - r - 0.18, cx - r - 0.18], [cy - r, cy + r], color=LINE, lw=1.1, zorder=3)
        ax.plot([cx - r - 0.18, cx - r], [cy, cy], color=LINE, lw=1.1, zorder=3)
    elif kind == "control":
        ax.add_patch(Polygon([[cx - 0.02, cy + r], [cx + 0.1, cy + r + 0.08], [cx + 0.1, cy + r - 0.08]],
                             closed=True, fc=LINE, ec=LINE, zorder=4))
    elif kind == "entity":
        ax.plot([cx - r, cx + r], [cy - r - 0.03, cy - r - 0.03], color=LINE, lw=1.1, zorder=3)


def _actor(ax, cx, cy):
    ax.add_patch(Circle((cx, cy + 0.42), 0.1, fc="white", ec=LINE, lw=1.1, zorder=3))
    ax.plot([cx, cx], [cy + 0.32, cy + 0.08], color=LINE, lw=1.1)
    ax.plot([cx - 0.16, cx + 0.16], [cy + 0.24, cy + 0.24], color=LINE, lw=1.1)
    ax.plot([cx, cx - 0.13], [cy + 0.08, cy - 0.12], color=LINE, lw=1.1)
    ax.plot([cx, cx + 0.13], [cy + 0.08, cy - 0.12], color=LINE, lw=1.1)


def draw(participants, steps, title, out, gap=2.3, dy=0.62, width=None, fs=10.5, right_pad=1.2):
    """participants: [(name, kind)]  kind: actor | object | boundary | control | entity
       steps: ("c", a, b, text) 호출 / ("r", a, b, text) 응답 / ("s", a, text) 자기 호출 /
              ("new", a, b, text) b를 생성 / ("frag", "alt|opt|loop", guard) / ("else", guard) / ("end",)
       a, b 는 participants 의 인덱스."""
    n = len(participants)
    x = [i * gap for i in range(n)]
    L, R = -1.2, x[-1] + right_pad
    created_at = {s[2]: None for s in steps if s[0] == "new"}

    # 1차: y 좌표 계산
    ys, y = [], -0.9
    for s in steps:
        if s[0] == "frag":
            ys.append(y); y -= 0.72
        elif s[0] == "else":
            ys.append(y); y -= 0.62
        elif s[0] == "end":
            ys.append(y); y -= 0.32
        elif s[0] == "s":
            ys.append(y); y -= dy * 1.15
        elif s[0] == "new":
            ys.append(y); y -= dy * 1.6
        else:
            ys.append(y); y -= dy
    bottom = y - 0.3

    W = width or max(14, (R - L) * 0.82)
    fig, ax = plt.subplots(figsize=(W, (1.9 - bottom) * 0.62))
    ax.set_xlim(L - 0.1, R + 0.1)
    ax.set_ylim(bottom - 0.2, 1.75)
    ax.axis("off")
    ax.text((L + R) / 2, 1.6, title, ha="center", fontsize=15, fontweight="bold")

    def head(i, top_y):
        name, kind = participants[i]
        if kind == "actor":
            _actor(ax, x[i], top_y + 0.1)
            ax.text(x[i], top_y - 0.22, name, ha="center", va="top", fontsize=fs + 0.5)
            return top_y - 0.5
        if kind in ("boundary", "control", "entity"):
            _icon(ax, kind, x[i], top_y + 0.35)
            t = ax.text(x[i], top_y + 0.02, f":{name}", ha="center", va="top", fontsize=fs + 0.5)
            return top_y - 0.35
        w = max(1.3, 0.115 * len(name) + 0.45)
        ax.add_patch(Rectangle((x[i] - w / 2, top_y - 0.05), w, 0.6, fc=FILL, ec=LINE, lw=1.1, zorder=3))
        ax.text(x[i], top_y + 0.25, f":{name}", ha="center", va="center", fontsize=fs + 0.5, zorder=4)
        ax.plot([x[i] - 0.06 * len(name) - 0.1, x[i] + 0.06 * len(name) + 0.1], [top_y + 0.08, top_y + 0.08],
                color=LINE, lw=0.8, zorder=4)
        return top_y - 0.05

    # 헤더와 생명선
    life_top = {}
    for i in range(n):
        if i in created_at:
            continue
        life_top[i] = head(i, 0.55)
    for k, s in enumerate(steps):
        if s[0] == "new":
            b = s[2]
            yb = ys[k]
            life_top[b] = head(b, yb - 0.3)
            created_at[b] = yb
    for i in range(n):
        ax.plot([x[i], x[i]], [life_top[i], bottom], color="#999", lw=1, ls=(0, (4, 3)), zorder=0)

    # 활성 구간: 호출 → 같은 쌍의 응답까지. 응답 없이 조각(else/end)을 지나면 짧은 막대
    open_calls, bars, depth = [], [], 0
    for k, s in enumerate(steps):
        if s[0] == "frag":
            depth += 1
        elif s[0] in ("else", "end"):
            keep = []
            for b, a, y0, d in open_calls:
                if d >= depth:
                    bars.append((b, y0, y0 - 0.35))
                else:
                    keep.append((b, a, y0, d))
            open_calls = keep
            if s[0] == "end":
                depth -= 1
        elif s[0] == "c":
            open_calls.append((s[2], s[1], ys[k], depth))
        elif s[0] == "r":
            for j in range(len(open_calls) - 1, -1, -1):
                b, a, y0, d = open_calls[j]
                if b == s[1] and a == s[2]:
                    bars.append((b, y0, ys[k])); open_calls.pop(j); break
        elif s[0] == "s":
            bars.append((s[1], ys[k] + 0.05, ys[k] - 0.4))
    for b, a, y0, d in open_calls:
        bars.append((b, y0, y0 - 0.35))
    for b, y0, y1 in bars:
        ax.add_patch(Rectangle((x[b] - 0.06, y1 - 0.05), 0.12, y0 - y1 + 0.1, fc="white", ec=LINE, lw=0.9, zorder=2))

    # 메시지·조각
    num, stack = 0, []
    for k, s in enumerate(steps):
        y = ys[k]
        if s[0] == "frag":
            d = len(stack)
            stack.append((y + 0.22, d))
            ax.text(L + 0.2 + d * 0.18, y, f" {s[1]} ", fontsize=fs + 0.5, fontweight="bold", va="center",
                    bbox=dict(boxstyle="square,pad=0.2", fc="#f4f4f4", ec="#555"), zorder=5)
            ax.text(L + 1.15 + d * 0.18, y, f"[{s[2]}]", fontsize=fs, va="center", color="#333", zorder=5)
            continue
        if s[0] == "else":
            d = len(stack) - 1
            ax.plot([L + 0.12 + d * 0.18, R - 0.12 - d * 0.18], [y + 0.24, y + 0.24], color="#555", lw=1, ls="--")
            ax.text(L + 0.25 + d * 0.18, y, f"[{s[1]}]", fontsize=fs, va="center", color="#333")
            continue
        if s[0] == "end":
            top, d = stack.pop()
            ax.add_patch(Rectangle((L + 0.12 + d * 0.18, y + 0.12), (R - L) - 0.24 - d * 0.36, top - y - 0.12,
                                   fc="none", ec="#555", lw=1.1, zorder=1))
            continue
        num += 1
        if s[0] == "s":
            a, t = s[1], s[2]
            x0 = x[a] + 0.07
            ax.plot([x0, x0 + 0.4, x0 + 0.4], [y, y, y - 0.28], color=LINE, lw=1, zorder=4)
            ax.annotate("", xy=(x0 + 0.06, y - 0.28), xytext=(x0 + 0.4, y - 0.28),
                        arrowprops=dict(arrowstyle="-|>", color=LINE, lw=1), zorder=4)
            ax.text(x[a] + 0.55, y - 0.1, f"{num}: {t}", fontsize=fs, va="center")
            continue
        kind, a, b, t = s
        xa = x[a] + (0.06 if b > a else -0.06)
        xb = x[b] - (0.06 if b > a else -0.06)
        if kind == "new":
            xb = x[b] - (0.7 if b > a else -0.7)
            y = y - 0.3 + 0.25
        ax.annotate("", xy=(xb, y), xytext=(xa, y),
                    arrowprops=dict(arrowstyle="-|>", color=LINE, lw=1.1, ls="--" if kind in ("r", "new") else "-"),
                    zorder=4)
        lab = f"{num}: {'«create» ' if kind == 'new' else ''}{t}"
        if abs(b - a) > 1:
            ax.text((xa + xb) / 2, y + 0.09, lab, ha="center", fontsize=fs)
        else:
            ax.text(min(xa, xb) + 0.08, y + 0.09, lab, ha="left", fontsize=fs)
    plt.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return num
