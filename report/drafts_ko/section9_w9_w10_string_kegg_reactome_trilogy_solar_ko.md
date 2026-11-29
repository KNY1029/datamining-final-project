# 제9장: 9-2주차 및 10-1/10-2주차 3대 데이터베이스 통합 분석 — STRING 단백질 네트워크, KEGG 경로 지도 및 Reactome 생화학 반응

## 9.1 아키텍처 설계 근거: 왜 동일한 표적에 대해 3가지 서로 다른 레코드 유형이 필요한가?
9-2주차(`STRING`), 10-1주차(`KEGG`), 10-2주차(`Reactome`)로 이어지는 3부작 수업의 핵심 방법론은 **"어떠한 단일 데이터베이스도 화학물질 노출에서 시냅스 신경독성에 이르는 전 과정을 단독으로 증명할 수 없다"**는 점이다. 세 데이터베이스는 각각 고유한 기록의 기본 단위(Unit of record)를 가지며, 단순 유전자 이름(텍스트)이 아니라 `KEGG`의 `Other DBs`(`DBLINKS`) 필드에 정의된 **공식 교차 식별자(Exact Cross-Identifier)**를 통해 엄밀하게 연결되어야 한다:

$$\text{KEGG 유전자 ID } (\texttt{hsa:NCBI\_GeneID}) \;\longleftrightarrow\; \text{STRING 단백질 ID } (\texttt{9606.ENSP...}) \;\longleftrightarrow\; \text{Reactome 단백질 ID } (\text{UniProt Accession})$$

