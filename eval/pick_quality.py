"""사진 품질 검사 기준값(밝기·선명도)을 정한다. data/test는 읽지 않는다.

실행 (레포 루트): python eval/pick_quality.py
출력된 값을 backend/app/recognize.py의 QUALITY_T_BRIGHT / QUALITY_T_SHARP에 적는다.

규칙 (값을 보기 전에 정함)
- 대상: gallery + val + none_val 원본 사진 (정상적으로 찍힌 사진이라고 본다)
- 밝기 기준 = 0.9 × (대상 사진 밝기 p99의 최솟값)  -> 정상 사진은 하나도 밝기로 걸리지 않게
- 선명도 기준 = 대상 사진 선명도의 1퍼센타일      -> 정상 사진의 약 1%만 선명도로 걸리게
- 참고로 같은 사진을 합성으로 어둡게·흐리게 만든 뒤 통과율을 출력한다 (기준을 정하는 데는 쓰지 않는다).
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from app.recognize import ROOT, load_image, quality  # noqa: E402
from stress import STRESS  # noqa: E402

EXT = {".jpg", ".jpeg", ".png"}


def dev_paths() -> list[Path]:
    return sorted(p for s in ("gallery", "val", "none_val") for p in (ROOT / "data" / s).rglob("*")
                  if p.is_file() and p.suffix.lower() in EXT)


def main() -> None:
    paths = dev_paths()
    F, Fs = [], {k: [] for k in STRESS}
    for p in paths:
        im = load_image(p)
        F.append(quality(im))
        for k, f in STRESS.items():
            Fs[k].append(quality(f(im)))
    F = np.array(F)
    tb = round(0.9 * float(F[:, 0].min()), 1)
    ts = round(float(np.percentile(F[:, 1], 1)), 1)
    passes = lambda arr: np.mean([b >= tb and s >= ts for b, s in arr])  # noqa: E731
    print(f"대상 {len(paths)}장 (gallery + val + none_val)")
    print(f"QUALITY_T_BRIGHT = {tb}\nQUALITY_T_SHARP = {ts}")
    print(f"원본 통과율 {passes(F):.1%}")
    for k, v in Fs.items():
        print(f"  합성 {k:<9} 통과율 {passes(v):.1%}")


if __name__ == "__main__":
    main()
