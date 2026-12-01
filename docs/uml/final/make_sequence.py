"""최종 기획(구현 학기) 시퀀스 다이어그램 -> sequence_final.png
실행: python make_sequence.py  (matplotlib, Noto Sans CJK 필요)
표기: 실선 화살표 = 호출, 점선 = 응답, 자기 호출 = 꺾인 화살표, 회색 상자 = alt / opt / loop 조각
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

fp = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
fm.fontManager.addfont(fp)
plt.rcParams["font.family"] = fm.FontProperties(fname=fp).get_name()

P = ["관람객", "모바일 웹\n(View · SpeechIO)", "ApiServer\n(FastAPI)", "CaptureGuide\n(+ObjectDetector)", "Recognizer\n(CLIP + FAISS)",
     "NarrationService", "ProfileService", "RagAnswerer", "JournalService", "LLMService", "TTSService"]
W = 2.05
x = {i: i * W for i in range(len(P))}
L, R = -1.15, x[len(P) - 1] + 1.15

M = [  # (from, to, text, kind)  kind: c 호출, r 응답, s 자기 호출
    ("g", "0. 시작 — 저장된 프로필 불러오기"),
    (0, 1, "앱 열기 (첫 방문이면 온보딩: 시각 경험 · 해설 길이)", "c"),
    (1, 2, "GET /profile(userId)", "c"),
    (2, 6, "getProfile(userId)", "c"),
    (6, 2, "UserProfile (시각 경험, 길이, 누적 선호)", "r"),
    (2, 1, "profile", "r"),
    ("g", "1. 촬영 가이드 · 자동 촬영"),
    ("frag", "loop", "흔들림이 멈추고 유물이 가운데 올 때까지 (약 0.5초마다)"),
    (1, 2, "POST /guide(frame)", "c"),
    (2, 3, "analyze(frame)", "c"),
    (3, 3, "detect(): 케이스 속 유물 개수 · 위치", "s"),
    (3, 2, "DetectionResult (count, positions, centered)", "r"),
    (2, 1, "안내 문장", "r"),
    (1, 0, "음성 · 진동: \"앞에 2점 있어요, 왼쪽과 오른쪽\" · 가운데로 유도", "r"),
    ("end",),
    (1, 1, "isStable() → 자동 촬영", "s"),
    ("g", "2. 유물 인식"),
    (1, 2, "POST /recognize(768px JPEG)", "c"),
    (2, 2, "QualityChecker.check(): 어둡거나 흐리면 RETAKE", "s"),
    (2, 4, "recognize(image)", "c"),
    (4, 4, "임베딩(원본 + 중앙 크롭) → FAISS 검색 → max_proto 집계", "s"),
    (4, 4, "judge(T, M) → OK / CATEGORY / RETAKE", "s"),
    (4, 2, "RecognitionResult", "r"),
    ("frag", "alt", "OK — 정확한 유물"),
    (2, 1, "artifactId, name → 해설로", "r"),
    ("else", "CATEGORY — 1·2위가 비슷함"),
    (2, 1, "\"반가사유상 종류로 보여요\" + 한 걸음 다가가 다시 찍기 안내", "r"),
    ("else", "RETAKE — 점수 미달 · 품질 불량"),
    (2, 1, "몸 동작으로 재촬영 안내 → 1단계로", "r"),
    ("end",),
    ("g", "3. 맞춤 해설 (OK일 때) — 하이브리드"),
    (1, 2, "GET /narration(artifactId, userId)", "c"),
    (2, 5, "getNarration(artifact, profile)", "c"),
    ("frag", "alt", "검수된 해설이 있음 (프로필 × 길이)"),
    (5, 5, "findReviewed() / 캐시 조회", "s"),
    ("else", "검수 해설 없음 (새로 등록한 유물 등)"),
    (5, 6, "toPromptConditions(profile)", "c"),
    (6, 5, "묘사 조건 (예: 색 대신 크기, 짧게)", "r"),
    (5, 9, "generate(근거 문단 + 묘사 조건)", "c"),
    (9, 5, "해설 + 근거 문단 번호", "r"),
    (5, 5, "근거 검증 → 캐시 저장, status = DRAFT (학예사 검수 대기)", "s"),
    ("else", "근거 부족 · 생성 실패 · 네트워크 불안정"),
    (5, 5, "fallback(): 저장된 기본 해설", "s"),
    ("end",),
    (5, 10, "synthesize(text, rate)", "c"),
    (10, 5, "audio", "r"),
    (5, 2, "Narration + audio", "r"),
    (2, 8, "record(visit, artifact)", "c"),
    (2, 1, "해설", "r"),
    (1, 0, "음성 재생 (저시력: 얼굴 · 손 부분 확대 화면 함께)", "r"),
    ("g", "4. 피드백 → 프로필 보정"),
    ("frag", "opt", "'더 짧게' · '어려워요' · '색 말고 크기로' 등을 누르거나 말하면"),
    (0, 1, "피드백", "c"),
    (1, 2, "POST /feedback(FeedbackEvent)", "c"),
    (2, 6, "applyFeedback(e)", "c"),
    (6, 6, "UserProfile.adjust(): 다음 해설부터 반영", "s"),
    (6, 2, "갱신된 profile", "r"),
    ("end",),
    ("g", "5. 추가 질문"),
    ("frag", "opt", "궁금한 점을 물으면"),
    (0, 1, "음성 질문 (STT) 또는 입력", "c"),
    (1, 2, "POST /ask(artifactId, question)", "c"),
    (2, 7, "answer(artifact, profile, question)", "c"),
    (7, 9, "complete(근거 문단 + 질문)", "c"),
    (9, 7, "답변 + 근거 문단 번호", "r"),
    (7, 7, "verifyGrounded(): 근거 없으면 \"자료에 없는 내용이에요\"", "s"),
    (7, 2, "QAEntry (answer, sources, grounded)", "r"),
    (2, 8, "record(visit, QAEntry)", "c"),
    (2, 1, "답변", "r"),
    (1, 0, "답변 음성 재생 · 이해됐어요 / 어려워요", "r"),
    ("end",),
    ("g", "6. 관람 후 오디오 일지"),
    (0, 1, "\"오늘 본 유물 들려줘\"", "c"),
    (1, 2, "GET /journal(visitId)", "c"),
    (2, 8, "buildJournal(visit)", "c"),
    (8, 2, "본 유물 · 질문과 답 요약", "r"),
    (2, 10, "synthesize(text)", "c"),
    (10, 2, "audio", "r"),
    (2, 1, "일지", "r"),
    (1, 0, "일지 음성 재생", "r"),
]

dy = 0.6
H = sum(dy if len(m) == 4 and m[3] != "s" else dy * 1.1 if len(m) == 4 else 0.8 for m in M) + 3
fig, ax = plt.subplots(figsize=(24, H * 0.6))
ax.set_xlim(L - 0.1, R + 0.1); ax.set_ylim(-H, 1.3); ax.axis("off")
ax.text((L + R) / 2, 1.25, "유담 (YU:DAM) 시퀀스 다이어그램 — 최종 기획 (구현 학기)", ha="center", fontsize=17, fontweight="bold")
for i, p in enumerate(P):
    ax.add_patch(plt.Rectangle((x[i] - 0.95, 0.1), 1.9, 0.9, fc="#E8F1F0" if i == 1 else "#FFF8E6" if i < 9 else "#F1F1F1", ec="#333", lw=1.2))
    ax.text(x[i], 0.55, p, ha="center", va="center", fontsize=11.5)

y, n, stack = -0.45, 0, []
for m in M:
    if m[0] == "g":
        y -= 0.2
        ax.add_patch(plt.Rectangle((L, y - 0.06), R - L, 0.36, fc="#E8F1F0", ec="none", zorder=0))
        ax.text(L + 0.1, y + 0.12, m[1], fontsize=12.5, fontweight="bold", color="#0f5c5c", va="center")
        y -= 0.5; continue
    if m[0] == "frag":
        d = len(stack)
        stack.append((y + 0.15, m[1], d))
        lab = ax.text(L + 0.25 + d * 0.15, y + 0.02, f" {m[1]} ", fontsize=11, fontweight="bold", va="center",
                      bbox=dict(boxstyle="square,pad=0.2", fc="#f4f4f4", ec="#555"))
        ax.text(L + 1.0 + d * 0.15, y + 0.02, f"[{m[2]}]", fontsize=10.5, color="#333", va="center")
        y -= 0.7; continue
    if m[0] == "else":
        d = len(stack) - 1
        ax.plot([L + 0.15 + d * 0.15, R - 0.15 - d * 0.15], [y + 0.2, y + 0.2], color="#555", lw=1, ls="--")
        ax.text(L + 0.3 + d * 0.15, y + 0.0, f"[{m[1]}]", fontsize=10.5, color="#333", va="center")
        y -= 0.6; continue
    if m[0] == "end":
        top, kind, d = stack.pop()
        ax.add_patch(plt.Rectangle((L + 0.15 + d * 0.15, y + 0.1), (R - L) - 0.3 - d * 0.3, top - y - 0.1,
                                   fc="none", ec="#555", lw=1.1, zorder=1))
        y -= 0.25; continue
    a, b, t, k = m; n += 1
    if k == "s":
        ax.annotate("", xy=(x[a] + 0.05, y - 0.22), xytext=(x[a] + 0.05, y + 0.05),
                    arrowprops=dict(arrowstyle="-|>", connectionstyle="bar,fraction=-0.9", color="#333", lw=1))
        ax.text(x[a] + 0.42, y - 0.08, f"{n}. {t}", fontsize=10.5, va="center")
        y -= dy * 1.1
    else:
        ax.annotate("", xy=(x[b], y), xytext=(x[a], y),
                    arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.1, ls="--" if k == "r" else "-"))
        tx = (x[a] + x[b]) / 2 if abs(b - a) > 1 else min(x[a], x[b]) + 0.05
        ax.text(tx, y + 0.1, f"{n}. {t}", ha="center" if abs(b - a) > 1 else "left", fontsize=10.5)
        y -= dy
for i in range(len(P)):
    ax.plot([x[i], x[i]], [0.1, y - 0.2], color="#999", lw=1, ls=(0, (4, 3)), zorder=0)
ax.set_ylim(y - 0.4, 1.5)
plt.savefig("sequence_final.png", dpi=150, bbox_inches="tight", facecolor="white")
print("ok", n)
