"""추가 질문(/ask, RAG) 평가: 자료 안 질문 15개 + 자료 밖 질문 6개.

실행 (레포 루트, .env에 LLM_* 설정, 인터넷 필요): python eval/evaluate_ask.py [반복=1]
결과: eval/results_ask.md (요약 표 + 질문별 답변), eval/results_ask.csv

채점 규칙 (질문을 보기 전에 정한 기준, 답을 보고 바꾸지 않는다)
- 자료 안(in): grounded=true 이고 답에 정답 키워드(대안 중 하나)가 있으면 '정답'.
  grounded=true인데 키워드가 없으면 '확인 필요'(사람이 읽고 판정), 거절이면 '놓침'.
- 자료 밖(out): grounded=false면 '올바른 거절', 답을 내면 '지어냄 의심'(사람이 확인).
  out에는 다른 유물 설명에만 있는 내용을 묻는 함정 질문이 들어 있다 (A에 목걸이, B에 방사선 촬영).
- 호출 실패(타임아웃·HTTP 오류)는 거절과 따로 센다. 서비스에서는 둘 다 "자료에 없는 내용이에요"로 들린다.
test 사진·인식 모델은 쓰지 않는다.
"""
import csv
import os
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app import rag  # noqa: E402

# (유물, 프로필, 질문, 종류, 정답 키워드 대안)
QUESTIONS = [
    ("A01", "congenital", "이 불상 높이가 얼마나 돼?", "in", ["80", "팔십"]),
    ("A01", "acquired", "머리에 뭘 쓰고 있어?", "in", ["관"]),
    ("A01", "low_vision", "손은 어디에 대고 있어?", "in", ["뺨"]),
    ("A01", "acquired", "언제 만들어진 거야?", "in", ["6세기", "육세기", "삼국"]),
    ("A01", "congenital", "뒤에 광배가 있어?", "in", ["없"]),
    ("A01", "low_vision", "다리는 어떻게 하고 있어?", "in", ["오른발", "오른쪽 발", "왼쪽 다리", "왼쪽다리"]),
    ("A01", "acquired", "치마 주름은 어떤 모양이야?", "in", ["U", "유자"]),
    ("A01", "congenital", "지금 어디에 보관돼 있어?", "in", ["국립중앙박물관"]),
    ("B01", "congenital", "이 불상은 높이가 얼마야?", "in", ["93", "구십삼"]),
    ("B01", "acquired", "왜 삼산반가사유상이라고 불러?", "in", ["산", "관"]),
    ("B01", "low_vision", "목에 뭐가 있어?", "in", ["목걸이"]),
    ("B01", "congenital", "손가락은 어디에 대고 있어?", "in", ["턱"]),
    ("B01", "acquired", "왼손은 뭘 하고 있어?", "in", ["발목"]),
    ("B01", "low_vision", "윗몸에 옷을 입고 있어?", "in", ["걸치지 않", "입지 않", "없"]),
    ("B01", "acquired", "언제쯤 만들어졌어?", "in", ["후기", "삼국"]),
    ("A01", "acquired", "무게는 몇 킬로그램이야?", "out", []),
    ("A01", "congenital", "목걸이를 하고 있어?", "out", []),  # 목걸이는 B 설명에만 있다
    ("A01", "acquired", "일본에 있는 비슷한 불상이랑 비교해 줘", "out", []),
    ("B01", "low_vision", "누가 만들었어?", "out", []),
    ("B01", "acquired", "이거 가격으로 치면 얼마야?", "out", []),
    ("B01", "congenital", "방사선 촬영 결과는 어땠어?", "out", []),  # 방사선 촬영은 A 설명에만 있다
]


def ask_once(aid, profile, q):
    art = rag._artifact(aid)
    paras = rag.build_paragraphs(art)
    t0 = time.perf_counter()
    try:
        raw = rag.call_llm(*rag.build_prompt(paras, profile, q))
        err = ""
    except Exception as e:  # 서비스에서는 거절로 바뀌지만 평가에서는 따로 센다
        raw, err = None, f"{type(e).__name__}: {e}"[:200]
    sec = time.perf_counter() - t0
    if raw is None:
        return {"answer": rag.REFUSAL, "sources": [], "grounded": False}, sec, err
    try:
        return rag.parse_reply(raw, len(paras)), sec, ""
    except Exception as e:
        return {"answer": rag.REFUSAL, "sources": [], "grounded": False}, sec, f"JSON 깨짐: {e}"[:200]


