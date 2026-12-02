"""최종 기획(구현 학기) 유스케이스 다이어그램 -> usecase_final.png  (강의노트 8장 23~28쪽 표기)
액터 · 유스케이스 · 시스템 경계 · 연관(실선) · 액터 일반화(빈 삼각형) · 포함·확장 관계(점선 화살표, 글자 표시 없음)
실행: python make_usecase.py
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon

FP = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
fm.fontManager.addfont(FP)
plt.rcParams["font.family"] = fm.FontProperties(fname=FP).get_name()
LINE, FILL = "#333333", "#FFF8E6"

fig, ax = plt.subplots(figsize=(19, 11))
ax.set_xlim(0, 19); ax.set_ylim(0, 11); ax.axis("off")
ax.text(0.2, 10.75, "유스케이스 다이어그램 — 유담 최종 기획 (구현 학기)", fontsize=15, fontweight="bold", va="center")


def actor(x, y, name, sub=None, s=1.0):
    ax.add_patch(Circle((x, y + 0.42 * s), 0.13 * s, fc="white", ec=LINE, lw=1.4, zorder=3))
    ax.plot([x, x], [y + 0.29 * s, y - 0.05 * s], color=LINE, lw=1.4)
    ax.plot([x - 0.22 * s, x + 0.22 * s], [y + 0.2 * s, y + 0.2 * s], color=LINE, lw=1.4)
    ax.plot([x, x - 0.18 * s], [y - 0.05 * s, y - 0.32 * s], color=LINE, lw=1.4)
    ax.plot([x, x + 0.18 * s], [y - 0.05 * s, y - 0.32 * s], color=LINE, lw=1.4)
    ax.text(x, y - 0.45 * s, name, ha="center", va="top", fontsize=12, fontweight="bold")
    if sub:
        ax.text(x, y - 0.78 * s, sub, ha="center", va="top", fontsize=10.5, color="#555")


UC = {}


def uc(key, x, y, text, w=2.9, h=0.72):
    UC[key] = (x, y, w, h)
    ax.add_patch(Ellipse((x, y), w, h, fc=FILL, ec=LINE, lw=1.3, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=11.5, zorder=3)


def edge_pt(key, tx, ty):
    """타원 경계에서 (tx, ty) 방향의 점."""
    import math
    x, y, w, h = UC[key]
    ang = math.atan2((ty - y) / (h / 2), (tx - x) / (w / 2))
    return x + w / 2 * math.cos(ang), y + h / 2 * math.sin(ang)


def assoc(p, key):
    x, y, w, h = UC[key]
    q = (x - w / 2, y) if p[0] < x else (x + w / 2, y)  # 액터 쪽 옆 끝
    ax.plot([p[0], q[0]], [p[1], q[1]], color=LINE, lw=1.1, zorder=1)


def dep(a, b, label, dy=0.12):
    """a ··> b  (include: 기본 → 포함, extend: 확장 → 기본)"""
    xb, yb = UC[b][:2]
    xa, ya = UC[a][:2]
    p = edge_pt(a, xb, yb); q = edge_pt(b, xa, ya)
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="->", color="#444", lw=1.1, ls="--"), zorder=1)
    # 팀 결정(PR #39): 점선 화살표의 «include»·«extend» 글자와 조건 표시는 쓰지 않는다


# 시스템 경계
ax.add_patch(FancyBboxPatch((3.3, 0.35), 11.1, 10.0, boxstyle="round,pad=0,rounding_size=0.15", fc="#FAFAFA",
                            ec=LINE, lw=1.5, zorder=0))
ax.text(8.85, 10.05, "유담 YU:DAM (모바일 웹)", ha="center", fontsize=14, fontweight="bold")
ax.plot([3.5, 14.2], [2.55, 2.55], color="#999", lw=1, ls=(0, (4, 3)))
ax.text(3.6, 2.35, "운영 · B2B", fontsize=10.5, color="#666", va="top")

# 관람객 유스케이스 (왼쪽 열)
uc("profile", 5.4, 9.1, "프로필 설정\n(시각 경험 · 해설 길이)", h=0.85)
uc("shoot", 5.4, 7.75, "유물 촬영")
uc("listen", 5.4, 6.25, "맞춤 해설 듣기")
uc("feedback", 5.4, 5.15, "피드백 보내기\n(더 짧게 · 어려워요)", w=2.9, h=0.85)
uc("ask", 5.4, 4.05, "추가 질문하기 (음성·글)")
uc("journal", 5.4, 3.1, "관람 일지 듣기")
# 포함 · 확장 (가운데 · 오른쪽 열)
uc("guide", 9.3, 9.1, "촬영 가이드 받기\n(위치·개수 안내, 자동 촬영)", w=3.3, h=0.85)
uc("recog", 9.3, 7.75, "유물 인식")
uc("retake", 13.0, 7.75, "재촬영 안내 받기", w=2.6)
uc("zoom", 9.3, 6.75, "부분 확대 보기", w=2.6)
uc("gen", 12.6, 6.25, "해설 생성", w=2.3)
uc("answer", 9.3, 4.05, "근거 기반 답변 받기", w=3.0)
# 운영 · B2B
uc("review", 7.0, 1.9, "해설 초안 검수", w=2.7)
uc("register", 7.0, 0.95, "유물 등록 · 전시실 매핑", w=3.2, h=0.66)
uc("import", 11.4, 0.95, "공공 유물 데이터 가져오기", w=3.1, h=0.66)

# include / extend
dep("shoot", "guide", "«include»")
dep("shoot", "recog", "«include»")
dep("retake", "recog", "«extend»\n[인식 실패 · 종류 수준]", dy=0.42)
dep("zoom", "listen", "«extend» [저시력]")
dep("feedback", "listen", "«extend»")
dep("gen", "listen", "«extend» [검수 해설 없음]", dy=-0.3)
dep("ask", "answer", "«include»")
dep("register", "import", "«include»")

# 액터
VX, VY = 1.5, 6.2
actor(VX, VY, "시각장애 관람객", s=1.25)
for x, name in ((0.55, "선천 전맹"), (1.5, "후천 전맹"), (2.45, "저시력")):
    actor(x, 3.6, name, s=0.95)
    ax.plot([x, VX], [4.15, 5.05], color=LINE, lw=1.1)
ax.add_patch(Polygon([[VX, 5.13], [VX - 0.14, 4.88], [VX + 0.14, 4.88]], closed=True, fc="white", ec=LINE, lw=1.2, zorder=3))
vp = (VX + 0.3, VY + 0.25)
for k in ("profile", "shoot", "listen", "ask", "journal"):
    assoc(vp, k)

CX, CY = 1.5, 1.4
actor(CX, CY, "학예사", "(박물관 · B2B)", s=1.1)
for k in ("review", "register"):
    assoc((CX + 0.3, CY + 0.25), k)

for (x, y, name), keys in (((17.6, 8.6, "객체 탐지 모델"), ("guide",)),
                           ((17.6, 5.95, "LLM 서비스"), ("gen", "answer")),
                           ((17.6, 3.45, "TTS 서비스"), ("listen", "journal")),
                           ((17.6, 1.0, "공공 유물 데이터 API"), ("import",))):
    actor(x, y, name, "«외부 시스템»", s=1.0)
    for k in keys:
        assoc((x - 0.3, y + 0.2), k)

plt.savefig("usecase_final.png", dpi=150, bbox_inches="tight", facecolor="white")
print("ok")
