"""클래스 다이어그램 2단계 (강의노트 8장 68~69쪽 구성)
  class_1_analysis.png  분석 단계 — 최종 기획 전체를 «boundary» / «control» / «entity» 로
  class_2_design.png    설계 단계 — 「유물 인식·맞춤 해설 듣기」 설계 클래스 (interface + 구현, 타입 있는 메서드)
실행: python make_classes.py  (Graphviz dot 필요)
"""
from umlclass import label as C, render

# =============== 1. 분석 단계 ===============
B, CT, E = "boundary", "control", "entity"
screens = [
    ("온보딩화면", C("온보딩화면", B, [], ["+시각경험선택()", "+해설길이선택()", "+프로필저장요청()"])),
    ("촬영화면", C("촬영화면", B, [], ["+촬영시작()", "+안내출력(안내문장)", "+재촬영안내출력(안내문)"])),
    ("해설화면", C("해설화면", B, [], ["+해설재생()", "+속도조절(속도)", "+부분확대표시(부위)", "+피드백전송(피드백유형)"])),
    ("질문화면", C("질문화면", B, [], ["+음성질문()", "+답변출력(답변, 근거)", "+이해여부전송(이해됨/어려움)"])),
    ("관람일지화면", C("관람일지화면", B, [], ["+관람목록표시()", "+일지재생(관람ID)"])),
    ("해설검수화면", C("해설검수화면", B, ["(학예사용)"], ["+검수대기목록표시()", "+승인(해설ID)", "+수정(해설ID, 문장)"])),
]
controls = [
    ("프로필관리", C("프로필관리", CT, [], ["+프로필조회(사용자ID) : 사용자프로필", "+프로필저장(사용자ID, 시각경험, 해설길이)",
                                        "+피드백반영(사용자ID, 피드백) : void", "+묘사조건생성(프로필) : 묘사조건"])),
    ("촬영가이드관리", C("촬영가이드관리", CT, [], ["+촬영안내요청(프레임) : 안내문장", "+안정판정(프레임목록) : boolean"])),
    ("유물인식관리", C("유물인식관리", CT, [], ["+유물인식요청(이미지) : 인식결과", "+이미지품질확인(이미지) : boolean",
                                          "+인식판정(후보유물목록) : 인식결과"])),
    ("해설관리", C("해설관리", CT, [], ["+해설요청(유물ID, 사용자ID) : 해설", "+해설생성(유물ID, 묘사조건) : 해설",
                                    "+기본해설대체(유물ID) : 해설"])),
    ("질의응답관리", C("질의응답관리", CT, [], ["+질문처리(유물ID, 사용자ID, 질문) : 답변", "+근거검증(답변, 근거) : boolean"])),
    ("관람기록관리", C("관람기록관리", CT, [], ["+관람기록(사용자ID, 유물ID)", "+질의응답기록(관람ID, 질의응답)", "+일지생성(관람ID) : 일지"])),
    ("해설검수관리", C("해설검수관리", CT, [], ["+검수대기목록조회(박물관ID) : 해설목록", "+해설승인(해설ID)", "+해설수정(해설ID, 문장)"])),
    ("유물등록관리", C("유물등록관리", CT, [], ["+유물등록(유물정보, 이미지목록) : 유물ID", "+전시실매핑(유물ID, 전시실ID)"])),
]
entities = [
    ("사용자프로필정보", C("사용자프로필정보", E, ["-사용자ID", "-시각경험 (선천 전맹 / 후천 전맹 / 저시력)", "-해설길이 (짧게 / 자세히)",
                                              "-재생속도", "-누적선호 (예: 색 대신 크기)"], ["+조회(사용자ID)", "+갱신(프로필)"])),
    ("피드백정보", C("피드백정보", E, ["-사용자ID", "-유물ID", "-피드백유형 (더 짧게 / 어려워요 …)", "-일시"], ["+저장(피드백)"])),
    ("유물정보", C("유물정보", E, ["-유물ID", "-명칭", "-시대", "-재질", "-크기", "-설명", "-종류 (예: 반가사유상)", "-라이선스"],
                  ["+유사유물검색(이미지) : 후보유물목록", "+근거문단조회(유물ID) : 근거문단", "+등록(유물정보)"])),
    ("유물이미지정보", C("유물이미지정보", E, ["-유물ID", "-경로", "-출처", "-용도 (기준 / 학습 / 검증)"], ["+등록(이미지)"])),
    ("전시실정보", C("전시실정보", E, ["-전시실ID", "-박물관명", "-전시실명 (예: 사유의 방)"], ["+유물목록조회(전시실ID)"])),
    ("해설정보", C("해설정보", E, ["-해설ID", "-유물ID", "-시각경험", "-해설길이", "-문장", "-생성방식 (사전 / 실시간)",
                                "-검수상태 (검수전 / 검수완료)", "-근거"],
                  ["+검수해설조회(유물ID, 시각경험, 해설길이) : 해설", "+해설저장(해설, 검수상태)", "+검수대기목록조회(박물관ID)"])),
    ("관람기록정보", C("관람기록정보", E, ["-관람ID", "-사용자ID", "-일시", "-본유물목록"], ["+기록추가(유물ID)", "+조회(관람ID)"])),
    ("질의응답정보", C("질의응답정보", E, ["-관람ID", "-유물ID", "-질문", "-답변", "-근거", "-근거여부"], ["+저장(질의응답)"])),
]
externals = [
    ("객체탐지모델", C("객체탐지모델", B, ["(사전학습)"], ["+유물위치탐지(프레임) : 위치목록"])),
    ("LLM서비스", C("LLM서비스", B, [], ["+해설생성(근거문단, 묘사조건) : 해설", "+답변생성(근거문단, 질문) : 답변", "+일지요약(관람기록) : 일지"])),
    ("TTS서비스", C("TTS서비스", B, [], ["+음성변환(문장, 속도) : 음성"])),
    ("공공유물데이터API", C("공공유물데이터API", B, ["(e뮤지엄 · 국가유산청 · 국중박)"], ["+유물정보조회(유물ID) : 유물정보"])),
]

