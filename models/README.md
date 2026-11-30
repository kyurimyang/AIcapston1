# models/

git에 올리지 않는다 (이 README와 `.gitkeep`만 예외). 백엔드를 다른 컴퓨터에서 돌리려면 팀 공유 드라이브에서 받는다.

## 다른 컴퓨터에서 백엔드 돌리기

### 1. 파일 받기

공유 드라이브의 `yudam_backend_files.zip`(약 520MB)을 **레포 폴더(최상위)에 풀면** 아래 경로에 놓인다.

| 파일 | 크기 | 없으면 |
|---|---|---|
| `models/ckpt_stage2.pt` | 약 570MB | CLIP 사전학습 가중치를 내려받아 파인튜닝 전 모델로 돌아간다. 인덱스와 맞지 않아 결과가 틀어진다 |
| `models/index_stage2.faiss`, `models/index_stage2_ids.json` | 약 300KB | 서버는 뜨지만 `/recognize`가 실패한다 (`/health`에 원인 표시) |
| `models/thresholds_stage2_crop.json` | 작음 | 원본 1장 기준 `thresholds_stage2.json`을 찾는다. 다중 크롭은 점수가 높게 나와 판정이 어긋난다 |
| `data/artifacts.db` | 약 130KB | `/recognize`가 유물 이름을 못 찾아 실패하고, 질문 답변(`/ask`) 근거가 없다 |

- 해설은 git에 있는 `backend/scripts/narrations.json`에서 읽는다 (따로 받을 것 없음).
- `data/gallery`·`train`·`test`와 ③④ 파일(`*_stage3*`, `*_stage4*`), `ckpt_stage2_rerun.pt`는 실행에 필요 없다.

### 2. `.env` 만들기

`.env.example`을 `.env`로 복사하고 `LLM_PROVIDER`, `LLM_API_KEY`, `LLM_MODEL`을 채운다 (`LLM_REASONING_EFFORT`는 OpenAI 추론 모델일 때만). 없으면 `/ask`만 제대로 답하지 못한다. 키는 zip에 들어 있지 않다. **커밋하거나 공개된 곳에 올리지 않는다.**

`STAGE`는 기본 2다. 바꾸면 다른 모델이 돌아간다.

### 3. 실행 (Windows PowerShell, 레포 폴더에서 한 줄씩)

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

macOS·Linux는 `.venv\Scripts\python.exe` 대신 `.venv/bin/python`을 쓴다.

### 4. 확인

http://localhost:8000/health 에서 `"ok": true`, `"vectors": 147`, `"ckpt": true`가 나오면 정상이다.

- 시작할 때 `No pretrained weights loaded ... initialized randomly` 경고가 나온다. 바로 뒤에 `ckpt_stage2.pt`의 가중치를 덮어쓰므로 `"ckpt": true`면 문제없다.
- `ckpt_stage2.pt`가 있으면 첫 실행에 CLIP 가중치를 인터넷에서 받지 않는다.

## 같은 평가 결과가 나오는지 확인 (선택)

test 사진(`data/test/`)까지 받은 경우에만 할 수 있다.

```
python eval/evaluate_multicrop.py 2
```

② 다중 크롭 결과가 `eval/results_stage_comparison.md`의 값과 같아야 한다.

## 인덱스를 다시 만들기

`data/gallery/`가 있으면 `python backend/scripts/build_index.py 2`로 만든다.
