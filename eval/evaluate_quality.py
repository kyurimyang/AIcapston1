"""사진 품질 검사(밝기·선명도) 효과 평가. 기준값은 pick_quality.py가 test 없이 정했고, 여기서는 결과만 본다.

실행 (레포 루트): python eval/evaluate_quality.py   (CPU 약 10~15분)
결과: eval/results_quality.md

- 모델: 시연과 같다 (STAGE ②, 다중 크롭, thresholds_stage2_crop.json).
- test A/B 89장 + none 14장 원본과, 같은 사진에 합성 저조도·흐림(stress.py)을 가한 것을 품질 검사 끔/켬으로 비교한다.
- 품질 검사에 걸리면 status는 reject(재촬영 안내)다. '정답인데 막힘' = 1위는 정답이었는데 품질 검사로 재촬영이 된 장수.
- 참고: 합성 검증셋(synth_val, synth_val_cut) 양성의 품질 검사 통과율 (test 미사용).
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from app import recognize  # noqa: E402
from app.recognize import CROP_SCALES, ROOT, center_crop, embed, judge, load_image, quality_issue, rank_embeddings  # noqa: E402
from stress import STRESS  # noqa: E402

LABEL_TO_ID = {"A": "A01", "B": "B01"}
OUT = ROOT / "eval" / "results_quality.md"


def main() -> None:
    index, ids, T, M = recognize._stage()
    G = index.reconstruct_n(0, index.ntotal)
    ckpt = recognize._ckpt()
    test_dir = ROOT / "data" / "test"
    with open(test_dir / "test_images.csv", encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["label"] in ("A", "B", "none")]

    conds = {"원본": None, **STRESS}
    res = {}
    for name, fn in conds.items():
        acc = {g: dict(n=0, top1=0, ok=0, conf=0, reject=0, blocked_right=0, none_n=0, none_fp=0) for g in ("끔", "켬")}
        for r in rows:  # 한 장씩 (원본 해상도가 커서 한꺼번에 올리면 메모리가 모자람)
            im = load_image(test_dir / r["path"])
            if fn:
                im = fn(im)
            ranked = rank_embeddings(embed([center_crop(im, s) for s in CROP_SCALES], ckpt=ckpt), G, ids)
            st0 = judge(ranked, T, M)
            issue = quality_issue(im)
            for g in ("끔", "켬"):
                st = "reject" if (g == "켬" and issue) else st0
                a = acc[g]
                if r["label"] == "none":
                    a["none_n"] += 1
                    a["none_fp"] += st != "reject"
                    continue
                right = ranked[0][0] == LABEL_TO_ID[r["label"]]
                a["n"] += 1
                a["top1"] += right
                a["ok"] += st == "ok"
                a["conf"] += st == "ok" and not right
                a["reject"] += st == "reject"
                a["blocked_right"] += g == "켬" and bool(issue) and right
        res[name] = acc
        print(name, acc, flush=True)

    synth = []
    for d in ("synth_val", "synth_val_cut"):
        p = ROOT / "data" / d / "synth_val.csv"
        if not p.exists():
            continue
        with open(p, encoding="utf-8-sig", newline="") as f:
            pos = [r for r in csv.DictReader(f) if r["kind"] == "pos"]
        issues = [quality_issue(load_image(ROOT / "data" / d / r["path"])) for r in pos]
        synth.append((d, len(pos), sum(i is None for i in issues), sum(i == "dark" for i in issues),
                      sum(i == "blur" for i in issues)))

    pc = lambda x, n: f"{x / n:.1%}" if n else "-"  # noqa: E731
    L = [
        "# 사진 품질 검사(밝기·선명도) 효과",
        "",
        f"- 기준값: 밝기 p99 ≥ {recognize.QUALITY_T_BRIGHT}, 밝은 영역 선명도 ≥ {recognize.QUALITY_T_SHARP} "
        "(`eval/pick_quality.py`, gallery + val + none_val 원본으로만 정함. test 미사용)",
        f"- 모델: ② + 다중 크롭, T={T:.4f} · M={M:.4f}. 실행: `python eval/evaluate_quality.py`",
        "- 합성 조건(`eval/stress.py`)의 강도는 긴 변 768px(앱이 보내는 크기) 기준이다.",
        "",
        "| 조건 | 품질 검사 | Top-1 | ok | 확신 오답 | 재촬영(reject) | 정답인데 막힘 | none 오인식 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for name, acc in res.items():
        for g in ("끔", "켬"):
            a = acc[g]
            n = a["n"]
            L.append(f"| {name} | {g} | {pc(a['top1'], n)} | {pc(a['ok'], n)} | **{a['conf']}장 ({pc(a['conf'], n)})** | "
                     f"{pc(a['reject'], n)} | {a['blocked_right'] if g == '켬' else '-'} | {a['none_fp']}/{a['none_n']} |")
    L += ["", "## 합성 검증셋 양성의 통과율 (test 미사용, 참고)", "",
          "| 셋 | 양성 | 통과 | 어두움으로 걸림 | 흐림으로 걸림 |", "|---|---|---|---|---|"]
    for d, n, ok, dk, bl in synth:
        L.append(f"| {d} | {n} | {pc(ok, n)} | {dk} | {bl} |")
    L += ["", "## 해석 시 주의",
          "- 원본 test는 품질 검사에 하나도 걸리지 않아야 정상 사진에 해가 없다는 뜻이다 (위 표 '원본' 행).",
          "- 합성 조건에서는 '확신 오답'이 '재촬영'으로 바뀐다. 맞힐 수 있던 사진도 재촬영이 되는 비용('정답인데 막힘')이 있다.",
          "- 합성 검증셋은 불상을 작게 붙이고 흐림·밝기 변형을 일부러 넣은 사진이라 통과율이 낮게 나온다. "
          "불상이 아주 작게 찍히면 선명도 검사에 걸릴 수 있다는 한계로 읽는다.",
          "- 저조도·흐림은 합성이다. 실제 사유의 방에서 어둡게·흔들리게 찍은 사진으로 확인하지 않았다."]
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
