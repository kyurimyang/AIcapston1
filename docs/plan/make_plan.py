"""최종 기획 발표용 WBS · 간트 차트 · UI 화면 흐름도 -> wbs.png, gantt.png, ui_flow.png
구현 학기 12주, 3인(A: CV·모델 / B: 백엔드 / C: 프론트·UX), 2주 단위
실행: python make_plan.py
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

FP = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
fm.fontManager.addfont(FP)
plt.rcParams["font.family"] = fm.FontProperties(fname=FP).get_name()

INK, SUB, LINE = "#14181f", "#4b5563", "#cfd8d7"
TEAL, TEAL_L = "#0f5c5c", "#e8f1f0"
TYPE = {"설계": "#7fb7b2", "구현": "#0f5c5c", "테스트": "#e0a33a", "문서": "#8c8fa6"}
OWNER = {"A": "A · CV·모델", "B": "B · 백엔드", "C": "C · 프론트·UX", "공동": "3인 공동"}

# (id, 작업, 담당, 유형, 시작 2주칸(1~6), 끝 2주칸)
WBS = [
    ("1", "기획 · 설계", None, None, None, None),
    ("1.1", "요구사항 · 사용자 조사", "C", "설계", 1, 1),
    ("1.2", "시스템 구조 · DB · API 명세", "B", "설계", 1, 1),
    ("1.3", "인식 모델 · 데이터 파이프라인", "A", "설계", 1, 1),
    ("1.4", "UI · 접근성 설계", "C", "설계", 1, 2),
    ("2", "데이터 구축", None, None, None, None),
    ("2.1", "현장 촬영 · 불상 데이터 수집", "A", "구현", 1, 2),
    ("2.2", "유물 DB · 해설 근거 구축", "B", "구현", 2, 2),
    ("3", "인식 모델", None, None, None, None),
    ("3.1", "CLIP 파인튜닝 · 증강", "A", "구현", 2, 3),
    ("3.2", "FAISS 인덱스 · T·M 임계값", "A", "구현", 3, 4),
    ("3.3", "촬영 가이드 (탐지)", "A", "구현", 4, 4),
    ("4", "백엔드", None, None, None, None),
    ("4.1", "FastAPI 인식 · 해설 API", "B", "구현", 3, 3),
    ("4.2", "RAG 질문 답변", "B", "구현", 4, 4),
    ("4.3", "프로필 사용자화 · TTS 연동", "B", "구현", 4, 5),
    ("5", "프론트엔드", None, None, None, None),
    ("5.1", "React 모바일 웹 화면", "C", "구현", 3, 4),
    ("5.2", "음성 입출력 · 스크린리더 대응", "C", "구현", 4, 5),
    ("6", "테스트 · 문서", None, None, None, None),
    ("6.1", "조건별 인식 정확도 평가", "A", "테스트", 5, 5),
    ("6.2", "API 테스트 · 해설 환각 검수", "B", "테스트", 5, 5),
    ("6.3", "시각장애인 사용자 테스트", "C", "테스트", 6, 6),
    ("6.4", "통합 테스트", "공동", "테스트", 6, 6),
    ("6.5", "최종 보고서 · 발표", "공동", "문서", 6, 6),
]


def wbs_tree(out="wbs.png"):
    groups, cur = [], None
    for row in WBS:
        if row[2] is None:
            cur = (row, [])
            groups.append(cur)
        else:
            cur[1].append(row)
    W, H = 23.0, 8.4
    fig, ax = plt.subplots(figsize=(W, H))
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    root = FancyBboxPatch((W / 2 - 2.2, H - 1.05), 4.4, 0.8, boxstyle="round,pad=0.02,rounding_size=0.12",
                          fc=TEAL, ec=TEAL)
    ax.add_patch(root)
    ax.text(W / 2, H - 0.65, "0  유담 (구현 학기 12주)", ha="center", va="center", color="white", fontsize=17, fontweight="bold")
    n = len(groups); gw = W / n
    bar_y = H - 1.6
    ax.plot([gw / 2, W - gw / 2], [bar_y, bar_y], color=INK, lw=1.4)
    ax.plot([W / 2, W / 2], [H - 1.05, bar_y], color=INK, lw=1.4)
    for i, ((gid, gname, *_), kids) in enumerate(groups):
        cx = gw * i + gw / 2
        ax.plot([cx, cx], [bar_y, bar_y - 0.35], color=INK, lw=1.4)
        top = bar_y - 0.35
        ax.add_patch(FancyBboxPatch((cx - gw / 2 + 0.15, top - 0.75), gw - 0.3, 0.75,
                                    boxstyle="round,pad=0.02,rounding_size=0.1", fc=TEAL_L, ec=TEAL, lw=1.6))
        ax.text(cx, top - 0.375, f"{gid}  {gname}", ha="center", va="center", fontsize=15, fontweight="bold", color=TEAL)
        lx = cx - gw / 2 + 0.35
        y = top - 0.75
        for kid, name, owner, typ, s, e in kids:
            y -= 0.98
            ax.plot([lx, lx], [y + 0.98 - (0.0 if y + 0.98 == top - 0.75 else 0.42), y], color=LINE, lw=1.4)
            ax.plot([lx, lx + 0.2], [y, y], color=LINE, lw=1.4)
            ax.add_patch(FancyBboxPatch((lx + 0.2, y - 0.42), gw - 0.7, 0.84,
                                        boxstyle="round,pad=0.02,rounding_size=0.08", fc="white", ec=LINE, lw=1.3))
            ax.add_patch(Rectangle((lx + 0.2, y - 0.42), 0.09, 0.84, fc=TYPE[typ], ec="none"))
            ax.text(lx + 0.42, y + 0.14, f"{kid}  {name}", ha="left", va="center", fontsize=10.8, color=INK)
            wk = f"{2 * s - 1}–{2 * e}주"
            ax.text(lx + 0.42, y - 0.2, f"{OWNER[owner]}  ·  {wk}", ha="left", va="center", fontsize=10, color=SUB)
    # legend
    lx = 0.3
    for t, c in TYPE.items():
        ax.add_patch(Rectangle((lx, 0.22), 0.3, 0.3, fc=c, ec="none"))
        ax.text(lx + 0.42, 0.37, t, va="center", fontsize=12, color=INK)
        lx += 1.6
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def gantt(out="gantt.png"):
    rows = WBS
    nrow = len(rows)
    RH = 0.5
    LW = 7.4  # label column width
    CW = 1.95  # one 2-week column
    W = LW + CW * 6 + 0.2
    H = RH * (nrow + 2.6)
    fig, ax = plt.subplots(figsize=(W, H))
    ax.set_xlim(0, W); ax.set_ylim(-H, 0.2); ax.axis("off")
    # header
    ax.add_patch(Rectangle((0, -RH), W - 0.2, RH, fc=TEAL, ec="none"))
    ax.text(0.15, -RH / 2, "WBS", va="center", color="white", fontsize=12, fontweight="bold")
    ax.text(0.95, -RH / 2, "작업", va="center", color="white", fontsize=12, fontweight="bold")
    ax.text(5.6, -RH / 2, "담당", va="center", color="white", fontsize=12, fontweight="bold")
    for c in range(6):
        x = LW + c * CW
        ax.text(x + CW / 2, -RH / 2, f"{2 * c + 1}–{2 * c + 2}주", ha="center", va="center", color="white",
                fontsize=12, fontweight="bold")
    for i, (wid, name, owner, typ, s, e) in enumerate(rows):
        y = -RH * (i + 1)
        group = owner is None
        if group:
            ax.add_patch(Rectangle((0, y - RH), W - 0.2, RH, fc=TEAL_L, ec="none"))
        ax.plot([0, W - 0.2], [y - RH, y - RH], color=LINE, lw=0.8)
        fw = "bold" if group else "normal"
        ax.text(0.15, y - RH / 2, wid, va="center", fontsize=11, fontweight=fw, color=TEAL if group else INK)
        ax.text(0.95 if group else 1.15, y - RH / 2, name, va="center", fontsize=11, fontweight=fw,
                color=TEAL if group else INK)
        if not group:
            ax.text(5.6, y - RH / 2, {"공동": "공동"}.get(owner, owner), va="center", fontsize=11, color=SUB)
            x0 = LW + (s - 1) * CW + 0.08
            x1 = LW + e * CW - 0.08
            ax.add_patch(FancyBboxPatch((x0, y - RH + 0.11), x1 - x0, RH - 0.22,
                                        boxstyle="round,pad=0,rounding_size=0.08", fc=TYPE[typ], ec="none"))
    for c in range(7):
        x = LW + c * CW
        ax.plot([x, x], [-RH, -RH * (nrow + 1)], color=LINE, lw=0.8, ls="-" if c in (0, 6) else ":")
    # milestones
    ms = [(2, "설계 리뷰"), (4, "MVP 연결"), (6, "최종 발표")]
    for c, t in ms:
        x = LW + c * CW
        ax.plot([x - 0.04], [-RH * (nrow + 1) - 0.12], marker="v", color="#c0392b", ms=9)
        ax.text(x - 0.04, -RH * (nrow + 1) - 0.42, t, ha="center", fontsize=10.5, color="#c0392b")
    lx = 0.15
    for t, c in TYPE.items():
        ax.add_patch(Rectangle((lx, -RH * (nrow + 1) - 0.5), 0.28, 0.24, fc=c, ec="none"))
        ax.text(lx + 0.38, -RH * (nrow + 1) - 0.38, t, va="center", fontsize=11)
        lx += 1.3
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def ui_flow(out="ui_flow.png"):
    W, H = 17.9, 7.2
    fig, ax = plt.subplots(figsize=(W, H))
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    B = {}

    def box(k, x, y, title, sub, kind="main", w=2.9, h=1.25):
        fc, ec = {"main": ("white", TEAL), "err": ("#fdf3e6", "#c98a1f"), "dec": (TEAL_L, TEAL)}[kind]
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.14",
                                    fc=fc, ec=ec, lw=2))
        ax.text(x, y + 0.22, title, ha="center", va="center", fontsize=14, fontweight="bold", color=INK)
        ax.text(x, y - 0.27, sub, ha="center", va="center", fontsize=10.5, color=SUB)
        B[k] = (x, y, w, h)

    def arrow(a, b, label="", side=("r", "l"), rad=0.0, dashed=False, lp=(0, 0.18)):
        def pt(k, s):
            x, y, w, h = B[k]
            return {"r": (x + w / 2, y), "l": (x - w / 2, y), "t": (x, y + h / 2), "b": (x, y - h / 2)}[s]
        p, q = pt(a, side[0]), pt(b, side[1])
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=18, lw=1.6, color=INK,
                                     connectionstyle=f"arc3,rad={rad}", ls="--" if dashed else "-"))
        if label:
            ax.text((p[0] + q[0]) / 2 + lp[0], (p[1] + q[1]) / 2 + lp[1], label, ha="center", va="bottom",
                    fontsize=10.5, color=TEAL)

    y0 = 4.9
    box("on", 1.7, y0, "① 온보딩", "시각 경험 · 해설 길이")
    box("cam", 5.4, y0, "② 촬영 가이드", "음성 · 진동 → 자동 촬영")
    box("rec", 9.1, y0, "인식 결과", "OK / CATEGORY / RETAKE", kind="dec")
    box("exp", 12.8, y0, "③ 맞춤 해설", "음성 재생 · 다시/짧게/자세히")
    box("ask", 12.8, 1.9, "④ 음성 질문", "누르고 말하기 → 근거 답변")
    box("log", 16.4, 1.9, "관람 일지", "관람 후 오디오 요약", w=2.6)
    box("q", 5.4, 1.9, "보류 · 재촬영", "어둡다 · 흐리다 · 미검출", kind="err")
    box("cat", 9.1, 1.9, "종류 안내", "\"한 걸음 다가가 주세요\"", kind="err")

    def ln(p, q, label="", lp=(0, 0.12), dashed=False, ha="center"):
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=18, lw=1.6, color=INK,
                                     ls="--" if dashed else "-"))
        if label:
            ax.text((p[0] + q[0]) / 2 + lp[0], (p[1] + q[1]) / 2 + lp[1], label, ha=ha, va="bottom",
                    fontsize=10.5, color=TEAL)
    t, b = y0 - 0.625, 1.9 + 0.625
    ln((3.15, y0), (3.95, y0), "시작하기")
    ln((6.85, y0), (7.65, y0), "촬영")
    ln((10.55, y0), (11.35, y0), "[OK]")
    ln((12.5, t), (12.5, b), "질문", lp=(-0.12, 0), ha="right")
    ln((13.1, b), (13.1, t), "다시 듣기", lp=(0.12, 0), ha="left")
    ln((14.25, 1.9), (15.1, 1.9), "관람 종료")
    ln((5.1, t), (5.1, b), "[품질 미달]", lp=(-0.12, 0), ha="right")
    ln((5.7, b), (5.7, t), "다시 촬영", lp=(0.12, 0), ha="left")
    ln((9.1, t), (9.1, b), "[CATEGORY]", lp=(0.12, 0), ha="left")
    ln((8.2, t), (6.85, 2.3), "[RETAKE]", lp=(0.2, -0.35), ha="left")
    ln((7.65, 1.6), (6.85, 1.6), "다가가서", lp=(0, -0.42), dashed=True)
    ax.text(0.2, 6.8, "화면 흐름도 — 유물 인식 · 맞춤 해설 듣기", fontsize=15, fontweight="bold", color=INK)
    ax.text(0.2, 0.3, "흰 상자 = 기본 화면   주황 상자 = 예외 안내 화면   [ ] = 전환 조건   "
                      "모든 전환은 음성 안내 + 진동으로 함께 알림", fontsize=11, color=SUB)
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    wbs_tree(); gantt(); ui_flow()