| 데이터베이스 및 버전 | 기록의 기본 단위 (Unit of Record) | 수업 기본 예시 (`CYP3A4`) | 신경독성 및 향정신성 약물 확장 분석 | 답할 수 있는 질문 (Answers) | 과장 추론 금지 원칙 (`DO NOT CLAIM`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **STRING v12.5** (`w9-2`) | 7개 근거 채널별 점수가 부여된 단백질-단백질 연관성 (기능적 vs. 물리적 서브네트워크) | `CYP3A4–POR` (`9606.ENSP00000498939` – `ENSP00000389194`): 종합 `0.979` (유전자 융합 `0.899`), 물리적 `0.597` | 교수님 시연 SNARE 10개 단백질 클러스터 (`HSA-168799`, $p=1.02\times 10^{-17}$); `SCN1A–ANK3` (`0.846`), `GABRA1–GABRB2` (`0.999`, 물리적 `0.986`), `ACHE–CHAT` (`0.987`), `SHH–PTCH1` (`0.999`) | 내 표적 단백질과 어떤 파트너 단백질이 어떤 근거 채널로 함께 작동·결합하는가? | 기능적 연관 점수 $\neq$ 직접 물리적 결합(Physical 서브네트워크 전환 검증 필수); 화학 기질 정보는 제공하지 않음. |
| **KEGG Pathway Maps** (`w10-1`) | 효소 상자(초록/빨강)와 화학물질 원(동그라미)이 그려진 생물학적 경로 지도 (`hsa` map) | `hsa:1576` (`CYP3A4`, `K17689`): `hsa00980` (*외인성 물질 대사*: `B[a]P`, 나프탈렌, `NNK`) 및 `hsa00982` (*약물 대사*) 등 10개 지도 등재 | `GABRA1/B2/G2` $\rightarrow$ `hsa04727` (*GABA성 시냅스*); `ACHE/CHAT` $\rightarrow$ `hsa04725` (*콜린성 시냅스*); `SNAP25/STX1A/VAMP2` $\rightarrow$ `hsa04721` (*시냅스 소포 주기*); `DRD2/SCN1A` $\rightarrow$ `hsa04728` | 표적 유전자가 어떤 생물학적 경로 지도에 그려져 있으며, 어떤 참조 화학물질과 함께 나타나는가? | `hsa00980` 등재 $\neq$ *"프랄레스린을 대사함"*; `C18510`/`C18880`의 경로 부재 $\neq$ *"생체 내 비대사"* (DB 커버리지 공백). |
| **Reactome Release 98** (`w10-2`) | `Input(기질) → Catalyst(촉매) → Output(생성물)` 역할과 논문(`PMID`)이 명시된 동료심사 생화학 반응 (`R-HSA-`) | `R-HSA-211948` (*CYP3A4에 의한 로페라마이드 N-탈메틸화*, 별점 `5/5`, `PMID 15365656`); `R-HSA-76494` (*POR에 의한 CYP450:Fe3+ 환원*) | `R-HSA-5576895` (`SCN1A/2A/9A` $\text{Na}^+$ 유입); `R-HSA-975340` (`GABRA1` $\text{Cl}^-$ 유입); `R-HSA-372519` (`ACHE` 가수분해); `R-HSA-194818`/`5228578` (SNARE 독소 절단); `R-HSA-9654054` (`Haloperidol:DRD2`) | 단일 반응에서 정확한 기질(`Input`), 촉매(`Member` vs. `CandidateSet`), 생성물(`Output`)은 누구인가? | 실습 예시(`loperamide`)는 **역할 파싱용 문맥(`CONTEXT ONLY`)**일 뿐 후보 물질이 아님; `CandidateSet` 상동성 후보(`CYP3A5`) $\neq$ 실험적 입증. |

---

## 9.2 9-2주차 STRING v12.5 분석: 간 대사 전자전달 파트너와 시냅스 신경독성 복합체의 물리적 대비
GitHub 저장소 경량화 원칙(*수 기가바이트의 원본 DB 덤프 업로드를 금지하고 재현 가능한 정제 요약표만 `data/`에 수록*)에 따라, 실시간 STRING v12.5 REST API(`species=9606`)를 통해 7개 트랙 총 26건의 공식 근거 행(`data/w9_2_string_official_evidence_rows.csv`, **그림 5**)을 구축하였다:

1. **교수님 실시간 시연 신경독성 세션(`taskId=bQYuNNG69LC9`) 역추적 및 규명**:
   - 교수님이 수업 중 시연하신 세션 URL의 네트워크 JSON 및 기능 농축(Enrichment) API를 조회한 결과, 시냅스 전 소포 융합(Exocytosis)을 담당하는 **10개 SNARE 및 시냅스 소포 단백질 모듈**(`SNAP25`, `STX1A`, `STX1B`, `VAMP1`, `VAMP2`, `SYT1`, `SYT2`, `SV2A`, `SV2B`, `SV2C`; 고신뢰 엣지 21개, 평균 연결도 `4.20`, 국소 군집 계수 `0.859`, PPI 농축 유의확률 $p < 1.0 \times 10^{-16}$)임을 규명하였다.
   - 해당 모듈의 1위 농축 경로는 **Reactome `HSA-168799: Neurotoxicity of clostridium toxins`**($p = 1.02 \times 10^{-17}$, 10개 중 9개 일치) 및 **KEGG `hsa04721: Synaptic vesicle cycle`**($p = 3.12 \times 10^{-16}$)이었다. 특히 핵심 SNARE 삼중 복합체(`SNAP25–STX1A`, `SNAP25–VAMP2`, `STX1A–VAMP2`)는 기능적 점수 `0.999`뿐만 아니라 **물리적 서브네트워크(Physical Subnetwork)** 전환 시에도 `0.962~0.999`를 유지하여 실제 물리적 결합 복합체임을 입증하였다.
2. **간 대사 효소(`CYP3A4–POR`)와 신경 시냅스 수용체/채널 복합체의 물리적 서브네트워크 대조**:
   - 수업 기본 예시인 간 마이크로솜 `CYP3A4–POR`는 기능적 종합 점수가 `0.979`(박테리아 P450 BM3 등에서 두 도메인이 하나의 유전자로 합쳐진 **유전자 융합 `gene_fusion = 0.899`**가 최강 근거)로 매우 높으나, **Physical Subnetwork**로 전환하면 고신뢰 기준(`0.700`) 미만인 **`0.597`**로 하락한다. 이는 소포체 막에서 `POR`가 여러 CYP 동질효소(`CYP3A4`, `CYP2C19`, `CYP2D6`)에 일시적으로 전자를 전달하기 때문이다.
   - 반면 본 연구가 확장한 **신경독성 표적 복합체**들은 물리적 서브네트워크에서도 초고신뢰 점수를 그대로 유지한다:
     - **전압의존성 나트륨 통로 고정 복합체(AOP 442)**: `SCN1A–ANK3`(종합 `0.846`, 물리적 `0.800`) 및 `SCN2A–ANK3`(종합 `0.985`, 물리적 `0.800`)는 축삭 시작 분절(Axon initial segment)에 나트륨 채널을 고정하는 Ankyrin-G 결합을 보여주며, `SCN1A–FGF12`(종합 `0.781`, 물리적 `0.884`)는 피레스로이드가 교란하는 빠른 불활성화 게이팅(Fast inactivation gating) 조절 복합체를 형성한다.
     - **$\text{GABA}_\text{A}$ 오량체 염소 이온 통로(AOP 10)**: `GABRA1–GABRB2`(종합 `0.999`, 물리적 `0.986`)와 `GABRA1–GABRG2`(종합 `0.999`, 물리적 `0.999`)는 Type II 피레스로이드(델타메스린)가 차단하고 벤조디아제핀(디아제팜/플루마제닐)이 결합하는 $\alpha_1\beta_2\gamma_2$ 수용체 오량체를 직접 형성한다.
     - **콜린성 시냅스 및 신경발달 수용체**: 아세틸콜린 합성과 분해를 연결하는 `ACHE–CHAT`(`0.987`), 그리고 피페로닐 부톡사이드(PBO) 및 `GSE153017` 피질 신경독성의 핵심 표적인 `SHH–PTCH1`(종합 `0.999`, 물리적 `0.999`)과 `BDNF–NTRK2`(종합 `0.999`, 물리적 `0.952`)를 정량적으로 확보하였다.

---

## 9.3 10-1주차 KEGG Pathway Maps 분석: 대사·시냅스 지도 매핑, 커버리지 공백 및 `KEGG DRUG` 보완
실시간 KEGG REST API(`https://rest.kegg.jp`)를 조회하여 표적 유전자 20종(`data/w10_1_kegg_official_evidence_rows.csv`)과 후보 화학물질·약물 16종(`data/w10_1_kegg_chemical_coverage.csv`, **그림 6**)을 전수 분석하였다:

| 표적 유전자 | KEGG 유전자 ID (`Orthology`) | STRING 단백질 ID | Reactome UniProt ID | KEGG 지도 수 | 프로젝트 핵심 KEGG 경로 지도 | 지도 내 반응 단계 및 발굴된 커버리지 한계 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`CYP3A4`** | `hsa:1576` (`K17689`) | `9606.ENSP00000498939` | `P08684` | `10` | `hsa00980` (*시토크롬 P450에 의한 외인성 물질 대사*) | `B[a]P`, 나프탈렌, `NNK` 산화 단계 표시(`hsa00982`는 코데인·시탈로프람 표시); 반면 프랄레스린(`C18510`)과 `PBO`(`C18880`)는 지도에 그려져 있지 않음. |
| **`POR`** | `hsa:5447` (`K00327`) | `9606.ENSP00000389194` | `P16435` | **`0`** | **`BRITE 09190: Not Included in Pathway`** | **보조효소 누락 발견**: STRING에서 `CYP3A4`의 1위 파트너(`0.979`)임에도, KEGG 정적 대사 지도는 전자전달 효소 `POR`(`EC 1.6.2.4`)를 화살표에서 생략함! |
| **`CYP2C19`** | `hsa:1557` (`K17721`) | `9606.ENSP00000360372` | `P33261` | `6` | `hsa00982` (*약물 대사 - 시토크롬 P450*) | 시탈로프람·클로미프라민 탈메틸화 단계 및 `hsa04726` (*세로토닌성 시냅스*) 등재. |
| **`CYP2D6`** | `hsa:1565` (`K17712`) | `9606.ENSP00000496150` | `P10635` | `4` | `hsa00980` 및 `hsa00982` (*약물 대사 - CYP450*) | `코데인 -> 모르핀` O-탈메틸화 단계 표시; 항정신병약·항우울제와 농약이 공유하는 다형성 대사 허브. |
| **`ABCB1`** | `hsa:5243` (`K05658`) | `9606.ENSP00000265724` | `P08183` | `4` | `hsa02010` (*ABC 수송체*) 및 `hsa04976` (*담즙 분비*) | 혈뇌장벽(BBB) 및 간세포 모세담관 막의 능동 유출 펌프(P-당단백질) 역할. |
| **`HMGCR`** | `hsa:3156` (`K00021`) | `9606.ENSP00000287936` | `P04035` | `4` | `hsa00900` (*테르페노이드 골격 생합성*) | 메발론산 경로 속도조절 단계(`HMG-CoA -> Mevalonate`, `EC 1.1.1.34`)로서 10주차 iLINCS `LINCSCP_22231` 콜레스테롤 시그니처와 직결됨. |
| **`SCN1A`** | `hsa:6323` (`K04833`) | `9606.ENSP00000303540` | `P35498` | **`1`** | `hsa04728` (*도파민성 시냅스*) | **나트륨 채널 한계**: 피레스로이드의 주 표적인 $\text{Nav}1.1/\text{Nav}1.2/\text{Nav}1.7$이 KEGG에는 단 1개 경로만 등재되어 Reactome 보완이 필수적임. |
| **`GABRA1`** | `hsa:2554` (`K05175`) | `9606.ENSP00000377265` | `P14867` | `9` | `hsa04727` (*GABA성 시냅스*) 및 `hsa05032` (*모르핀 중독*) | `GABRB2`(`hsa:2561`, 9개 지도), `GABRG2`(`hsa:2566`, 8개 지도)와 함께 시냅스 후 염소 이온 통로 형성. |
| **`ACHE`** | `hsa:43` (`K01049`) | `9606.ENSP00000241069` | `P22303` | `3` | `hsa04725` (*콜린성 시냅스*) | `CHAT`(`hsa:1103`, 3개 지도)와 함께 아세틸콜린(`C01996`) 합성 및 콜린(`C00114`)+아세트산(`C00033`) 가수분해 단계 표시. |
| **`SNAP25`** | `hsa:6616` (`K18211`) | `9606.ENSP00000254976` | `P60880` | `2` | `hsa04721` (*시냅스 소포 주기*) | `STX1A`(`hsa:6804`, 6개 지도) 및 `VAMP2`(`hsa:6844`, 6개 지도)와 함께 시냅스 전 소포 융합 단계 표시. |
| **`DRD2`** | `hsa:1813` (`K04145`) | `9606.ENSP00000354859` | `P14416` | `11` | `hsa04728` (*도파민성 시냅스*) 및 `hsa05030` | 도파민(`C03758`) 및 항정신병약(할로페리돌, 클로자핀)의 핵심 시냅스 후 GPCR 수용체. |
| **`SHH` / `BDNF`** | `hsa:6469` / `hsa:627` | `ENSP00000297261` / `414303` | `Q15465` / `P23560` | `6` / `9` | `hsa04340` (*헤지호그 신호*) / `hsa04722` (*신경영양인자*) | PBO의 `SMO` 억제 및 `GSE153017` 피질 신경독성을 매개하는 핵심 발달·생존 경로. |

### `KEGG COMPOUND`의 경로 공백을 보완하는 `KEGG DRUG` (`D` 번호) 레코드 발굴
`KEGG COMPOUND`에서 살충제 성분(`Prallethrin` `C18510`, `PBO` `C18880`, `Permethrin` `C14333`, `Deltamethrin` `C14393`, `Chlorpyrifos` `C14552`)과 주요 중추신경계 약물(`Haloperidol` `C06908`, `Diazepam` `C06948`, `Clozapine` `C07625`, `Fentanyl` `C06996`)은 모두 연결된 경로 지도가 **`0개` (`NO PATHWAY FIELD`)**이다(단, `Morphine` `C01516`은 `map00982` 등 6개, `Fluoxetine` `C07014`는 `map04976` 1개 등재). 이는 생체 내에서 대사되지 않는다는 뜻이 아니라 **KEGG 경로 지도의 커버리지 공백**이다. 흥미롭게도 의약품·살충제로 등록된 물질의 **`KEGG DRUG` (`D` 번호)** 엔트리를 교차 조회하면 `COMPOUND`에 없던 **명시적 대사 효소(`METABOLISM`)와 수용체 표적(`TARGET`)**을 확보할 수 있다:
- **`Piperonyl butoxide` (`D08378`)**: `METABOLISM: Enzyme: CYP2C8 [HSA:1558]` 및 `TARGET: NR1C3 (PPARG) [HSA:5468; hsa04152]` 명시.
- **`Permethrin` (`D00500`)**: `TARGET: GABR [HSA:2554..2566] -> hsa04727 (GABAergic synapse)` 명시.
- **`Haloperidol` (`D00136`)**: `TARGET: DRD2 [HSA:1813; hsa04728]` 및 **`METABOLISM: Enzyme: CYP2D6 [HSA:1565], CYP3A4 [HSA:1576]`** 명시.
- **`Diazepam` (`D00293`)**: `TARGET: GABR [HSA:2554..2566; hsa04727]` 및 **`METABOLISM: Enzyme: CYP2C19 [HSA:1557], CYP3A4 [HSA:1576]`** 명시.
- **`Clozapine` (`D00283`) 및 `Fentanyl` (`D00320`)**: 각각 `METABOLISM: Enzyme: CYP1A2 [HSA:1544], CYP3A4 [HSA:1576]` 및 `TARGET: OPRM1 [HSA:4988]; METABOLISM: Enzyme: CYP3A4 [HSA:1576]` 명시.

---

## 9.4 10-2주차 Reactome Release 98 분석: 생화학 반응의 역할 분해와 3대 DB 통합 완성
마지막으로 Reactome Release 98 ContentService API(`https://reactome.org/ContentService`)를 통해 20개 표적 유전자(`data/w10_2_reactome_official_evidence_rows.csv`)와 16개 화학물질(`data/w10_2_reactome_chemical_coverage.csv`, **그림 7**)의 단위 반응 역할(`Input → Catalyst [Member vs. CandidateSet] → Output`)을 규명하였다:

1. **수업 실습 반응 `R-HSA-211948`의 역할 분해 및 `CandidateSet` 구분 원칙**:
   - 수업 실습 반응인 **`R-HSA-211948` (*CYP3A4 can N-demethylate loperamide*, 검토 등급 `5/5`, `PMID 15365656`)**은 기질(`LPAM + NADPH + O2 + H+`)을 촉매 엔티티 **`R-HSA-3229233` (*Cytochrome P450 [CYPIIIA4 based]*)**을 통해 생성물(`DLOP + NADP+ + H2O`)로 전환한다.
   - 촉매 집합 `R-HSA-3229233` 내부를 분해하면 실제 간 마이크로솜 실험으로 검증된 **확정 구성원(`Member`)은 `CYP3A4` (`UniProt P08684`) 단 1종**이며, 함께 묶인 `CYP3A5`, `CYP3A7`, `CYP3A43`은 활성부위 서열 유사성(Sequence homology)만으로 추론된 **후보(`Candidates`)**이다. 또한 로페라마이드는 역할 파싱을 위한 예시(`CONTEXT ONLY`)일 뿐 프로젝트 후보 물질이 아니며, 프랄레스린과 PBO는 Reactome 검색 결과가 **`0건 (no entry, 2026-11-11 조회)`**이므로 이 반응을 근거로 *"CYP3A4가 프랄레스린을 제거한다"*고 주장해서는 안 된다.
2. **KEGG에서 누락되었던 2가지 핵심 반응(`POR` 전자전달 및 `SCN1A/2A/9A` 나트륨 유입)의 Reactome 복원**:
   - **`POR` 전자전달 반응 복원 (`R-HSA-76494`)**: 상위 계층 `Metabolism (R-HSA-1430728) > Biological oxidations (R-HSA-211859) > Phase I (R-HSA-211945) > Cytochrome P450 (R-HSA-211897)` 아래에 **`R-HSA-76494` (*POR reduces CYP450:Fe3+ to CYP450:Fe2+*, `PMID 12381719`)** 반응이 독립 이벤트로 큐레이션되어 있다. 여기서 `POR`(`UniProt P16435`, `R-HSA-59988`)는 `NADPH`의 전자를 산화형 시토크롬 P450 철 이온($\text{Fe}^{3+} \rightarrow \text{Fe}^{2+}$)으로 전달하는 확정 촉매(`Member`)로서, W9-2 `STRING`의 `CYP3A4–POR`(`0.979`) 파트너십과 W10-1 `KEGG`의 `hsa:5447` 누락(`0 maps`)을 완벽하게 이어준다.
   - **전압의존성 나트륨 통로 탈분극 반응 복원 (`R-HSA-5576895`)**: KEGG에서 나트륨 통로 탈분극 반응 지도가 없었던 `SCN1A`(`P35498`), `SCN2A`(`Q99250`), `SCN9A`(`Q15858`)는 Reactome의 `Phase 0 - rapid depolarisation (R-HSA-5576892)` 경로 내부 반응인 **`R-HSA-5576895` (*SCNAs:SNCBs transport Na+ from extracellular region to cytosol*, `PMID 1309946`)**에서 세포 외 $\text{Na}^+$를 세포질로 유입시키는 확정 촉매 복합체(`SCNAs:SNCBs`)로 정의되어 피레스로이드 신경독성의 정확한 생화학적 작용점을 제공한다.
3. **시냅스 신경독성 및 향정신성 약물-수용체 직접 결합 반응 규명**:
   - **시냅스 신경전달 및 클로스트리디움 신경독소 절단 반응**: $\text{GABA}_\text{A}$ 오량체 염소 이온 유입 반응인 **`R-HSA-975340`**(*GABR heteropentamers:GABA transport $\text{Cl}^-$*), 아세틸콜린 합성·분해 및 억제제 결합 반응인 **`R-HSA-264622`**(`CHAT`), **`R-HSA-372519`**(`ACHE`), **`R-HSA-9634834`**(*ACHEIs bind ACHE*), 그리고 교수님의 STRING 시연 경로(`R-HSA-168799`) 내부에서 보툴리눔·파상풍 독소 프로테아제가 SNARE 기질을 절단하는 **`R-HSA-194818`**(*botA LC cleaves target cell SNAP25*) 및 **`R-HSA-5228578`**(*tetX LC cleaves target cell VAMP2*) 반응을 완결성 있게 확보하였다.
   - **살충제(`0건`) 대비 향정신성·마약성 약물의 Reactome 반응 커버리지**: 살충제 7종은 Reactome에 엔트리가 없으나(`2026-11-11` 공백 기록), 복합 노출 상대인 향정신성·INCB 약물들은 **`Haloperidol`**(`R-HSA-9654054`: *DRD2 antagonist drugs bind to DRD2*), **`Diazepam`**(`R-HSA-975340`: *GABR $\text{Cl}^-$ transport*), **`Fluoxetine`**(`R-HSA-9714415`: *SLC6A4 binds TCAs and SSRIs*), **`Clozapine`**(`R-HSA-390846`: *D2D3,4 bind to DA*), **`Morphine`**(`R-HSA-167427`: *Opioid dissociates from MOR*) 등 명시적 표적 결합 반응이 등재되어 있어 교차 도메인 상호작용 추론의 신뢰도를 높인다.