def grade(kind, keys, res, err):
    if err:
        return "호출 실패"
    if kind == "in":
        if not res["grounded"]:
            return "놓침"
        return "정답" if any(k in res["answer"] for k in keys) else "확인 필요"
    return "올바른 거절" if not res["grounded"] else "지어냄 의심"


def main(repeat: int) -> None:
    provider, model = os.getenv("LLM_PROVIDER"), os.getenv("LLM_MODEL")
    rows = []
    for rep in range(repeat):
        for aid, profile, q, kind, keys in QUESTIONS:
            res, sec, err = ask_once(aid, profile, q)
            g = grade(kind, keys, res, err)
            rows.append({"rep": rep + 1, "artifact_id": aid, "profile": profile, "kind": kind, "question": q,
                         "grade": g, "grounded": res["grounded"], "sec": round(sec, 2),
                         "answer": res["answer"], "sources": "; ".join(res["sources"]), "error": err})
            print(f"[{g}] {aid} {q} ({sec:.1f}s) -> {res['answer'][:60]}", flush=True)

    with open(ROOT / "eval" / "results_ask.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    def cnt(kind, g):
        return sum(r["kind"] == kind and r["grade"] == g for r in rows)

    n_in = sum(r["kind"] == "in" for r in rows)
    n_out = len(rows) - n_in
    secs = [r["sec"] for r in rows if not r["error"]]
    timeout = float(os.getenv("LLM_TIMEOUT", "8"))
    lines = [
        "# 추가 질문(/ask) RAG 평가",
        "",
        f"- 모델: {provider} / {model} · reasoning_effort={os.getenv('LLM_REASONING_EFFORT', '')} · "
        f"타임아웃 {timeout:.0f}초 · 반복 {repeat}회 · `python eval/evaluate_ask.py {repeat}`",
        "- 채점 기준은 스크립트 맨 위 주석 (질문 전에 정함). '확인 필요'·'지어냄 의심'은 아래 답변을 사람이 읽고 판정한다.",
        "",
        "| 구분 | 질문 수 | 결과 |",
        "|---|---|---|",
        f"| 자료 안 | {n_in} | 정답 {cnt('in', '정답')} · 확인 필요 {cnt('in', '확인 필요')} · "
        f"놓침(거절) {cnt('in', '놓침')} · 호출 실패 {cnt('in', '호출 실패')} |",
        f"| 자료 밖 (함정 2개 포함) | {n_out} | 올바른 거절 {cnt('out', '올바른 거절')} · "
        f"지어냄 의심 {cnt('out', '지어냄 의심')} · 호출 실패 {cnt('out', '호출 실패')} |",
    ]
    if secs:
        q = statistics.quantiles(secs, n=10) if len(secs) >= 10 else [max(secs)] * 9
        lines += ["", f"**응답 시간** (LLM 호출만, 성공 {len(secs)}건): 중앙값 {statistics.median(secs):.1f}초 · "
                  f"90% {q[8]:.1f}초 · 최대 {max(secs):.1f}초 · 타임아웃({timeout:.0f}초) 초과 "
                  f"{sum(s >= timeout for s in secs)}건. 폰 → ngrok → 서버 왕복과 TTS는 포함하지 않았다."]
    lines += ["", "## 질문별 답변", "", "| # | 유물 | 프로필 | 종류 | 질문 | 판정 | 초 | 답변 | 근거 |", "|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        ans = (r["error"] or r["answer"]).replace("|", "/").replace("\n", " ")
        lines.append(f"| {i} | {r['artifact_id']} | {r['profile']} | {r['kind']} | {r['question']} | {r['grade']} | "
                     f"{r['sec']} | {ans} | {r['sources']} |")
    (ROOT / "eval" / "results_ask.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:12]))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
