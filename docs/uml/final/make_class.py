"""최종 기획(구현 학기) 클래스 다이어그램 -> class_final.dot -> class_final.png
실행: python make_class.py  (Graphviz dot 필요)
UML 표기: 클래스 3칸(이름 / 속성 / 연산), ◆ 합성, ◇ 집약, 실선 연관(다중성), 점선 화살표 의존
"""
import html, subprocess

FILL = {"client": "#E8F1F0", "server": "#FFF8E6", "domain": "#FFFFFF", "ext": "#F1F1F1", "enum": "#F7F2FF"}

def cls(name, attrs=(), ops=(), st=None, kind="server"):
    e = html.escape
    head = (f'<FONT POINT-SIZE="10">&laquo;{e(st)}&raquo;</FONT><BR/>' if st else "") + f"<B>{e(name)}</B>"
    a = "<BR ALIGN=\"LEFT\"/>".join(e(x) for x in attrs) + ('<BR ALIGN="LEFT"/>' if attrs else "")
    o = "<BR ALIGN=\"LEFT\"/>".join(e(x) for x in ops) + ('<BR ALIGN="LEFT"/>' if ops else "")
    rows = f'<TR><TD BGCOLOR="{FILL[kind]}">{head}</TD></TR>'
    if kind == "enum":
        rows += f'<TR><TD ALIGN="LEFT" BALIGN="LEFT">{a or " "}</TD></TR>'
    else:
        rows += f'<TR><TD ALIGN="LEFT" BALIGN="LEFT">{a or " "}</TD></TR><TR><TD ALIGN="LEFT" BALIGN="LEFT">{o or " "}</TD></TR>'
    return f'<<TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="5" BGCOLOR="white">{rows}</TABLE>>'

C = {}  # id -> (cluster, label)
def add(cluster, cid, *a, **k): C[cid] = (cluster, cls(*a, **k))

# ---------------- 모바일 웹 (클라이언트) ----------------
add("client", "OnboardingView", "OnboardingView", ["-visionType : VisionType", "-length : Length"],
    ["+selectProfile()", "+saveProfile()"], "view", "client")
add("client", "CaptureView", "CaptureView", ["-stream : MediaStream", "-guideState : string"],
    ["+streamFrames()", "+announceGuide(d : DetectionResult)", "+autoShoot()", "+announceRetake(r)"], "view", "client")
add("client", "NarrationView", "NarrationView", ["-narration : Narration", "-rate : 0.8 | 1.0 | 1.3"],
    ["+play() / pause() / replay()", "+showZoom(region)  — 저시력 부분 확대", "+sendFeedback(t : FeedbackType)"], "view", "client")
add("client", "AskView", "AskView", ["-turns : QAEntry[*]"],
    ["+listenAndAsk()", "+askByText()", "+markUnderstood() / markHard()"], "view", "client")
add("client", "JournalView", "JournalView", ["-visit : Visit"],
    ["+listVisits()", "+playJournal()  — 관람 후 오디오 일지"], "view", "client")
add("client", "ApiClient", "ApiClient", ["-baseUrl : string", "-timeout : 5s (ask 15s)"],
    ["+guide(frame)", "+recognize(image)", "+getNarration(id, profile)", "+ask(id, q)", "+feedback(e)", "+getJournal()"], "module", "client")
add("client", "SpeechIO", "SpeechIO", ["-rate : number"], ["+speak(text | audio)", "+listen() : string", "+vibrate(pattern)"], "module", "client")

# ---------------- 서버 (FastAPI 서비스) ----------------
add("server", "ApiServer", "ApiServer", [],
    ["+POST /guide", "+POST /recognize", "+GET /narration", "+POST /ask", "+POST /feedback",
     "+GET /journal", "+POST /artifacts  — 유물 등록", "+POST /narrations/{id}/review"], "FastAPI")
add("server", "CaptureGuide", "CaptureGuide", ["-detector : ObjectDetector", "-stableFrames : int"],
    ["+analyze(frame) : DetectionResult", "+isStable(frames) : bool", "+describe(d) : string"], "service")
add("server", "QualityChecker", "QualityChecker", ["-T_bright : float", "-T_sharp : float"],
    ["+check(image) : 'ok' | 'dark' | 'blur'"], "service")