A_EDGES = [
    # 화면 → 제어
    ("온보딩화면", "프로필관리", "dep"), ("촬영화면", "촬영가이드관리", "dep"), ("촬영화면", "유물인식관리", "dep"),
    ("촬영화면", "해설관리", "dep"), ("해설화면", "프로필관리", "dep", "피드백"), ("질문화면", "질의응답관리", "dep"),
    ("관람일지화면", "관람기록관리", "dep"), ("해설검수화면", "해설검수관리", "dep"),
    # 제어 → 엔티티 / 외부
    ("프로필관리", "사용자프로필정보", "dep"), ("프로필관리", "피드백정보", "dep"),
    ("촬영가이드관리", "객체탐지모델", "dep"),
    ("유물인식관리", "유물정보", "dep"),
    ("해설관리", "프로필관리", "dep", "묘사조건", "", "", "constraint=false"), ("해설관리", "해설정보", "dep"), ("해설관리", "유물정보", "dep", "근거"),
    ("해설관리", "LLM서비스", "dep"), ("해설관리", "TTS서비스", "dep"), ("해설관리", "관람기록관리", "dep", "기록", "", "", "constraint=false"),
    ("질의응답관리", "유물정보", "dep", "근거"), ("질의응답관리", "LLM서비스", "dep"), ("질의응답관리", "관람기록관리", "dep", "기록", "", "", "constraint=false"),
    ("관람기록관리", "관람기록정보", "dep"), ("관람기록관리", "질의응답정보", "dep"), ("관람기록관리", "LLM서비스", "dep"),
    ("관람기록관리", "TTS서비스", "dep"),
    ("해설검수관리", "해설정보", "dep"),
    ("유물등록관리", "유물정보", "dep"), ("유물등록관리", "유물이미지정보", "dep"), ("유물등록관리", "전시실정보", "dep"),
    ("유물등록관리", "공공유물데이터API", "dep"),
    # 엔티티 간 관계
    ("사용자프로필정보", "피드백정보", "comp", "누적", "1", "0..*"),
    ("유물정보", "유물이미지정보", "comp", "", "1", "1..*"),
    ("유물정보", "해설정보", "comp", "프로필 × 길이", "1", "0..*"),
    ("전시실정보", "유물정보", "agg", "전시", "1", "0..*"),
    ("관람기록정보", "질의응답정보", "comp", "", "1", "0..*"),
    ("관람기록정보", "유물정보", "assoc", "본 유물", "0..*", "1..*"),
]

render("class_1_analysis", "클래스 다이어그램의 활용 — 분석단계 (유담 최종 기획)",
       [("화면  «boundary»", screens, ""), ("제어  «control»", controls, ""),
        ("엔티티  «entity»", entities, ""), ("외부 시스템  «boundary»", externals, "")],
       A_EDGES, 'rankdir=TB, nodesep=0.35, ranksep=1.3, newrank=true, splines=true',
       ranks=[[n for n, _ in screens] + [n for n, _ in externals], [n for n, _ in controls], [n for n, _ in entities]])

