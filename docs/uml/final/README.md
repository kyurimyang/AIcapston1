# 최종 기획(구현 학기) UML — 클래스 · 시퀀스

시연 범위(`docs/uml/`)가 아니라 **최종 기획서 기준 전체 서비스**를 그린 것이다. 근거: 보완 제안서 2.2 주요 기능, 2.5·2.6, 4.2.

| 파일 | 내용 | 다시 그리기 |
|---|---|---|
| `class_final.png` | 클래스 다이어그램 (모바일 웹 / 서버 / 외부 모델 / 도메인) | `python make_class.py` (Graphviz) |
| `sequence_final.png` | 시퀀스 다이어그램 (시작 → 촬영 가이드 → 인식 → 해설 → 피드백 → 질문 → 오디오 일지) | `python make_sequence.py` (matplotlib) |

## 시연 범위 대비 추가된 것
- **촬영 가이드**: `CaptureGuide` + 사전학습 `ObjectDetector`. 유물 개수·위치 안내, 흔들림이 멈추면 자동 촬영 (`POST /guide`)
- **단계별 인식 결과**: `RecognitionStatus` = OK(정확한 유물) / CATEGORY(종류 수준) / RETAKE(재촬영). 집계는 max_proto
- **하이브리드 해설**: `NarrationService` — 검수 해설 우선 → 없으면 근거 + 프로필 조건으로 생성(status=DRAFT, 캐시) → 실패하면 기본 해설
- **피드백 누적 프로필**: `UserProfile` ◆ `FeedbackEvent`, `ProfileService.applyFeedback()` → 다음 해설의 프롬프트 조건
- **저시력 부분 확대**: `NarrationView.showZoom()`
- **관람 후 오디오 일지**: `Visit` ◆ `VisitItem` ◆ `QAEntry`, `JournalService`, `JournalView`
- **확장 · B2B**: `Museum` ◆ `Gallery` ◇ `Artifact`, `ArtifactRegistry.register()`(재학습 없이 인덱스 추가), `CuratorReview`(학예사 검수)

## 표기
- 클래스: ◆ 합성, ◇ 집약, 실선 연관(다중성), 실선 화살표 = 서비스 호출, 점선 화살표 = 의존. 회색 점선은 서비스 → 도메인 생성·사용
- 시퀀스: 실선 = 호출, 점선 = 응답, 꺾인 화살표 = 자기 호출, 상자 = loop / alt / opt
