# 최종 기획(구현 학기) UML — 클래스 · 시퀀스 (강의노트 8장 구성)

시연 범위(`docs/uml/`)가 아니라 **최종 기획서 기준**이다. 표기와 구성은 강의노트 8장 「시스템 설계를 위한 UML 모델링」 68~72쪽(클래스 다이어그램의 활용, 시퀀스 다이어그램 시나리오·분석·설계)을 따른다.

| 파일 | 내용 |
|---|---|
| `usecase_final.png` | 유스케이스 — 최종 기획 전체 (액터 일반화, 포함·확장은 점선 화살표만, 학예사 B2B, 외부 시스템) |
| `activity_final.png` | 액티비티 — 「유물 인식·맞춤 해설 듣기」 스윔레인(관람객 / 모바일 웹 / 서버 / 외부), 결정 [조건], Fork/Join |
| `class_1_analysis.png` | 클래스 — **분석단계**. 최종 기획 전체를 «boundary»(화면·외부 시스템) / «control»(○○관리) / «entity»(○○정보) 로 |
| `class_2_design.png` | 클래스 — **설계단계**. 「유물 인식·맞춤 해설 듣기」의 «interface» + 구현 클래스, 타입 있는 메서드, «component» YudamApi |
| `seq_1_scenario.png` | 시퀀스 — 「유물 인식·맞춤 해설 듣기」 **시나리오** (관람객 ↔ 유담 시스템) |
| `seq_2_analysis.png` | 시퀀스 — **분석단계** (boundary / control / entity 객체) |
| `seq_3_design.png` | 시퀀스 — **설계단계** (설계 클래스 객체와 메서드 시그니처) |

다시 그리기: `python make_usecase.py`, `python make_activity.py`, `python make_classes.py` (Graphviz), `python make_sequences.py` (matplotlib, Noto Sans CJK)

## 시연 범위 대비 추가된 것
촬영 가이드(객체 탐지·자동 촬영), 단계별 인식 결과(OK / CATEGORY / RETAKE), 하이브리드 해설(검수 해설 → 생성 + 검수 대기 → 기본 해설),
피드백 누적 프로필, 저시력 부분 확대, 관람 후 오디오 일지, 유물 등록·전시실 매핑, 학예사 해설 검수(B2B)

## 표기
- 클래스: 점선 화살표 = 의존, 점선 + 빈 삼각형 = 실현(구현 → 인터페이스), ◆ 합성, ◇ 집약, 실선 화살표 = 방향 연관(다중성)
- 시퀀스: 실선 = 호출, 점선 = 응답, 꺾인 화살표 = 자기 호출, 세로 막대 = 제어 초점, «create» = 객체 생성, loop / alt / opt 조각
