"""「유물 인식·맞춤 해설 듣기」 유스케이스 시퀀스 다이어그램 3단계 (강의노트 8장 70~72쪽 구성)
  seq_1_scenario.png  시나리오 — 관람객 ↔ 유담 시스템
  seq_2_analysis.png  분석 단계 — boundary / control / entity 객체
  seq_3_design.png    설계 단계 — 설계 클래스와 타입이 있는 메서드
실행: python make_sequences.py
"""
from seqlib import draw

UC = "유물 인식·맞춤 해설 듣기 유스케이스"

# ---------------- 1. 시나리오 ----------------
P1 = [("관람객", "actor"), ("유담 시스템", "object")]
S1 = [
    ("c", 0, 1, "앱을 열고 유물 쪽으로 폰을 든다"),
    ("r", 1, 0, "저장된 프로필(시각 경험·해설 길이)을 불러온다"),
    ("frag", "loop", "유물이 가운데 오고 흔들림이 멈출 때까지"),
    ("s", 1, "케이스 속 유물 위치·개수를 확인"),
    ("r", 1, 0, "음성·진동 안내 (\"앞에 2점 있어요, 왼쪽과 오른쪽\")"),
    ("c", 0, 1, "안내에 따라 폰을 움직인다"),
    ("end",),
    ("s", 1, "자동 촬영 후 유물 인식"),
    ("frag", "alt", "정확한 유물로 인식"),
    ("s", 1, "시각 경험에 맞는 해설 준비"),
    ("r", 1, 0, "유물 이름 + 맞춤 해설을 음성으로 출력"),
    ("else", "종류만 확인됨 (닮은 유물과 비슷함)"),
    ("r", 1, 0, "\"반가사유상 종류로 보여요\" + 다가가서 다시 찍기 안내"),
    ("else", "인식 실패 (점수 미달·어둡거나 흐림)"),
    ("r", 1, 0, "몸 동작으로 재촬영 안내 출력"),
    ("end",),
]

# ---------------- 2. 분석 단계 ----------------
P2 = [("관람객", "actor"), ("촬영화면", "boundary"), ("촬영가이드관리", "control"), ("객체탐지모델", "boundary"),
      ("유물인식관리", "control"), ("유물정보", "entity"), ("해설관리", "control"), ("사용자프로필정보", "entity"),
      ("해설정보", "entity"), ("LLM서비스", "boundary"), ("TTS서비스", "boundary"), ("해설화면", "boundary")]
S2 = [
    ("c", 0, 1, "촬영시작()"),
    ("frag", "loop", "유물이 가운데 오고 흔들림이 멈출 때까지"),
    ("c", 1, 2, "촬영안내요청(프레임)"),
    ("c", 2, 3, "유물위치탐지(프레임)"),
    ("r", 3, 2, "위치목록"),
    ("r", 2, 1, "안내문장(개수, 위치)"),
    ("r", 1, 0, "안내 음성·진동 출력"),
    ("end",),
    ("c", 1, 4, "유물인식요청(이미지)"),
    ("s", 4, "이미지품질확인(이미지) : boolean"),
    ("c", 4, 5, "유사유물검색(이미지)"),
    ("r", 5, 4, "후보유물목록"),
    ("s", 4, "인식판정(후보유물목록) : 인식결과"),
    ("r", 4, 1, "인식결과(상태, 유물ID)"),
    ("frag", "alt", "인식결과 = 정확한 유물"),
    ("c", 1, 6, "해설요청(유물ID, 사용자ID)"),
    ("c", 6, 7, "프로필조회(사용자ID)"),
    ("r", 7, 6, "시각경험, 해설길이, 누적선호"),
    ("c", 6, 8, "검수해설조회(유물ID, 시각경험, 해설길이)"),
    ("r", 8, 6, "해설 (없으면 null)"),
    ("frag", "opt", "검수된 해설이 없음"),
    ("c", 6, 5, "근거문단조회(유물ID)"),
    ("r", 5, 6, "근거문단"),
    ("c", 6, 9, "해설생성(근거문단, 묘사조건)"),
    ("r", 9, 6, "해설, 근거번호"),
    ("c", 6, 8, "해설저장(해설, 상태=검수전)"),
    ("end",),
    ("c", 6, 10, "음성변환(해설, 속도)"),
    ("r", 10, 6, "음성"),
    ("r", 6, 1, "해설, 음성"),
    ("new", 1, 11, "생성(해설, 음성)"),
    ("r", 11, 0, "해설 음성 재생 (저시력: 부분 확대 화면)"),
    ("else", "종류 수준 또는 인식 실패"),
    ("r", 1, 0, "재촬영 안내 음성·진동 출력"),
    ("end",),
]