# =============== 2. 설계 단계 ===============
I, K = "interface", "class"
client = [
    ("CaptureView", C("CaptureView", "view", ["-guide : CaptureGuide", "-recognizer : ArtifactRecognizer",
                                              "-narrations : NarrationProvider"],
                      ["+startCapture() : void", "-autoShoot() : Image", "+announce(text: str, vibrate: Pattern) : void",
                       "+announceRetake(message: str) : void"], kind="boundary")),
    ("NarrationView", C("NarrationView", "view", ["-narration : Narration", "-rate : float"],
                        ["+play() : void", "+setRate(rate: float) : void", "+showZoom(region: str) : void",
                         "+sendFeedback(type: FeedbackType) : void"], kind="boundary")),
]
server = [
    ("ICaptureGuide", C("CaptureGuide", I, [], ["+guide(frame: Image) : GuideResult"])),
    ("CaptureGuideService", C("CaptureGuideService", None, ["-detector : ObjectDetector", "-stableFrames : int"],
                              ["+guide(frame: Image) : GuideResult", "-isStable(frames: List[Image]) : bool",
                               "-describe(boxes: List[Box]) : str"], kind=K)),
    ("IObjectDetector", C("ObjectDetector", I, [], ["+detect(frame: Image) : List[Box]"])),
    ("PretrainedDetector", C("PretrainedDetector", None, ["-model : str"], ["+detect(frame: Image) : List[Box]"], kind=K)),
    ("IArtifactRecognizer", C("ArtifactRecognizer", I, [], ["+recognize(image: Image) : RecognitionResult"])),
    ("ClipFaissRecognizer", C("ClipFaissRecognizer", None,
                              ["-encoder : ImageEncoder", "-index : VectorIndex", "-agg : str = \"max_proto\"", "-T : float",
                               "-M : float"],
                              ["+recognize(image: Image) : RecognitionResult", "-checkQuality(image: Image) : Quality",
                               "-aggregate(c: List[Candidate], agg: str) : List[Score]",
                               "-judge(scores: List[Score], T: float, M: float) : Status"], kind=K)),
    ("IImageEncoder", C("ImageEncoder", I, [], ["+encode(images: List[Image]) : ndarray"])),
    ("ClipEncoder", C("ClipEncoder", None, ["-ckpt : str  (ViT-B/16 파인튜닝)"], ["+encode(images: List[Image]) : ndarray"], kind=K)),
    ("IVectorIndex", C("VectorIndex", I, [], ["+search(v: ndarray, k: int) : List[Candidate]", "+add(v: ndarray, artifactId: str) : void"])),
    ("FaissVectorIndex", C("FaissVectorIndex", None, ["-path : str"], ["+search(v: ndarray, k: int) : List[Candidate]",
                                                                     "+add(v: ndarray, artifactId: str) : void"], kind=K)),
    ("INarrationProvider", C("NarrationProvider", I, [], ["+getNarration(artifactId: str, userId: str) : Narration"])),
    ("HybridNarrationProvider", C("HybridNarrationProvider", None,
                                  ["-profiles : ProfileRepository", "-store : NarrationRepository",
                                   "-generator : NarrationGenerator", "-tts : SpeechSynthesizer"],
                                  ["+getNarration(artifactId: str, userId: str) : Narration",
                                   "-fallback(artifactId: str) : Narration"], kind=K)),
    ("IProfileRepository", C("ProfileRepository", I, [], ["+find(userId: str) : UserProfile", "+save(p: UserProfile) : void"])),
    ("SqlProfileRepository", C("SqlProfileRepository", None, ["-db : Connection"], ["+find(userId: str) : UserProfile",
                                                                                  "+save(p: UserProfile) : void"], kind=K)),
    ("INarrationRepository", C("NarrationRepository", I, [],
                               ["+findReviewed(artifactId: str, v: VisionType, l: Length) : Optional[Narration]",
                                "+save(n: Narration, status: NarrationStatus) : void"])),
    ("SqlNarrationRepository", C("SqlNarrationRepository", None, ["-db : Connection", "-cache : dict"],
                                 ["+findReviewed(artifactId: str, v: VisionType, l: Length) : Optional[Narration]",
                                  "+save(n: Narration, status: NarrationStatus) : void"], kind=K)),
    ("INarrationGenerator", C("NarrationGenerator", I, [], ["+generate(a: Artifact, p: UserProfile) : Narration"])),
    ("LlmNarrationGenerator", C("LlmNarrationGenerator", None, ["-client : LLMClient"],
                                ["+generate(a: Artifact, p: UserProfile) : Narration",
                                 "-buildPrompt(paras: List[str], cond: str) : str",
                                 "-verifyGrounded(text: str, n: int) : bool"], kind=K)),
    ("ISpeechSynthesizer", C("SpeechSynthesizer", I, [], ["+synthesize(text: str, rate: float) : bytes"])),
    ("TtsSynthesizer", C("TtsSynthesizer", None, ["-voice : str"], ["+synthesize(text: str, rate: float) : bytes"], kind=K)),
]
data = [
    ("GuideResult", C("GuideResult", "dataclass", ["+count : int", "+positions : List[str]", "+stable : bool"], [], kind="data")),
    ("RecognitionResult", C("RecognitionResult", "dataclass", ["+status : Status", "+artifactId : str", "+score : float",
                                                               "+message : str"], [], kind="data")),
    ("Narration", C("Narration", "dataclass", ["+artifactId : str", "+text : str", "+audio : bytes", "+status : NarrationStatus"], [],
                    kind="data")),
    ("UserProfile", C("UserProfile", "dataclass", ["+userId : str", "+visionType : VisionType", "+length : Length", "+rate : float",
                                                   "+preferences : List[str]"], [], kind="data")),
    ("Status", C("Status", "enumeration", ["OK", "CATEGORY", "RETAKE"], kind="enum")),
    ("NarrationStatus", C("NarrationStatus", "enumeration", ["DRAFT", "REVIEWED"], kind="enum")),
    ("VisionType", C("VisionType", "enumeration", ["CONGENITAL", "ACQUIRED", "LOW_VISION"], kind="enum")),
]
D_EDGES = [
    # 실현
    ("CaptureGuideService", "ICaptureGuide", "real"), ("PretrainedDetector", "IObjectDetector", "real"),
    ("ClipFaissRecognizer", "IArtifactRecognizer", "real"), ("ClipEncoder", "IImageEncoder", "real"),
    ("FaissVectorIndex", "IVectorIndex", "real"), ("HybridNarrationProvider", "INarrationProvider", "real"),
    ("SqlProfileRepository", "IProfileRepository", "real"), ("SqlNarrationRepository", "INarrationRepository", "real"),
    ("LlmNarrationGenerator", "INarrationGenerator", "real"), ("TtsSynthesizer", "ISpeechSynthesizer", "real"),
    # 사용 (인터페이스에 의존)
    ("CaptureView", "ICaptureGuide", "dep"), ("CaptureView", "IArtifactRecognizer", "dep"),
    ("CaptureView", "INarrationProvider", "dep"), ("CaptureView", "NarrationView", "dep", "«create»"),
    ("CaptureGuideService", "IObjectDetector", "nav", "", "", "1"),
    ("ClipFaissRecognizer", "IImageEncoder", "nav", "", "", "1"), ("ClipFaissRecognizer", "IVectorIndex", "nav", "", "", "1"),
    ("HybridNarrationProvider", "IProfileRepository", "nav", "", "", "1"),
    ("HybridNarrationProvider", "INarrationRepository", "nav", "", "", "1"),
    ("HybridNarrationProvider", "INarrationGenerator", "nav", "", "", "1"),
    ("HybridNarrationProvider", "ISpeechSynthesizer", "nav", "", "", "1"),
    # 데이터
    ("ICaptureGuide", "GuideResult", "dep", "", "", "", 'color="#99AAAA"'),
    ("IArtifactRecognizer", "RecognitionResult", "dep", "", "", "", 'color="#99AAAA"'),
    ("INarrationProvider", "Narration", "dep", "", "", "", 'color="#99AAAA"'),
    ("IProfileRepository", "UserProfile", "dep", "", "", "", 'color="#99AAAA"'),
    ("RecognitionResult", "Status", "dep"), ("Narration", "NarrationStatus", "dep"), ("UserProfile", "VisionType", "dep"),
]
render("class_2_design", "클래스 다이어그램의 활용 — 설계단계 (유물 인식·맞춤 해설 듣기)",
       [("모바일 웹 (React)", client, ""), ("«component» YudamApi (FastAPI 서버)", server, ""),
        ("데이터 · 열거형", data, "")],
       D_EDGES, 'rankdir=TB, nodesep=0.3, ranksep=0.7, newrank=true',
       ranks=[["CaptureView", "NarrationView"],
              ["ICaptureGuide", "IArtifactRecognizer", "INarrationProvider", "GuideResult", "RecognitionResult", "Narration", "UserProfile"],
              ["CaptureGuideService", "ClipFaissRecognizer", "HybridNarrationProvider", "Status", "NarrationStatus", "VisionType"],
              ["IObjectDetector", "IImageEncoder", "IVectorIndex", "IProfileRepository", "INarrationRepository",
               "INarrationGenerator", "ISpeechSynthesizer"],
              ["PretrainedDetector", "ClipEncoder", "FaissVectorIndex", "SqlProfileRepository", "SqlNarrationRepository",
               "LlmNarrationGenerator", "TtsSynthesizer"]])
print("ok")