add("server", "Recognizer", "Recognizer", ["-encoder : ImageEncoder", "-index : VectorIndex",
    "-aggregation = max_proto", "-T : float", "-M : float"],
    ["+recognize(image) : RecognitionResult", "-embed(crops) : Vector[*]", "-rank(vectors) : Candidate[*]",
     "-judge(ranked) : RecognitionStatus"], "service")
add("server", "ArtifactRegistry", "ArtifactRegistry", [],
    ["+register(a : Artifact, images)  — 재학습 없이 인덱스 추가", "+importFromPublicApi(museum)", "+mapToGallery(a, g)"], "service")
add("server", "NarrationService", "NarrationService", ["-cache : NarrationCache"],
    ["+getNarration(a, p : UserProfile) : Narration", "-findReviewed(a, p)", "-generate(a, p) : Narration",
     "-fallback(a) : Narration"], "service")
add("server", "RagAnswerer", "RagAnswerer", ["-REFUSAL = \"자료에 없는 내용이에요\""],
    ["+answer(a, p, question) : QAEntry", "-buildPrompt(paragraphs, p)", "-verifyGrounded(reply) : bool"], "service")
add("server", "ProfileService", "ProfileService", [],
    ["+getProfile(userId) : UserProfile", "+applyFeedback(e : FeedbackEvent)", "-toPromptConditions(p) : string"], "service")
add("server", "JournalService", "JournalService", [],
    ["+record(visit, item)", "+buildJournal(visit) : string", "+getVisits(userId) : Visit[*]"], "service")
add("server", "CuratorReview", "CuratorReview", [],
    ["+listDrafts(museum) : Narration[*]", "+approve(n)", "+edit(n, text)"], "service (B2B)")

# ---------------- 도메인 / 데이터 ----------------
add("domain", "User", "User", ["+id : string", "+role : 'visitor' | 'curator'"], [], "entity", "domain")
add("domain", "UserProfile", "UserProfile", ["+visionType : VisionType", "+length : Length", "+rate : number",
    "+preferences : string[*]  — 예: 색 대신 크기"], ["+adjust(e : FeedbackEvent)"], "entity", "domain")
add("domain", "FeedbackEvent", "FeedbackEvent", ["+type : FeedbackType", "+artifactId : string", "+at : datetime"], [], "entity", "domain")
add("domain", "Museum", "Museum", ["+id : string", "+name : string"], [], "entity", "domain")
add("domain", "Gallery", "Gallery", ["+id : string", "+name : string  — 예: 사유의 방"], [], "entity", "domain")
add("domain", "Artifact", "Artifact", ["+id : string", "+name : string", "+era : string", "+material : string",
    "+size : string", "+description : string", "+category : string  — 예: 반가사유상", "+license : string"], [], "entity", "domain")
add("domain", "ArtifactImage", "ArtifactImage", ["+path : string", "+source : string", "+split : gallery | train | val"], [], "entity", "domain")
add("domain", "Narration", "Narration", ["+visionType : VisionType", "+length : Length", "+text : string",
    "+origin : 'pregenerated' | 'generated'", "+status : NarrationStatus", "+sources : string[*]"], [], "entity", "domain")
add("domain", "RecognitionResult", "RecognitionResult", ["+status : RecognitionStatus", "+artifactId : string",
    "+category : string", "+score : float", "+message : string"], [], "value", "domain")
add("domain", "DetectionResult", "DetectionResult", ["+count : int", "+positions : 'left' | 'center' | 'right'[*]",
    "+centered : bool"], [], "value", "domain")
add("domain", "Visit", "Visit", ["+date : date", "+museumId : string"], [], "entity", "domain")
add("domain", "VisitItem", "VisitItem", ["+artifactId : string", "+heardAt : datetime"], [], "entity", "domain")
add("domain", "QAEntry", "QAEntry", ["+question : string", "+answer : string", "+sources : string[*]",
    "+grounded : bool", "+feedback : FeedbackType"], [], "entity", "domain")

