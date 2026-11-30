# 새 채팅 / 다른 PC 인수인계 가이드 (`HANDOFF_FOR_NEW_CHAT.md`)

> 이 문서는 새 채팅(또는 다른 컴퓨터)에서 기말 프로젝트를 **처음부터 깔끔하게 새로 설계·제작**할 때 에이전트가 가장 먼저 읽어야 할 인수인계 요약입니다.

---

## 1. 프로젝트 기본 정보
- **GitHub 저장소**: `https://github.com/KNY1029/datamining-final-project` (`main` 브랜치)
- **제출 기한**: **2026년 12월 21일(월) 오전 9시** (LMS 공식 공지 `bwid=366570`)
- **최종 제출물**: GitHub 저장소 링크(`data/`, `experiment/`, `skill/`, `report/`) + **영문 보고서 최대 20쪽 이하** (`DOCX` 또는 `PDF`)
- **핵심 평가 기준 (100점 만점)**:
  1. DB 활용 다양성 (20점) — 어느 DB가 어떤 질문에 답했는지 명시
  2. DB 추출 정보 간 연결 (20점) — 식별자·조건·공통 노드 기반 상호작용 근거 (**관측=실선, 추론=점선** 구분)
  3. 시각화 및 가독성 (20점) — `matplotlib` 그림·표 중심, 본문 최소화
  4. `skill/` 활용 재현성 (20점) — **최종 보고서는 `Solar Pro 4`가 `skill/`, `experiment/`, `data/`만 읽고 작성**해야 함. 글 수정 시 보고서를 직접 고치지 말고 `skill/`의 지침·코드를 수정해 재생성.
  5. 추가 점수 (20점) — 정신질환 연관성, 개인별 부작용 차이(유전형 등), **동점 시 더 짧은 보고서에 가산점**.
- **반드시 지켜야 할 원칙**:
  - `STITCH`(`stitch-db.org`)는 업데이트 중단으로 **사용하지 않으며 보고서에도 언급하지 않음**.
  - `data/`에는 대용량 원본 DB 덤프를 올리지 않고 필요한 정제 CSV/JSON만 수록.
  - `.env`는 절대 GitHub에 커밋하지 않음(`.gitignore` 등록 완료).
  - 보고서 필수 5항목 + **시도·실수·배운 점·개선 결과 표 1장** 포함 (`w14-1` 슬라이드 4·19 기준).

---

## 2. 현재 폴더 구조 (깔끔하게 초기화됨)
- **`data/`, `experiment/`, `skill/`, `report/`**: 새로 제작할 최종 제출본을 담기 위해 **깨끗하게 비워둔 폴더** (`.gitkeep`만 존재).
- **`_reference_v1_archive/`**: 이전 채팅에서 탐색·시도해 보았던 1차 산출물(`data/`, `experiment/`, `skill/`, `report/`, Python API 스크립트 등)을 모두 보관한 **참고용 임시 폴더**.
  - 새로 작업할 때 API 호출 코드나 검증된 CSV 수치가 필요하면 `_reference_v1_archive/`에서 참고하거나 재활용할 수 있음.
- **`docx/`**: 사용자가 직접 읽어볼 수 있는 Word 문서 모음:
  - `1_기말고사_공지_원문.docx` (LMS 공식 공지 원문 + 12/21 마감 안내)
  - `2_수업_채팅전달_및_PPT메모_총정리.docx` (W1~W14 수업 팁·교수님 구두 부연 설명 원문·PPT 메모)
  - `3_INCB_수업안내.docx` (INCB 통제물질 안내)
  - `4_최종보고서_국문_현재본.docx` / `5_최종보고서_영문_현재본.docx` (1차 참고본)
- **루트 기준 자료**:
  - `기말고사_공지_원문.md`, `수업_채팅전달_및_PPT메모_총정리.md`, `INCB_수업안내.md`
  - `INCB_PubChem_대조표.xlsx`, `Insecticide_Ingredient_Assay_Research_All_111.xlsx`, `Insecticide_Ingredient_Combinations_Classroom.xlsx`, `CTD_All_Ingredients_Human_Interactions.xlsx`
- **로컬 PC 전용 대용량 파일 (`.gitignore` 제외)**:
  - `w8_geo_lab/` (176 MB), `E-MTAB-513.tsv` (12.5 MB), `원본_ppt/`, `번역본/` 등은 원래 작업 PC에만 존재.

---

## 3. 새 채팅 시작 프롬프트 예시
새 채팅을 열었을 때 아래처럼 입력하면 바로 이어서 진행할 수 있습니다:
> *"이 폴더의 `HANDOFF_FOR_NEW_CHAT.md`, `기말고사_공지_원문.md`, `수업_채팅전달_및_PPT메모_총정리.md`를 먼저 읽고, `_reference_v1_archive/`는 참고만 하면서 `data/`, `experiment/`, `skill/`, `report/`에 들어갈 기말 프로젝트를 1단계부터 차근차근 새로 설계해 보자."*
