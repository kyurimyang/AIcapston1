"""최종 기획(구현 학기) 액티비티 다이어그램 -> activity_final.png  (강의노트 8장 30~34쪽 표기)
스윔레인 · 시작/종료 · 활동(둥근 상자) · 결정(마름모, [조건]) · Fork/Join(동기화 막대)
유스케이스 「유물 인식·맞춤 해설 듣기」를 중심으로 피드백 · 추가 질문 · 관람 일지까지
실행: python make_activity.py
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

FP = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
fm.fontManager.addfont(FP)
plt.rcParams["font.family"] = fm.FontProperties(fname=FP).get_name()
LINE, FILL, DEC, ERR = "#333333", "#FFF8E6", "#E8F1F0", "#FDECEA"

LANES = [("관람객", 0, 4.2), ("모바일 웹", 4.2, 9.0), ("유담 서버 (FastAPI)", 9.0, 14.4), ("외부 서비스", 14.4, 18.6)]
CX = [(a + b) / 2 for _, a, b in LANES]
DY = 0.95
NROW = 27.5
H = NROW * DY + 1.2

fig, ax = plt.subplots(figsize=(18.6 * 0.82, (H + 1.2) * 0.82))
ax.set_xlim(0, 18.6); ax.set_ylim(-H, 1.3); ax.axis("off")
ax.text(9.3, 1.05, "액티비티 다이어그램 — 유물 인식·맞춤 해설 듣기 (유담 최종 기획)", ha="center", fontsize=15, fontweight="bold")
for i, (name, a, b) in enumerate(LANES):
    ax.add_patch(Rectangle((a, -H), b - a, H + 0.6, fc="#FBFBFB" if i % 2 else "white", ec=LINE, lw=1.2, zorder=0))
    ax.add_patch(Rectangle((a, 0.0), b - a, 0.6, fc="#EEF3F2", ec=LINE, lw=1.2, zorder=0))
    ax.text((a + b) / 2, 0.3, name, ha="center", va="center", fontsize=13, fontweight="bold")

N = {}


def y_of(r):
    return -0.75 - r * DY


def act(k, lane, r, text, w=3.6, h=0.62, fc=FILL):
    x, y = CX[lane], y_of(r)
    N[k] = (x, y, w / 2, h / 2)
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.25",
                                fc=fc, ec=LINE, lw=1.2, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=10.5, zorder=3)


def dec(k, lane, r, text, w=2.0, h=0.82, dx=0):
    x, y = CX[lane] + dx, y_of(r)
    N[k] = (x, y, w / 2, h / 2)
    ax.add_patch(Polygon([[x, y + h / 2], [x + w / 2, y], [x, y - h / 2], [x - w / 2, y]], closed=True,
                         fc=DEC, ec=LINE, lw=1.2, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=9.8, zorder=3)


def start(k, lane, r):
    x, y = CX[lane], y_of(r)
    N[k] = (x, y, 0.18, 0.18)
    ax.add_patch(Circle((x, y), 0.18, fc="#14181f", ec="#14181f", zorder=2))


def end(k, lane, r):
    x, y = CX[lane], y_of(r)
    N[k] = (x, y, 0.22, 0.22)
    ax.add_patch(Circle((x, y), 0.22, fc="white", ec="#14181f", lw=1.5, zorder=2))
    ax.add_patch(Circle((x, y), 0.13, fc="#14181f", ec="#14181f", zorder=3))


def bar(k, x0, x1, r):
    y = y_of(r)
    N[k] = ((x0 + x1) / 2, y, (x1 - x0) / 2, 0.05)
    ax.add_patch(Rectangle((x0, y - 0.05), x1 - x0, 0.1, fc="#14181f", ec="#14181f", zorder=2))


def pt(k, side, off=0.0):
    x, y, hw, hh = N[k]
    return {"t": (x + off, y + hh), "b": (x + off, y - hh), "l": (x - hw, y + off), "r": (x + hw, y + off)}[side]


def flow(pts, label=None, lpos=0, ldx=0.08, ldy=0.08, ha="left"):
    xs, ys = zip(*pts)
    ax.plot(xs[:-1] + (xs[-1],), ys, color="#444", lw=1.1, zorder=1)
    ax.annotate("", xy=pts[-1], xytext=pts[-2], arrowprops=dict(arrowstyle="-|>", color="#444", lw=1.1), zorder=1)
    if label:
        x, y = pts[lpos]
        ax.text(x + ldx, y + ldy, label, fontsize=9.5, color="#0f5c5c", ha=ha, zorder=4,
                bbox=dict(boxstyle="round,pad=0.08", fc="white", ec="none"))


# ---------------- 노드 ----------------
start("s", 0, 0)
act("app", 0, 1, "앱을 연다", w=2.6)
dec("dprof", 1, 2, "저장된\n프로필?")
act("onb", 0, 3, "시각 경험 · 해설 길이 선택", w=3.4)
act("hold", 0, 4.3, "유물 쪽으로 폰을 든다", w=3.2)
act("frame", 1, 5.4, "카메라 프레임 전송 (약 0.5초마다)", w=4.2)
act("detect", 3, 6.4, "케이스 속 유물 위치 · 개수 탐지\n(사전학습 탐지 모델)", w=3.9, h=0.8)
dec("dstable", 2, 7.5, "가운데 ·\n흔들림 멈춤?", w=2.3, h=0.95)
act("guide", 1, 7.5, "음성 · 진동으로 위치 안내\n\"앞에 2점, 왼쪽과 오른쪽\"", w=4.2, h=0.8)
act("shoot", 1, 8.7, "자동 촬영 → 이미지 전송", w=3.6)
dec("dq", 2, 9.8, "밝기 · 선명도\n충분?", w=2.3, h=0.95)
act("embed", 2, 11.0, "CLIP 임베딩(다중 크롭) → FAISS 검색\n→ max_proto 집계", w=4.9, h=0.8)
dec("djudge", 2, 12.7, "인식 판정\n(T · M)", w=2.2, h=0.95)
act("retake", 1, 12.7, "재촬영 안내 (몸 동작)\nCATEGORY: \"반가사유상 종류로 보여요\"", w=4.5, h=0.8, fc=ERR)
dec("drev", 2, 14, "검수 해설\n있음?", w=2.1, h=0.9)
act("gen", 3, 15, "근거 문단 + 묘사 조건으로\n해설 생성 (LLM)", w=3.8, h=0.8)
act("save", 2, 16, "근거 검증 → 검수 대기로 저장", w=4.3)
dec("merge", 2, 17, "", w=0.6, h=0.42)
bar("fork", 9.6, 18.0, 17.8)
act("rec", 2, 18.7, "관람 기록 저장", w=3.0)
act("tts", 3, 18.7, "음성 변환 (TTS)", w=3.0)
bar("join", 9.6, 18.0, 19.6)
act("play", 1, 20.5, "맞춤 해설 재생\n(저시력: 얼굴 · 손 부분 확대)", w=4.2, h=0.8)
dec("dnext", 0, 21.7, "다음 행동?", w=2.4, h=0.95)
act("fb", 2, 21.7, "피드백 반영 → 프로필 갱신\n(더 짧게 · 어려워요 · 색 대신 크기)", w=4.9, h=0.8)
act("ask", 1, 22.9, "음성 · 글로 질문 (STT)", w=3.4)
act("rag", 2, 23.8, "근거 문단 검색 → 답변 · 근거 검증\n근거 없으면 \"자료에 없는 내용이에요\"", w=4.9, h=0.8)
act("llm", 3, 23.8, "답변 생성 (LLM)", w=3.0)
act("pans", 1, 24.7, "답변 음성 재생", w=3.0)
act("jour", 2, 25.7, "관람 일지 생성 (요약 + TTS)", w=4.0)
act("pj", 1, 26.5, "오늘 본 유물 일지 재생", w=3.4)
end("e", 0, 26.5)

# ---------------- 흐름 ----------------
flow([pt("s", "b"), pt("app", "t")])
flow([pt("app", "r"), (CX[1], y_of(1)), pt("dprof", "t")])
flow([pt("dprof", "l"), (CX[0], y_of(2)), pt("onb", "t")], "[없음]", 0, -0.75, 0.08)
flow([pt("onb", "b"), pt("hold", "t")])
flow([pt("dprof", "b"), (CX[1], y_of(3.9)), (CX[0] + 1.0, y_of(3.9)), (CX[0] + 1.0, pt("hold", "t")[1])], "[있음]", 0, 0.1, -0.35)
flow([pt("hold", "b"), (CX[0], y_of(5.4)), pt("frame", "l")])
flow([pt("frame", "r"), (CX[3], y_of(5.4)), pt("detect", "t")])
flow([pt("detect", "b"), (CX[3], y_of(7.5)), pt("dstable", "r")])
flow([pt("dstable", "l"), pt("guide", "r")], "[아니오]", 0, -0.95, 0.1)
flow([pt("guide", "l"), (3.95, y_of(7.5)), (3.95, y_of(4.3)), pt("hold", "r")])
flow([pt("dstable", "b"), (CX[2], y_of(8.7)), pt("shoot", "r")], "[예]", 0, 0.1, -0.35)
flow([pt("shoot", "b"), (CX[1], y_of(9.8)), pt("dq", "l")])
flow([pt("dq", "b"), pt("embed", "t")], "[예]", 0, 0.1, -0.35)
flow([pt("dq", "r"), (13.9, y_of(9.8)), (13.9, y_of(11.75)), (CX[1] + 1.2, y_of(11.75)), pt("retake", "t", 1.2)],
     "[아니오]", 0, 0.08, 0.08)
flow([pt("embed", "b"), pt("djudge", "t")])
flow([pt("djudge", "l"), pt("retake", "r")], "[RETAKE · CATEGORY]", 0, -2.05, 0.1)
flow([pt("retake", "l"), (3.75, y_of(12.7)), (3.75, y_of(4.45)), (pt("hold", "r")[0], y_of(4.45))])
flow([pt("djudge", "b"), pt("drev", "t")], "[OK]", 0, -0.55, -0.3)
flow([pt("drev", "r"), (CX[3], y_of(14)), pt("gen", "t")], "[없음]", 0, 0.1, 0.08)
flow([pt("gen", "b"), (CX[3], y_of(16)), pt("save", "r")])
flow([pt("drev", "l"), (9.35, y_of(14)), (9.35, y_of(17)), pt("merge", "l")], "[있음]", 0, -0.95, 0.08)
flow([pt("save", "b"), pt("merge", "t")])
flow([pt("merge", "b"), (CX[2], pt("fork", "t")[1])])
flow([(CX[2], y_of(17.8)), pt("rec", "t")])
flow([(CX[3], y_of(17.8)), pt("tts", "t")])
flow([pt("rec", "b"), (CX[2], y_of(19.6))])
flow([pt("tts", "b"), (CX[3], y_of(19.6))])
flow([(CX[2], y_of(19.6)), (CX[2], y_of(20.5)), pt("play", "r")])
flow([pt("play", "l"), (CX[0], y_of(20.5)), pt("dnext", "t")])
flow([pt("dnext", "r"), pt("fb", "l")], "[피드백]", 0, 0.15, 0.08)
flow([pt("fb", "r"), (14.1, y_of(21.7)), (14.1, y_of(13.5)), (CX[2] + 0.04, y_of(13.5))],
     "다시 설명", 1, -0.95, 0.4)
flow([pt("dnext", "b"), (CX[0], y_of(22.9)), pt("ask", "l")], "[질문]", 1, 0.15, 0.08)
flow([pt("ask", "r"), (CX[2], y_of(22.9)), pt("rag", "t")])
flow([pt("rag", "r"), pt("llm", "l")])
flow([pt("rag", "b"), (CX[2], y_of(24.7)), pt("pans", "r")])
flow([pt("pans", "l"), (0.35, y_of(24.7)), (0.35, y_of(21.7)), pt("dnext", "l")])
flow([pt("dnext", "l", 0.2), (0.15, y_of(21.7) + 0.2), (0.15, y_of(4.15)), (pt("hold", "l")[0], y_of(4.15))],
     "[다른 유물]", 1, 0.1, -1.2)
flow([(CX[0] + 0.6, y_of(21.7) - 0.32), (CX[0] + 0.6, y_of(25.7)), pt("jour", "l")], "[관람 종료]", 1, 0.1, 0.08)
flow([pt("jour", "b"), (CX[2], y_of(26.5)), pt("pj", "r")])
flow([pt("pj", "l"), pt("e", "r")])

plt.savefig("activity_final.png", dpi=150, bbox_inches="tight", facecolor="white")
print("ok")