# 열거형
add("domain", "VisionType", "VisionType", ["congenital  — 선천 전맹", "acquired  — 후천 전맹", "low_vision  — 저시력"], st="enumeration", kind="enum")
add("domain", "RecognitionStatus", "RecognitionStatus", ["OK  — 정확한 유물", "CATEGORY  — 종류 수준", "RETAKE  — 재촬영"], st="enumeration", kind="enum")
add("domain", "FeedbackType", "FeedbackType", ["SHORTER / LONGER", "UNDERSTOOD / HARD", "PREFER_SIZE_OVER_COLOR"], st="enumeration", kind="enum")
add("domain", "NarrationStatus", "NarrationStatus", ["DRAFT  — 생성됨, 검수 전", "REVIEWED  — 학예사 검수"], st="enumeration", kind="enum")

# ---------------- 외부 / 사전학습 ----------------
add("ext", "ImageEncoder", "ImageEncoder", ["CLIP ViT-B/16 (파인튜닝)"], ["+encode(image) : Vector"], "external", "ext")
add("ext", "VectorIndex", "VectorIndex", ["FAISS (cosine)"], ["+add(v, artifactId)", "+search(v) : Candidate[*]"], "external", "ext")
add("ext", "ObjectDetector", "ObjectDetector", ["사전학습 탐지 모델"], ["+detect(frame) : Box[*]"], "external", "ext")
add("ext", "LLMService", "LLMService", [], ["+complete(system, user) : string"], "external", "ext")
add("ext", "TTSService", "TTSService", [], ["+synthesize(text, rate) : audio"], "external", "ext")
add("ext", "PublicDataAPI", "PublicDataAPI", ["e뮤지엄 · 국가유산청 · 국중박"], ["+fetchArtifact(id)"], "external", "ext")

# 관계: (from, to, kind, taillabel, headlabel, label)
# kind: comp(◆ at from), agg(◇ at from), assoc, dep(점선 의존), use(실선 화살표 연관)
R = [
    # 클라이언트
    ("CaptureView", "ApiClient", "dep", "", "", ""), ("NarrationView", "ApiClient", "dep", "", "", ""),
    ("AskView", "ApiClient", "dep", "", "", ""), ("JournalView", "ApiClient", "dep", "", "", ""),
    ("OnboardingView", "ApiClient", "dep", "", "", ""),
    ("CaptureView", "SpeechIO", "dep", "", "", ""), ("NarrationView", "SpeechIO", "dep", "", "", ""),
    ("AskView", "SpeechIO", "dep", "", "", ""),
    ("ApiClient", "ApiServer", "dep", "", "", "HTTPS"),
    # 서버
    ("ApiServer", "CaptureGuide", "use", "", "", ""), ("ApiServer", "QualityChecker", "use", "", "", ""),
    ("ApiServer", "Recognizer", "use", "", "", ""), ("ApiServer", "NarrationService", "use", "", "", ""),
    ("ApiServer", "RagAnswerer", "use", "", "", ""), ("ApiServer", "ProfileService", "use", "", "", ""),
    ("ApiServer", "JournalService", "use", "", "", ""), ("ApiServer", "ArtifactRegistry", "use", "", "", ""),
    ("ApiServer", "CuratorReview", "use", "", "", ""),
    ("CaptureGuide", "ObjectDetector", "use", "", "1", ""), ("Recognizer", "ImageEncoder", "use", "", "1", ""),
    ("Recognizer", "VectorIndex", "use", "", "1", ""), ("ArtifactRegistry", "VectorIndex", "dep", "", "", "add"),
    ("ArtifactRegistry", "ImageEncoder", "dep", "", "", "encode"), ("ArtifactRegistry", "PublicDataAPI", "dep", "", "", ""),
    ("NarrationService", "LLMService", "dep", "", "", "generate"), ("NarrationService", "TTSService", "dep", "", "", ""),
    ("NarrationService", "ProfileService", "dep", "", "", "프롬프트 조건"),
    ("RagAnswerer", "LLMService", "dep", "", "", ""), ("CuratorReview", "Narration", "dep", "", "", "검수"),
    ("Recognizer", "RecognitionResult", "dep", "", "", "«create»"), ("CaptureGuide", "DetectionResult", "dep", "", "", "«create»"),
    ("ProfileService", "UserProfile", "dep", "", "", ""), ("JournalService", "Visit", "dep", "", "", ""),
    # 도메인
    ("User", "UserProfile", "comp", "1", "1", ""), ("UserProfile", "FeedbackEvent", "comp", "1", "0..*", "누적"),
    ("User", "Visit", "assoc", "1", "0..*", ""), ("Visit", "VisitItem", "comp", "1", "1..*", ""),
    ("VisitItem", "QAEntry", "comp", "1", "0..*", ""), ("VisitItem", "Artifact", "assoc", "0..*", "1", ""),
    ("Museum", "Gallery", "comp", "1", "1..*", ""), ("Gallery", "Artifact", "agg", "1", "0..*", "전시"),
    ("Artifact", "ArtifactImage", "comp", "1", "1..*", ""), ("Artifact", "Narration", "comp", "1", "0..*", "프로필 × 길이"),
    ("RecognitionResult", "Artifact", "assoc", "0..*", "0..1", ""),
    ("UserProfile", "VisionType", "dep", "", "", ""), ("Narration", "NarrationStatus", "dep", "", "", ""),
    ("RecognitionResult", "RecognitionStatus", "dep", "", "", ""), ("FeedbackEvent", "FeedbackType", "dep", "", "", ""),
]

