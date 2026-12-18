# 시도·실수·배운 점·개선 기록 (`attempt_log.md`)

보고서의 "시도·실수·배운 점·개선 결과" 표는 이 파일에서 가져옵니다. 실제로 수행하고 검증한 내역만 기록합니다.

| # | 시도 | 결과 | 배운 점 | 개선 | 상태 |
|---|---|---|---|---|---|
| 1 | 연구질문(대사·신경) 스크리닝을 위해 수업 PPT에 등장한 유전자 위주 46개 수동 패널로 후보 순위를 매김 | 주관적 유전자 선택 편향 우려 발생 (`Sertraline` vs `Fluoxetine` 순위 왜곡 가능) | 수동 목록 대신 공공 DB가 공식 정의한 경로 집합을 써야 재현성과 객관성이 확보됨 | 46개 수동 패널을 폐기하고 공식 KEGG 대사 3종(`hsa00980/982/983`, 126개)·시냅스 5종(`hsa04724~28`, 330개)으로 전면 교체해 4쌍 재선정 | 완료 |
| 2 | `ctdbase.org` batchQuery API를 `2026-12-17`에 자동 스크립트로 재호출해 약물별 전체 CTD 유전자 행 수집 시도 | `HTTP 302` 및 ALTCHA 봇 방지 챌린지가 반환되어 자동 스크립트 수집 차단 | 봇 방지 게이트는 우회하지 않고, 공식 웹 UI에서 직접 export하여 `data/`에 아카이브해야 재현성을 확보할 수 있음 | `2026-12-19` 공식 CTD 웹 UI에서 15개 약물 전체(인간 3,650행)를 직접 export하여 `data/ctd_chemical_genes.csv` 및 `data/step1_ctd_screening_120pairs.csv`에 통합 보관 | 완료 |
| 3 | `aopwiki.org/aops/10.json` 및 `442.json` 엔드포인트로 AOP 이벤트를 수집 시도 | 이벤트 목록이 0행으로 저장됨 (`aopwiki_pathways.csv` 1행만 생성) | JSON API 스키마가 HTML 테이블과 다르며, 저장된 행 수와 내용을 즉시 점검해야 함 | `BeautifulSoup`로 공식 HTML 페이지(`/aops/10`, `/aops/442`)를 파싱하도록 수정해 14행(MIE/KE/AO) 정상 확보 + `AOP 646`은 `"Do not cite"`로 제외 처리 | 완료 |
| 4 | iLINCS `SignatureMeta` API를 `perturbagen` 필드로 조회 | 모든 화합물에 동일한 `A375` 기본 3행(`LINCSCP_1/10/100`)이 중복 반환됨 | API가 알 수 없는 필터 키를 무시하고 기본 목록을 반환할 수 있으므로 실제 응답 내용(세포주·화합물명)을 반드시 대조해야 함 | 필터 키를 `treatment`로 교정하고 간/신경세포주(`HEPG2/NEU/NPC`) 우선 정렬 + 살충제 `NO_MATCH` 공백 보존 + `MoA/Target` 브릿지 3건 추가 | 완료 |
| 5 | ClinicalTrials.gov에서 `Deltamethrin` (13건) 검색 결과를 그대로 신뢰하려 함 | `NCT07004257`(요로결석), `NCT04230161`(클로르페나피르 모기장) 등 실제 투여군이 없는 텍스트 오매칭 포함 | 총 검색 건수만으로 인간 안전성/노출 근거로 쓰면 안 되며 `armsInterventionsModule`을 열어야 함 | 실제 투여군(`interventions`) 검증 로직을 추가해 비투여 문헌 매칭을 `EXCLUDED_TEXT_MATCH`로 분리 기록 | 완료 |
| 6 | STRING v12.5 `CYP3A4–POR` 높은 점수(`0.979`)를 직접 물리적 결합으로 해석할 뻔함 | `Physical subnetwork`로 전환 시 `0.597`로 하락해 `0.700` 컷오프 미달 (반면 `GABRA1–GABRB2`는 물리 복합체 유지) | STRING 기본 점수는 7대 채널(유전자 융합·문헌 등) 통합 연관 점수이지 직접 결합 확률이 아님 | `functional`과 `physical` 서브네트워크를 병렬 수집·시각화(`Figure 4a`)해 해석 한계를 명시 | 완료 |
