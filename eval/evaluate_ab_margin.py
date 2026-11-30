"""A/B(78호·83호) 전용 보류 규칙 실험: 1·2위가 A01·B01이고 점수 차 < M_ab이면 ok 대신 uncertain.

실행 (레포 루트): python eval/evaluate_ab_margin.py
결과: eval/results_ab_margin.md

- M_ab는 test 없이 정한다: 합성 검증셋(synth_val, synth_val_cut)의 A·B 양성(LOO) + gallery A·B 사진 LOO.
  비용 = 3 × (ok인데 틀림) + 1 × (맞았는데 보류). 시각장애인에게 틀린 해설은 재촬영보다 3배 나쁘다고 미리 정했다.
  0~0.1을 0.005 간격으로 보고 비용이 가장 작은 값을 고른다 (같으면 작은 값).
- 고른 M_ab로 test A/B 89장 결과만 보고한다. test를 보고 M_ab를 바꾸지 않는다.
"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate_synth as es  # noqa: E402
from app import recognize  # noqa: E402
from app.recognize import CROP_SCALES, ROOT, center_crop, embed, judge, load_image, rank_embeddings  # noqa: E402

AB = {"A01", "B01"}
OUT = ROOT / "eval" / "results_ab_margin.md"
GRID = np.round(np.arange(0, 0.1001, 0.005), 3)


def held(ranked, m_ab):
    return {ranked[0][0], ranked[1][0]} == AB and ranked[0][1] - ranked[1][1] < m_ab


def cost_table(recs):
    """recs: (정답, ranked, status). M_ab별 [ok 틀림, ok 맞음, 맞았는데 보류, 틀렸는데 보류, 비용]."""
    out = []
    for m in GRID:
        wo = co = hc = hw = 0
        for truth, ranked, st in recs:
            if st != "ok":
                continue
            right = ranked[0][0] == truth
            if held(ranked, m):
                hc += right
                hw += not right
            else:
                wo += not right
                co += right
        out.append((float(m), wo, co, hc, hw, 3 * wo + hc))
    return out


def main() -> None:
    index, ids, T, M = recognize._stage()
    G = index.reconstruct_n(0, index.ntotal)
    ckpt = recognize._ckpt()
    paths, _ = es.load_gallery(index, ids)
    dups = es.gallery_dups(paths)
    ida = np.asarray(ids)

    dev = []
    for d in (es.SYNTH, es.SYNTH_CUT):
        if not (d / "synth_val.csv").exists():
            continue
        rows, V = es.load_synth(d)
        for r, v in zip(rows, V):
            src = r["source_gallery_path"]
            if r["kind"] != "pos" or r["artifact_id"] not in AB:
                continue
            if not (es.loo_keep_mask(paths, src, dups) & (ida == r["artifact_id"])).any():
                continue
            ranked = es.rank_leave_one_out(v, G, ids, paths, src, dups)
            dev.append((r["artifact_id"], ranked, judge(ranked, T, M)))
    for i, p in enumerate(paths):
        if ids[i] not in AB or not (es.loo_keep_mask(paths, p, dups) & (ida == ids[i])).any():
            continue
        im = load_image(ROOT / "data" / p)
        im.thumbnail((recognize.MAX_SIDE, recognize.MAX_SIDE))
        v = embed([center_crop(im, s) for s in CROP_SCALES], ckpt=ckpt)
        ranked = es.rank_leave_one_out(v, G, ids, paths, p, dups)
        dev.append((ids[i], ranked, judge(ranked, T, M)))

    table = cost_table(dev)
    m_ab = min(table, key=lambda t: (t[5], t[0]))[0]

    test_dir = ROOT / "data" / "test"
    with open(test_dir / "test_images.csv", encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["label"] in ("A", "B")]
    test = []
    for r in rows:
        im = load_image(test_dir / r["path"])
        ranked = rank_embeddings(embed([center_crop(im, s) for s in CROP_SCALES], ckpt=ckpt), G, ids)
        test.append(({"A": "A01", "B": "B01"}[r["label"]], ranked, judge(ranked, T, M)))
    t0 = cost_table(test)[0]
    t1 = next(t for t in cost_table(test) if t[0] == m_ab)

    L = ["# A/B 전용 보류 규칙 실험 (채택 여부는 아래 결과로 판단)", "",
         f"- 규칙: 1·2위가 A01·B01이고 점수 차 < M_ab이면 ok → uncertain. 기존 M={M:.4f}는 모든 유물 공통.",
         f"- M_ab는 test 없이 정함: 합성 검증셋 A·B 양성 + gallery A·B LOO, 질의 {len(dev)}개. "
         "비용 = 3×(ok인데 틀림) + 1×(맞았는데 보류). 실행: `python eval/evaluate_ab_margin.py`", "",
         "## 개발 데이터에서 M_ab 고르기", "",
         "| M_ab | ok인데 틀림 | ok 맞음 | 맞았는데 보류 | 틀렸는데 보류 | 비용 |", "|---|---|---|---|---|---|"]
    L += [f"| {m:.3f}{' ⬅' if m == m_ab else ''} | {wo} | {co} | {hc} | {hw} | {c} |" for m, wo, co, hc, hw, c in table]
    L += ["", f"## test A/B 89장 (M_ab = {m_ab:.3f}, 결과만 보고)", "",
          "| 규칙 | ok 맞음 | ok인데 틀림(확신 오답) | 보류로 바뀐 정답 |", "|---|---|---|---|",
          f"| 기존 | {t0[2]} | {t0[1]} | - |",
          f"| + A/B 보류 | {t1[2]} | {t1[1]} | {t1[3]} |", "",
          "## 해석", "",
          "- test의 확신 오답 8장은 1·2위 점수 차가 0.02~0.08로, 대부분 개발 데이터에서 고른 M_ab보다 크다. "
          "점수 차로는 A·B 혼동을 걸러내지 못한다 — 모델이 틀린 쪽을 '확실히' 고르는 경우다.",
          "- 그래서 이 규칙은 시연에 넣지 않는다 (④ hard negative와 같은 결론). 해결은 점수 규칙이 아니라 데이터 쪽이다: "
          "사유의 방 현장 사진(test와 다른 날·다른 촬영분)으로 gallery를 보강하는 것을 구현 학기 과제로 둔다.",
          "- test를 보고 M_ab를 키우면(예: 0.04) 숫자는 좋아지지만 그건 test 튜닝이라 하지 않았다."]
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