TITLE = {"client": "모바일 웹 (React)", "server": "서버 (FastAPI)", "domain": "도메인 · 데이터 (SQLite → DB)", "ext": "외부 · 사전학습 모델"}
out = ['digraph C {',
       '  graph [rankdir=TB, newrank=true, fontname="Noto Sans CJK KR", fontsize=18, nodesep=0.3, ranksep=0.55, splines=true, pad=0.3, dpi=170,',
       '         label="유담 (YU:DAM) 클래스 다이어그램 — 최종 기획 (구현 학기)", labelloc=t];',
       '  node [shape=plain, fontname="Noto Sans CJK KR", fontsize=11];',
       '  edge [fontname="Noto Sans CJK KR", fontsize=10, color="#444444", arrowsize=0.8];']
for cl in ["client", "server", "ext", "domain"]:
    out.append(f'  subgraph cluster_{cl} {{ label="{TITLE[cl]}"; style="rounded,dashed"; color="#888888"; fontsize=14;')
    for cid, (c, lab) in C.items():
        if c == cl:
            out.append(f'    {cid} [label={lab}];')
    out.append('  }')
RANKS = [["OnboardingView", "CaptureView", "NarrationView", "AskView", "JournalView"],
         ["ApiClient", "SpeechIO"], ["ApiServer"],
         ["CaptureGuide", "QualityChecker", "Recognizer", "ArtifactRegistry", "NarrationService", "RagAnswerer", "ProfileService", "JournalService", "CuratorReview"],
         ["ObjectDetector", "ImageEncoder", "VectorIndex", "PublicDataAPI", "LLMService", "TTSService"],
         ["DetectionResult", "RecognitionResult", "Museum", "User"],
         ["RecognitionStatus", "Gallery", "UserProfile", "Visit"],
         ["Artifact", "FeedbackEvent", "VisitItem", "VisionType"],
         ["ArtifactImage", "Narration", "FeedbackType", "QAEntry"], ["NarrationStatus"]]
for r in RANKS:
    out.append('  { rank=same; ' + '; '.join(r) + '; }')
for i in range(len(RANKS) - 1):  # 보이지 않는 간선으로 위아래 순서 고정
    out.append(f'  {RANKS[i][0]} -> {RANKS[i+1][0]} [style=invis];')
CROSS = {"CuratorReview", "ProfileService", "JournalService", "Recognizer", "CaptureGuide"}
for a, b, k, tl, hl, lab in R:
    attr = {"comp": 'dir=back, arrowtail=diamond, arrowhead=none',
            "agg": 'dir=back, arrowtail=odiamond, arrowhead=none',
            "assoc": 'arrowhead=none',
            "use": 'arrowhead=vee',
            "dep": 'style=dashed, arrowhead=vee'}[k]
    if a in CROSS and b in C and C[b][0] == "domain":
        attr += ', constraint=false, color="#99AAAA", fontcolor="#555577"'
    extra = "".join(f', {n}="{v}"' for n, v in (("taillabel", tl), ("headlabel", hl), ("label", lab)) if v)
    out.append(f'  {a} -> {b} [{attr}{extra}];')
out.append('}')
open("class_final.dot", "w", encoding="utf-8").write("\n".join(out))
subprocess.run(["dot", "-Tpng", "class_final.dot", "-o", "class_final.png"], check=True)
print("ok")