# ---------------- 3. 설계 단계 ----------------
P3 = [("관람객", "actor"), ("CaptureView", "object"), ("CaptureGuideService", "object"), ("ObjectDetector", "object"),
      ("ClipFaissRecognizer", "object"), ("FaissVectorIndex", "object"), ("HybridNarrationProvider", "object"),
      ("ProfileRepository", "object"), ("NarrationRepository", "object"), ("LlmNarrationGenerator", "object"),
      ("TtsSynthesizer", "object"), ("NarrationView", "object")]
S3 = [
    ("c", 0, 1, "startCapture() : void"),
    ("frag", "loop", "not guide.stable"),
    ("c", 1, 2, "guide(frame: Image) : GuideResult"),
    ("c", 2, 3, "detect(frame: Image) : List[Box]"),
    ("r", 3, 2, "boxes"),
    ("r", 2, 1, "GuideResult(count, positions, stable)"),
    ("s", 1, "announce(text: str, vibrate: Pattern) : void"),
    ("end",),
    ("c", 1, 4, "recognize(image: Image) : RecognitionResult"),
    ("s", 4, "checkQuality(image: Image) : Quality"),
    ("s", 4, "encode(crops: List[Image]) : ndarray"),
    ("c", 4, 5, "search(vectors: ndarray, k: int) : List[Candidate]"),
    ("r", 5, 4, "candidates"),
    ("s", 4, "aggregate(candidates, agg=\"max_proto\") : List[Score]"),
    ("s", 4, "judge(scores, T: float, M: float) : Status"),
    ("r", 4, 1, "RecognitionResult(status, artifactId, score)"),
    ("frag", "alt", "result.status == OK"),
    ("c", 1, 6, "getNarration(artifactId: str, userId: str) : Narration"),
    ("c", 6, 7, "find(userId: str) : UserProfile"),
    ("r", 7, 6, "profile"),
    ("c", 6, 8, "findReviewed(artifactId, visionType, length) : Optional[Narration]"),
    ("r", 8, 6, "reviewed"),
    ("frag", "opt", "reviewed is None"),
    ("c", 6, 9, "generate(artifact: Artifact, profile: UserProfile) : Narration"),
    ("r", 9, 6, "narration"),
    ("c", 6, 8, "save(narration: Narration, status=DRAFT) : void"),
    ("end",),
    ("c", 6, 10, "synthesize(text: str, rate: float) : bytes"),
    ("r", 10, 6, "audio"),
    ("r", 6, 1, "Narration(text, audio)"),
    ("new", 1, 11, "NarrationView(narration: Narration)"),
    ("s", 11, "play() : void"),
    ("else", "result.status in (CATEGORY, RETAKE)"),
    ("s", 1, "announceRetake(message: str) : void"),
    ("end",),
]

if __name__ == "__main__":
    print(draw(P1, S1, f"시퀀스 다이어그램 — {UC}_시나리오", "seq_1_scenario.png", gap=6.5, width=14, right_pad=4.2))
    print(draw(P2, S2, f"시퀀스 다이어그램 — {UC}_분석단계", "seq_2_analysis.png", gap=2.15, right_pad=2.6))
    print(draw(P3, S3, f"시퀀스 다이어그램 — {UC}_설계단계", "seq_3_design.png", gap=3.05, right_pad=3.2))
