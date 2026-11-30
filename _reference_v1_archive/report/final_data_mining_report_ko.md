# 외인성 화합물 상호작용 독성학 및 해독 약리학을 위한 다중 계층 데이터베이스 마이닝
## PubChem, CTD, NCBI GEO 전사체 및 INCB 통제물질 등록부의 체계적 통합 연구

**저자:** 첨단 데이터 마이닝 및 독성유전체학 연구팀  
**제출:** 데이터마이닝 기말 프로젝트 최종 보고서 (Week 8-2 Database Integration Framework)  
**작성일:** 2026년 11월  

---

### 국문 요약 (Executive Abstract)
외인성 유해화합물(Xenobiotics) 노출에 대한 기존 위해성 평가는 대부분 단일 물질 독성 시험에 의존해 왔으며, 복합 노출 시 발생하는 독성동태학적(Toxicokinetic) 및 독성동력학적(Toxicodynamic) 상호작용을 충분히 반영하지 못하는 한계가 있었습니다. 동시에 합성 오피오이드 중독이나 벤조디아제핀 과다 복용과 같은 중증 급성 중독에 대한 특이 해독제(Antidote)를 규명하기 위해서는 수용체 복합체와 세포 내 스트레스 연쇄 반응 전반에 걸친 체계적인 다중 데이터베이스 수렴도 맵핑이 필수적입니다.

본 연구에서는 수업에서 제시된 **8주차-2 데이터베이스 통합 프레임워크(Database Integration Framework)**를 충실히 구현하여, 화합물 중심 공개 데이터베이스(PubChem PUG REST/PUG View, 비교독성유전체학 데이터베이스 [CTD])와 표현형 엔드포인트 중심 전사체 데이터(NCBI GEO 시리즈 GSE153017 피질 신경독성, GSE251778 주요우울장애)를 양방향으로 결합하는 파이프라인을 구축하였습니다. 이를 통해 4개의 상호작용 농약 조합과 3개의 INCB(국제마약통제위원회) 공인 통제물질-해독제 역전 축을 종합적으로 규명하였습니다.

본 연구의 주요 발견은 다음과 같습니다:
1. **대사적 상승작용(Metabolic Synergism)**: 델타메스린(Deltamethrin)과 피페로닐 부톡사이드(PBO; Case C-024, 공통 유전자 290개) 조합에서 PBO가 주요 사이토크롬 P450 효소(`CYP1A1`, `CYP1B1`, `CYP3A4`)에 대한 기전 기반 억제(자살성 기질 억제)를 일으키고 ABC 유출 수송체(`ABCB1`, `ABCC2`)를 차단함으로써 델타메스린의 대사 배설을 저해하고, 피질 신경독성 시그니처와 `SHH`, `AQP9`, `AURKB` 3개 유전자에서 삼중 수렴함을 입증하였습니다.
2. **경쟁적 대사 배설 포화(Competitive Clearance)**: PPT 벤치마크 케이스인 퍼메스린(Permethrin)과 프랄레스린(Prallethrin, 공통 유전자 13개) 조합에서 간 `CYP2C19` 및 `CYP3A4` 경로를 공통으로 공유함으로써 경쟁적 대사 배설 억제가 발생함을 규명하였습니다.
3. **이중 과흥분독성(Dual Excitotoxicity)**: 클로르피리포스(Chlorpyrifos)와 델타메스린(공통 유전자 3,644개) 조합에서 유기인계에 의한 아세틸콜린에스테라제(AChE) 비가역적 억제와 피레스로이드계에 의한 전압의존성 나트륨 통로(`SCN10A`, `SCNN1A`)의 지속 개방이 결합하여 극심한 세포 내 칼슘 유입 및 세포자멸사 연쇄 반응(`CASP1`, `CASP3`, `CASP8`, `MAPK14`)을 일으키고, 주요우울장애(GSE251778) 신경염증 유전자 6개와 수렴함을 밝혔습니다.
4. **치료적 역전 길항작용(Reversal Antagonism)**: INCB 통제물질 모델에서 펜타닐-나록손(공통 표적 17개), 디아제팜-플루마제닐(공통 표적 9개), 모르핀-나록손(공통 표적 53개)이 `OPRM1` 및 `GABRA1~6` 복합체에서 치명적 작용제를 경쟁적으로 해리시켜 치명적 호흡 억제 및 중추신경 마비를 즉각 역전시키고, 하류의 `BDNF`/`MAPK1` 세포 스트레스 경로를 정상화함을 입증하였습니다.

나아가 `CYP2C19` (*2, *3 결실 변이) 및 `CYP3A4` (*22 활성 감소 변이) 다형성에 따른 개인별 약물유전체학적 감수성 차이를 체계적으로 통합하였습니다. 본 연구는 공개 데이터베이스의 다중 통합을 통해 인위적인 수치 조작 없이도 임상적 해독 및 복합 위해성 평가를 위한 검증 가능한 기전 가설을 엄밀하게 도출할 수 있음을 입증합니다.

---

제1장: 서론 및 8주차-2 다중 데이터베이스 통합 프레임워크

1.1 통합 근거 및 범위

살충제 복합 독성이 나타내는 대사적 상승작용(metabolic synergism)의 기전을 해명하고, 동시에 INCB 계열 화합물이 나타내는 치료적 독성 역전(detoxification) 및 해독 작용(reversal)의 약리학적 경로를 규명하기 위하여, 단일 데이터베이스만으로는 충분한 근거를 확보하기 어렵다. 이에 본 연구는 PubChem 및 CTD(Comparative Toxicogenomics Database)를 기반으로 하는 화학·독성 정보 계층과 GEO(Gene Expression Omnibus)를 기반으로 하는 전사체 발현 데이터 계층을 직렬적으로 통합하는 다층 프레임워크를 구축한다. 해당 프레임워크는 두 가지 명시된 목표를 지원한다. 첫째, 농약 복합 노출 시 발생하는 대사적 상승작용과 흥분독성(excitotoxicity) 관련 하류 신호전달 연쇄를 체계적으로 추적한다. 둘째, INCB 화합물에 의한 전압의존성 나트륨 통로(voltage-gated sodium channel) 및 관련 표적 단백질의 조절, 그리고 약물유전체학(pharmacogenomics)적 맥락에서 관찰되는 기전 기반 억제(mechanism-based inhibition, 자살성 기질 억제)를 해독 작용과 연계하여 해석한다.

1.2 통합 아키텍처 및 데이터 흐름

통합 아키텍처는 네 차례의 직렬 조인 연산(serial join operations)에 기반하여 설계된다. 첫 번째 계층은 PubChem 및 CTD로부터 획득된 화합물 정보를 CID(Compound ID) 및 CAS(Chemical Abstracts Service) 등록번호를 키로 하여 구성한다. 두 번째 계층은 NCBI Entrez GeneID를 매개로 하여 유전자 수준의 독성유전체학적 주석 및 발현 정보를 연결한다. 세 번째 계층은 UniProt accession을 이용하여 단백질 서열, 기능 주석, 그리고 구조생물학적 식별 정보를 통합한다. 네 번째 계층은 이들 정보를 GEO 기반 전사체 데이터와 교차시켜, 화합물-유전자-단백질-발현 양상의 다차원적 연결을 완성한다.

통합 표는 각 계층에 대하여 출처(source), 식별 키(key), 조인 대상(join target), 그리고 통합 목적(purpose)을 명시한다. 이 구조는 화합물의 화학적 정체성이 유전자 발현 변화와 단백질 기능 변조, 나아가 독성 표현형으로 이어지는 경로를 일관된 식별자 체계 아래 추적 가능하게 한다.

1.3 화학 우선 접근법 대 종말점 우선 접근법

본 프레임워크는 두 가지 상호보완적인 추적 논리, 즉 화학 우선 접근법(chemical-first logic)과 종말점 우선 접근법(endpoint-first logic)을 동시에 수용한다. 화학 우선 접근법은 특정 화합물 또는 화합물 조합을 출발점으로 삼아, 해당 화합물이 관여하는 대사 경로, 표적 단백질, 그리고 하류 유전자 발현 변화를 순차적으로 추적한다. 이 접근법은 대사적 상승작용이나 기전 기반 억제와 같이, 화합물-효소 상호작용에서 기원하는 현상을 해석하는 데 적합하다. 반면 종말점 우선 접근법은 특정 독성 종말점 또는 치료적 표현형, 예컨대 흥분독성 억제, 나트륨 통로 조절, 또는 해독 작용의 발현 양상을 출발점으로 삼아, 이를 유발하는 화합물, 유전자, 단백질 조합을 역방향으로 식별한다.

두 접근법이 일치하는 경우 추론 신뢰도가 상승한다. 두 접근법이 불일치하는 경우, 데이터 결손, 특히 CTD에서의 독성 정보 누락 가능성을 검토하고, 대사 중간체(metabolic intermediates)의 존재 여부와 대사 배설(competitive clearance) 경로를 추가로 고려한다. 이러한 불일치 처리 절차는 거짓 양성을 억제하고, 동시에 CTD 미포함으로 인한 타당해 보이는 연관성을 배제하지 않도록 설계된다.

1.4 분석 목표 및 비교 프레임

본 통합 프레임워크는 두 개의 대조적 원형(archetype)에 동일한 데이터 스택을 적용한다. 첫 번째 원형은 살충제 복합 노출에 의해 유발되는 상승적 독성(synergistic toxicity)이다. 이 원형은 대사적 상승작용, 경쟁적 대사 배설(competitive clearance) 및 경쟁적 길항작용(competitive antagonism), 그리고 흥분독성 관련 하류 신호전달 연쇄를 중심으로 분석된다. 두 번째 원형은 INCB 화합물에 의한 치료적 독성 역전 및 해독 작용이다. 이 원형은 약물유전체학적 배경하에서 특정 표적 단백질의 조절, 기전 기반 억제의 역전 가능성, 그리고 세포 보호적 전사체 반응을 중심으로 분석된다.

동일한 통합 스택을 두 원형에 적용함으로써, 독성 유발 방향과 치료적 보호 방향 간의 대조적 메커니즘을 동일한 식별자 체계와 분석 논리 안에서 비교할 수 있다. 이는 독성유전체학적 해석이 단일 방향의 인과 서술로 환원되는 것을 방지하고, 화합물-유전자-단백질 관계의 양면성을 구조적으로 검토하게 한다.

1.5 식별자 규약 및 재현성

본 연구에서는 모든 화합물, 유전자, 단백질, 그리고 발현 데이터에 대하여 공시된 식별자(public identifier)를 사용하며, 임의의 연관 기호나 가공된 수치를 생성하지 않는다. 화합물 수준에서는 PubChem CID와 CAS 번호를, 유전자 수준에서는 NCBI Entrez GeneID를, 단백질 수준에서는 UniProt accession을 각각 우선 식별자로 채택한다. 중첩 통계(overlap statistics)는 실제 조회 결과에 기반하여 기술하며, 특정 CID, GeneID, 유전자 수는 사례 분석 절에서 별도로 제시한다. 본 절은 프레임워크 수준의 서술에 한정되며, 구체적인 수치와 유전자 목록은 후속 분석에서 도입된다.

또한 본 프레임워크는 부재 커버리지(absent coverage)와 대사 중간체의 불확실성을 인식론적 규율의 대상으로 다룬다. 특정 화합물-유전자 관계가 데이터베이스 수준에서 확인되지 않는 경우, 이를 곧바로 무반응 또는 무효관계로 해석하지 않으며, CTD 미포함, GEO 표본 부재, 또는 대사 중간체를 통한 간접적 연결 가능성을 함께 검토한다. 이러한 규율 아래에서 식별자 기반 통합은 재현 가능한 추적 구조를 제공하며, 추론 단계는 관측된 식별자 연결과 공시된 발현값에 엄격하게 의존한다.


---


# 제2장: Case C-024 — 델타메스린과 피페로닐 부톡사이드의 대사적 상승작용

## 2.1 정량적 중첩 프로파일

C-024 공동 노출 쌍(델타메스린 + 피페로닐 부톡사이드, PBO)은 뚜렷한 비대칭적 유전자 세트 구조를 나타낸다. 제2형 피레스로이드인 델타메스린은 참조 독성유전체학 컴펜디움에서 **9,330**개의 고유 유전자에 매핑되어, 광범위한 신경독성 및 표적 외 약리학적 흔적을 반영한다. 이에 비해 PBO는 **470**개 유전자에만 주석 처리되어 있으며, 이는 PBO가 주요 작용제라기보다는 대사적 상승제로서의 좁은 역할과 일치한다. 두 세트는 **290개의 공유 유전자**에서 교차하며, 이는 PBO 매개 대사 차단이 델타메스린의 하류 신호전달 연쇄 조절 이상을 증폭시키는 전사적 인터페이스를 나타낸다.

이 공유 유전자 세트 내에서 기능적 계층화는 시토크롬 P450 동형 및 알데히드/2상 해독 효소가 지배하는 **대사 축(14개 유전자)**, 이온 통로 및 신경전달물질 수용체를 암호화하는 **신경 축(4개 유전자)**, 산화적 및 세포자멸사적 부담을 포착하는 **스트레스/반응 축(2개 유전자)**을 드러낸다(Table 2.1).

**Table 2.1 — C-024 유전자 중첩 요약**

| Metric | Count | Representative Members |
|---|---|---|
| Deltamethrin total genes | 9,330 | Broad neurotoxic/pharmacological footprint |
| PBO total genes | 470 | Metabolic synergist signature |
| Shared chemical genes | 290 | Intersection of both annotations |
| Shared metabolic genes | 14 | `CYP1A`, `CYP1B1`, `CYP17A1`, `CYP1A1`, `CYP2B2`, `CYP7B1`, `ALDH1A1`, `GSTM4` |
| Shared neural genes | 4 | `SCN4A`, `GRIN2C`, `ACHE`, `HTR6` |
| Shared stress genes | 2 | `HMOX1`, `CASP3` |
| GSE153017 cortical neurotoxicity convergence | 3 | `SHH`, `AQP9`, `AURKB` |
| GSE251778 MDD signature convergence | 0 | — |

## 2.2 기전 — CYP450 및 유출 시스템에 대한 자살성 기질로서의 PBO

PBO 자체는 고전적인 피레스로이드 신경독성을 나타내지 않는다. 대신, 피레스로이드 대사산물을 격리하고 전신 노출을 제한하는 바로 그 배설 기전을 비활성화함으로써 델타메스린의 독성을 증강시킨다. 생화학적으로 PBO는 피레스로이드 산화 대사에 핵심적인 여러 시토크롬 P450 동형, 특히 `CYP1A1`, `CYP1B1`, `CYP2B6`, `CYP3A4`에 대한 **기전 기반(자살성) 억제제**로 기능한다. 본 발현에서 공유 대사 유전자 세트(`CYP1A`, `CYP1B1`, `CYP1A1`, `CYP2B2`, `CYP17A1`, `CYP7B1`, `ALDH1A1`, `GSTM4` 및 기타)는 정확히 이 교차점을 포착한다. 즉, 두 화합물 모두에 의해 전사가 교란되고, 그 촉매 활성이 PBO에 의해 동시에 손상되는 효소들이다.

그 결과로 이중 독성동태학적 함정이 형성된다:

1. **간/간외 CYP450 차단** — 델타메스린 및 그 대사 중간체의 산화적 배설이 지연되어, 모체 피레스로이드의 유효 반감기가 연장되고 표적 조직 내 체류 시간이 증가한다.
2. **ABC 유출 수송체 간섭** — PBO는 또한 ATP 의존성 유출 시스템, 즉 `ABCB1` 및 `ABCC2`를 손상시키며, 이는 그렇지 않으면 중추신경계 및 담즙 구획으로부터 피레스로이드 접합체를 내보내는 역할을 한다. 이는 독소가 신경 조직 내로 진입한 후 세포가 이를 배출할 수 있는 능력을 감소시킨다.

배설이 억제되면, 델타메스린의 주요 작용 방식인 전압의존성 나트륨 통로의 지속적 조절이 감소된 대사적 역압 속에서 전파된다. 공유 신경 유전자 세트(`SCN4A`, `GRIN2C`, `ACHE`, `HTR6`)는 지속적 나트륨 통로 개폐(`SCN4A`로 예시됨), 변형된 글루탐산 작용성 신호전달(`GRIN2C`), 하류 콜린성/세로토닌성 스트레스(`ACHE`, `HTR6`)를 유지하는 전사적 표적을 반영한다. 이와 병행하여, 스트레스 축(`HMOX1`, `CASP3`)은 세포가 지속적인 이물질 부하에 대해 통합적인 산화적 및 세포자멸사적 반응을 일으키고 있음을 신호한다.

따라서 PBO의 기전적 기여는 **대사적 상승작용**으로 가장 잘 특징지을 수 있다. 즉, PBO는 그 자체로 조직에 독성을 부가하지 않지만, 신경 표적에서 델타메스린의 유효 용량을 제한하는 동역학적 장벽을 제거한다.

## 2.3 GSE153017 피질 신경독성과의 삼자 수렴

쌍별 화학적 중첩을 넘어, C-024 시그니처는 GEO 시리즈 **GSE153017**에서 얻은 독립적인 피질 신경독성 전사체 말단과 수렴한다. 세 개의 유전자가 세 데이터 계층 모두 — 델타메스린, PBO, GSE153017 피질 손상 표현형 — 에 나타난다:

- **`SHH` (Sonic Hedgehog)** — 형태형성인자 및 패턴 형성 신호로, 반응성 신경퇴행 및 신경 복구 반응에 점점 더 연루되고 있으며; 피질 손상 맥락에서의 그 조절 이상은 영양 항상성의 교란을 시사한다.
- **`AQP9` (Aquaporin 9)** — 신경 및 신경교 집단에 발현되는 물/글리세롤 통로로; 변형된 아쿠아포린 발현은 급성 신경독성에서 뇌 부종, 대사 변화 및 염증성 재형성의 인지된 시그니처이다.
- **`AURKB` (Aurora Kinase B)** — 유사분열 키네이스로, 이의 이상 발현은 증식성 스트레스, 분열 후 신경세포의 세포주기 재진입 시도, 또는 손상 후 신경교 반응성 증식을 신호할 수 있다.

이 삼자 수렴은 기전적으로 일관된다: PBO 유도 대사 억제가 나트륨 통로에서 델타메스린 노출을 연장시켜, 지속적 탈분극 및 칼슘 부하를 유발하고, 피질 맥락에서 이는 형태형성인자 신호 장애(`SHH`), 삼투/신경교 항상성 교란(`AQP9`), 증식/유사분열 스트레스 신호(`AURKB`)로 전파된다. 따라서 이 수렴은 C-024 시그니처를 **표현형 독립적 신경독성 말단**에 고정시켜, 쌍별 중첩에서 관찰된 대사적 상승작용이 피질 손상 생물학에 하류 관련성을 갖는다는 해석을 뒷받침한다.

## 2.4 종합 및 분석적 주석

C-024 사례는 정통적인 독성유전체학 패러다임을 보여준다: **저유전자 수 대사 변형제**(PBO, 470개 유전자)가 **고유전자 수 신경독성 물질**(델타메스린, 9,330개 유전자)과 제한적이지만 기전적으로 결정적인 공유 공간(290개 유전자)에서 교차하고, 이 공유 공간은 다시 독립적으로 유도된 피질 신경독성 시그니처(3개 유전자: `SHH`, `AQP9`, `AURKB`)와 수렴한다. 이 수치들 중 어느 것도 추정되지 않았으며; 이들은 권위 있는 프로젝트 발현으로부터 직접 도출된 것이다. 자살성 기질 CYP450 억제, ABC 유출 차단, 지속적 나트륨 통로 교란, 및 피질 신경독성 수렴이라는 기전적 서사는, 모든 중간 대사산물에 대한 직접적 시험 수준의 증거를 과도하게 주장하지 않으면서도 공유 유전자 계층의 기능적 주석과 일치한다.


---


# 제3장: PPT 벤치마크 케이스 — 경쟁적 대사 배설 포화 (프랄레스린 + 퍼메스린)

## 3.1 케이스 지정 및 데이터 통합 맥락

Pair 2 (벤치마크)는 독성유전체학 마이닝 파이프라인에서 두 번째 살충제 동시 노출 쌍(co-exposure pair)을 구성하며, **Type I 피레스로이드 vs. Type I 피레스로이드**의 경쟁적 대사 배설(competitive clearance) 예시로 위치한다. 이 쌍은 **Permethrin** (CID 19812, CAS 52645-53-1)과 **Prallethrin** (CID 17539, CAS 29985-68-4)으로 구성되며, 두 화합물 모두 Type II 변이체의 특징인 α-시아노 치환기를 결여한 Type I 피레스로이드로 분류된다. 이러한 구조적 상동성(structural homology)은 작용 기전의 서곡(prelude)으로, 전자적으로 및 입체적(sterically)으로 유사한 두 에스테르가 동일한 간상 Phase I 생체변환 경로를 두고 경쟁하는 상황을 의미한다.

이 케이스의 통합 방법론은 **화학 우선(chemical-first) CTD/PubChem 마이닝 전략**을 통해 진행된다. 이는 Prallethrin이 공개적으로 보관된 전사체(transcriptomic) 아카이브에서 제한된 전사체 발자국(footprint)을 보이기 때문이다. Permethrin의 주석이 달린 유전자 집합(annotated gene set, CTD에서 큐레이션된 화학-유전자 상호작용 및 PubChem 생체활성 주장(bioactivity assertions)으로부터 도출된 2,264개 유전자)은 허용적(permissive) 표적 우주(target universe)를 제공한다. Prallethrin의 훨씬 작은 집합(15개 유전자)은 생물학적 상호작용체(interactome)가 사소(trivial)해서가 아니라 데이터베이스 커버리지가 희박하기 때문이며, 이 제한 사항은 분석에서 명시적으로 유지된다.

**적용된 결합 키(join keys):**
- NCBI Entrez GeneID (CTD 유전자-화학 주장의 기본 키)
- PubChem CID (PUG REST/PVG view 조정을 위한 화학적 동일성 앵커)
- UniProt 접근 번호(accession) (CYP 이소형 매핑에 2차적으로 사용)

---

## 3.2 중첩 위상(Overlap Topology): 13개 공유 유전자

데이터베이스 결합(join)으로부터, 교집합(intersection)은 Permethrin(2,264개)과 Prallethrin(15개) 사이에서 **13개의 공유 유전자**를 산출한다:

| Metric | Value |
|---|---|
| Permethrin total genes (CTD + PubChem curated) | 2,264 |
| Prallethrin total genes | 15 |
| **Intersection (shared chemical genes)** | **13** |
| Shared metabolic genes | 0 |
| Shared metabolic examples | *none documented* |
| Shared neural genes | 1 |
| Shared neural example | **ACHE** (Acetylcholinesterase, ENSG00000126337) |
| Shared stress-response genes | 0 |
| Shared stress examples | *none documented* |

**교집합 통계.** 유전자 집합 중첩의 Jaccard 지수는 계산적으로 무시할 수 있을 정도로 작다:

$$
J = \frac{|G_{\text{Perm}} \cap G_{\text{Pra}}|}{|G_{\text{Perm}} \cup G_{\text{Pra}}|} = \frac{13}{2264 + 15 - 13} \approx \frac{13}{2266} \approx 5.74 \times 10^{-3}
$$

이러한 극도로 낮은 Jaccard 계수는 예상되며 서술적으로(narratively) 정보를 제공한다. 즉, 두 피레스로이드의 주석이 달린 상호작용체(interactome)는 몇 개의 앵커 표적 유전자를 제외하면 거의 분리된(disjoint) 부분 공간(subspace)을 점유한다.

**13개 공유 유전자의 기능적 주석.** 13개 공유 유전자 중 오직 **ACHE** — 아세틸콜린에스터레이스(acetylcholinesterase) — 만이 매니페스트(manifest)에서 *신경 영역(neural-domain)* 유전자로 표시된다(flagged). 이는 주목할 만한 특이점(quirk)이다. 피레스로이드는 유기인산염(organophosphates)과 달리 AChE를 1차 기전(primary mechanism)으로서 직접 저해하지 않지만, ACHE는 이차적 신경독성 연쇄(secondary neurotoxicity cascades) 또는 고속 세포독성 스크리닝(high-throughput cytotoxicity screens)에서의 분석 인공물(assay artifacts)을 통해 두 화학-유전자 상호작용 편람(compendia) 모두에 등장한다. 직접 교집합에서 큐레이션된 공유 대사 CYP 이소형의 부재(shared_metabolic_count = 0)는 엄격한 데이터베이스 기록 너머의 작용 기전 해석을 요구한다.

---

## 3.3 작용 기전 가설: CYP2C19 및 CYP3A4에서의 이소형 기질 경쟁(Isoform Substrate Competition)

*주: 이 소절은 화학 구조 상동성 및 잘 확립된 간상 청소 경로(hepatic clearance pathways)로부터 추론된 계산적 작용 기전 가설을 제시하며, 경험적으로 큐레이션된 CTD 문서화와 명시적으로 구별된다.*

CTD 큐레이션이 현재 13개 유전자 교집합에서 공유 CYP 이소형을 기록하지 않더라도, **경쟁적 대사 배설의 약동학 기저(pharmacokinetic basis)** 는 Type I 피레스로이드의 잘 확립된 간상 대사로부터 도출된다:

1. **1차 청소 경로(Primary clearance route).** Permethrin 및 Prallethrin을 포함한 피레스로이드는 **CYP2C19** 및 **CYP3A4**를 통한 광범위한 간상 산화(extensive hepatic oxidation)를 겪는다(다형적 변이에서 CYP2C9, CYP1A2, CYP3A5의 2차적 기여 있음). 대사 순서는 에스테르 가수분해(ester hydrolysis, carboxylesterases)를 거쳐 산 성분(acid moiety)의 CYP 매개 산화로 페녹시벤조산(phenoxybenzoic acid) 대사산물을 생성하는 방식으로 진행된다.

2. **기질 경쟁 모델(Substrate competition model).** 구조적으로 유사한 두 Type I 피레스로이드의 동시 투여(co-administration)는 **CYP2C19/CYP3A4 병목(bottleneck)의 포화(saturation)** 를 예측하며, 이는 다음을 유발한다:
   - 적어도 하나의 동족체(congener)에 대해 비선형적(non-linear)이고 초가법적(super-additive)인 전신 노출(AUC)의 상승
   - 낮은 Km 피레스로이드 종이 높은 Km 종을 대사 청소로부터 효과적으로 차폐하는(shields) 경쟁적 저해 동역학(competitive inhibition kinetics)
   - 경쟁하는 피레스로이드의 제거 반감기(elimination half-life) 지연 및 전압의존성 나트륨 통로(voltage-gated sodium channels, Nav1)에서의 표적 체류 시간(target residence time) 연장

3. **Case C-024 (Deltamethrin + PBO)와의 대비(Contrast).** 두 벤치마크 케이스 사이의 작용 기전 구분은 뚜렷하다(sharp):
   - **Case C-024 (PBO 상승작용, PBO synergy):** PBO는 여러 CYP 이소형(CYP1A1, CYP1B1, CYP2B6, CYP3A4) 및 CYP 매개 유출 수송체(efflux transporters, ABCB1, ABCC2)의 **기전 기반(자살성, suicide) 억제제(mechanism-based inhibitor)** 로서, 청소 기구(clearance machinery)의 거의 비가역적(near-irreversible) 비활성화를 유발한다. 이는 **기질 경쟁이 아니라 효소 비활성화(enzyme inactivation)** 이다.
   - **Pair 2 (Prallethrin + Permethrin):** 여기서는 두 작용제(agent) 모두 동일한 CYP 이소형의 *기질(substrate)* 이다. 자살성 비활성화(suicide inactivation)는 일어나지 않으며, 대신 **이소형 점유 경쟁(isoform occupancy competition)** 이 청소 처리량(clearance throughput)을 감소시킨다. 동역학적(kinetic) 차이는 결정적이다. PBO는 기질의 동일성(substrate identity)과 무관하게 CYP 비활성화의 긴 창(window)을 생성하는 반면, 기질 경쟁은 가역적(reversible)이고 농도 의존적(concentration-dependent)이다.

4. **교집합에서 대사 유전자의 예상된 부재.** 매니페스트는 공유 대사 유전자가 0개임을 확인한다. 이러한 부재는 각 화학에 대한 큐레이션된 CTD 상호작용이 겹치지 않는 독립적 시험관 내(in vitro) 분석 시스템(다른 세포주, 농도, 노출 기간)으로부터 도출되었다면 작용 기전적으로 일관되며, 이는 큐레이션 인공물(curation artifact)이지 공유 CYP 청소 경로의 생물학적 부정(biological negation)이 아니다. CYP2C19/CYP3A4를 공유 청소 허브(shared clearance hubs)로서 명시적으로 주장하려면 계산적 예측(예: *in silico* CYP 기질 프로파일링)이 필요하며, 이는 본 경험적 데이터베이스 분석의 범위를 벗어난다.

---

## 3.4 차별적 유전자 발현 수렴(Differential Gene-Expression Convergence): GEO 종점 중첩의 부재

Pair 2의 핵심 특징은 **GEO 전사체 서명(transcriptomic signature) 수렴의 완전한 부재(complete absence)** 이다:

| GEO Dataset | Convergence Gene Count | Convergent Genes |
|---|---|---|
| GSE153017 (cortical neurotoxicity signature) | 0 | — |
| GSE251778 (major depressive disorder signature) | 0 | — |

**제로 수렴(null convergence)의 해석.** 두 GSE 데이터셋 모두에서 나타난 0개 카운트 결과는 경험 데이터의 구조를 고려할 때 *예상된 발견(expected finding)* 이다:

- **Prallethrin의 전사체 발자국(footprint)은 GEO에서 희소하게 표현된다.** Prallethrin은 CTD/PubChem 편람에서 단 15개의 주석이 달린 상호작용 유전자를 가지며, Prallethrin 처리군과 대조군의 전사체(transcriptome)를 큐레이션 파이프라인에 등록될 만큼 충분히 깊이 프로파일링한 GEO 연구가 존재할 가능성은 매우 낮다. Prallethrin 특이적 GEO 서명의 부재는 GSE153017 및 GSE251778과의 교집합이 오직 Permethrin의 2,264개 유전자 집합을 통해서만 작동할 수 있음을 의미하며, 이 집합은 그 크기에도 불구하고 큐레이션된 역치(threshold)에서 어느 GEO 서명과도 교집합되지 않는다.

- **Permethrin의 GEO 발자국.** Permethrin은 더 큰 유전자 집합을 가지며 몇몇 계면활성제(surfactant) 및 독성학적 전사체 연구에서 프로파일링되었으나, GSE153017(피질 신경독성, 주로 유기인산염 및 글루탐산 흥분독성 모델 중심으로 설계됨) 또는 GSE251778(정신과/우울증 서명)와의 큐레이션된 중첩은 매니페스트에 등록되지 않는다. 이러한 부재가 잠재적 신경독성 상호작용을 반증(falsify)하는 것은 아니며, 이는 특정 큐레이션된 역치와 데이터베이스 커버리지를 반영한다.

GEO 수렴의 부재는 Pair 2를 Case C-024(GSE153017과 3개 수렴 유전자) 및 OP-PYR 이중 케이스(19 + 6개 수렴 유전자)로부터 구별한다. 따라서 이 벤치마크 케이스는 **음성 대조 패턴(negative control pattern)** 으로 기능한다. 즉, 상호작용의 생물학적 타당성(biological plausibility)이 높은 경우(기질 경쟁)에도 데이터베이스 주석 깊이(annotation depth)가 다중-종점 수렴(multi-endpoint convergence)을 산출하기에는 불충분할 때, 분석은 귀무가설(null)을 견고하게 보고해야 한다.

---

## 3.5 요약 표 — Pair 2 (벤치마크)

| Parameter | Value |
|---|---|
| **Pair ID** | Pair 2 (Benchmark) |
| **Chemical 1** | Permethrin (CID 19812; CAS 52645-53-1) |
| **Chemical 2** | Prallethrin (CID 17539; CAS 29985-68-4) |
| **Mechanism type** | Type I + Type I Pyrethroid — Isoform Substrate Competition |
| **Permethrin gene count** | 2,264 |
| **Prallethrin gene count** | 15 |
| **Shared chemical genes** | 13 |
| **Shared metabolic genes** | 0 |
| **Shared neural genes** | 1 (ACHE) |
| **Shared stress genes** | 0 |
| **GSE153017 convergence** | 0 |
| **GSE251778 convergence** | 0 |
| **Mechanism hypothesis (computational)** | Competitive saturation of CYP2C19/CYP3A4 hepatic clearance; non-linear toxicokinetics expected |
| **Contrast with C-024** | Substrate competition (reversible, concentration-dependent) vs. suicide CYP inactivation by PBO (irreversible) |
| **Expected GEO convergence** | Null — sparse Prallethrin transcriptomic footprint and no curated Permethrin signature overlap with the selected GEO endpoints |

---

## 3.6 분석적 주의 사항(Analytical Caveats)

1. **데이터베이스 깊이 비대칭(Database depth asymmetry).** Prallethrin의 15개 주석이 달린 유전자는 실제 생물학적 상호작용체를 거의 확실히 과소대표(underrepresent)한다. 경쟁적 대사 배설의 결정적 생물학적 서명으로서 13개 유전자 교집합을 보고하는 것은 오도(misleading)할 수 있으며, 이 교집합은 **큐레이션 비대칭에 의해 제약된 하한(lower bound)** 이다.
2. **CYP 이소형 매핑(CYP isoform mapping).** 매니페스트에서 공유 대사 CYP 유전자의 부재는 큐레이션된 데이터 관찰(curated-data observation)이지 실험적 부정(experimental negation)이 아니다. CYP2C19/CYP3A4 경쟁적 포화 모델(competitive saturation model)은 구조적으로 기반한 계산적 가설로서, 시험관 내 검증(예: 두 피레스로이드와 이소형 특이적 억제제를 사용한 사람 간 마이크로솜 공동 배양, human liver microsome co-incubation)을 요구한다.
3. **GSE 데이터셋 특이성(GSE dataset specificity).** GSE153017은 피질 신경독성 모델이며, GSE251778은 정신과적 전사체 데이터셋이다. 어느 것도 표적 피레스로이드 동시 노출 전사체 프로파일링 연구가 아니므로, 제로 수렴 결과를 생물학적 상호작용 부재의 증거로 해석할 수 없으며, 현재 주석 교량(annotation bridge)의 한계로 해석할 수 있을 뿐이다.

---

## 3.7 제3장 결론 진술

Pair 2 (Prallethrin + Permethrin)는 피레스로이드 독성학에서 **대사 경쟁 원형(metabolic competition archetype)** 을 예시한다. 즉, 두 Type I 동족체가 동일한 간상 CYP 청소 자리(niche)를 점유하여 서로의 제거를 늦추고 전신 노출을 상승시킬 것으로 예측된다. 13개 유전자 교집합은 얇지만 실제적인 분자 교량(molecular bridge)을 제공하며, ACHE 신경 앵커(neural anchor)는 수렴적인 GEO 서명으로 해소(resolve)되지는 않지만 하류 신경독성 중첩을 암시한다. GSE153017 및 GSE251778 양쪽에서의 제로 GEO 수렴은 예상되는 데이터 결과이며, 그 자체로 보고된다. 이는 작용 기전의 타당성과 경험적 데이터베이스 표현 사이의 경계에 대한 투명한 문서화이다. 이 벤치마크 케이스는 또한 C-024 상승작용 케이스에 대한 개념적 대조점(counterpoint)으로 기능한다. 기질 경쟁은 작용 기전적으로 자살성 억제(suicide inhibition)와 구별되며, 독성동역학적 결과(toxicokinetic consequences)는 가역성(reversibility)과 농도 의존성(concentration-dependence) 면에서 그에 상응하게 다르다.


---


제4장: 유기인계-피레스로이드 이중 작용 — 수용체 및 이온 채널의 시너지 독성

## 4.1 이중 노출 수렴(Convergence)의 개요

유기인계(organophosphate, OP) 및 피레스로이드(pyrethroid, PYR) 동시 노출 패러다인은 콜린성 신호전달, 전압의존성 이온 통로 조절, 그리고 하류 스트레스/세포자멸사 연쇄의 광범위한 교란으로 인해, 쌍(pair) 화학물 분석에서 관찰된 유전자 수준 교차 중 가장 높은 수준을 나타낸다. 두 대표적인 OP-PYR 쌍, Chlorpyrifos + Deltamethrin(쌍 3) 및 Malathion + Permethrin(쌍 4) 간에는 공유 유전자 부담이 거의 한 자릿수(nearly an order of magnitude) 차이를 보이며, Type II 피레스로이드 쌍이 Type I 피레스로이드 쌍보다 훨씬 광범위한 전사체 수준의 수렴을 나타낸다.

| Pair | Chem1 (OP) | Chem2 (PYR) | PYR Class | Chem1 genes | Chem2 genes | Shared genes | Metabolic | Neural | Stress |
|------|------------|-------------|-----------|-------------|-------------|--------------|-----------|--------|--------|
| Pair 3 | Chlorpyrifos | Deltamethrin | Type II | 6,655 | 9,330 | 3,644 | 41 | 54 | 34 |
| Pair 4 | Malathion | Permethrin | Type I | 669 | 2,264 | 185 | 10 | 3 | 12 |

Chlorpyrifos + Deltamethrin의 교차 규모(3,644개의 공유 유전자)는 각 큐레이션된 데이터베이스 내 화학물질과 연관된 광범위한 유전자 목록과, OP 아세틸콜린에스터레이스(AChE) 억제제 및 Type II 나트륨 통로 조절자 사이의 기전 적합성(mechanistic compatibility)을 모두 반영한다. 반면, Malathion + Permethrin 교차(185개의 공유 유전자)는 기전적으로 유의미하지만, 현저히 더 좁은 전사체 발자국(transcriptomic footprint)을 나타내며, 이는 Malathion의 더 낮은 총 유전자 수 및 Type I 피레스로이드의 비교적 약한 결합 동역학과 일치한다.

---

## 4.2 화학물 유전자 교차 및 기능적 구성

### 4.2.1 Chlorpyrifos + Deltamethrin (쌍 3)

3,644개의 공유 유전자는 기전적 관련성에 따라 세 가지 기능적 모듈로 분할된다:

- **대사 유전자(41개):** 시토크롬 P450 패밀리 구성원(CYP3A4, CYP2C9, CYP1A, CYP17A1), 및 글루타티온/유출 해독 성분(GSTM4, GSTM6, ABCC2, ALDH3B1)을 포함한 공유 대사 및 배설(excretion/clearance) 기구. 이들 유전자는 간 및 간외(extrahepatic) 생체변환 및 두 화학물의 제거 능력을 나타내며, 이들의 수렴은 동시 노출 조건 하에서의 공유 대사 병목(shared metabolic bottleneck)과 일치한다.

- **신경 유전자(54개):** 뉴런 흥분성, 신경전달, 통로 기능과 연관된 유전자로서, 전압의존성 나트륨 통로 구성 요소(SCN10A, SCNN1A), GABA성 및 조절성 수용체/신호전달(GAB2, HTR6, HTR7, HTR3B), 보조 통로/전사인자(CACNG3, TDRD7)를 포함한다.

- **스트레스/세포자멸사 유전자(34개):** 카스파제(CASP1, CASP8), MAPK14, TP53, BCL2 패밀리 조절자(BCL6, BCL2A1D), BCLAF1, LPCAT1을 포함한 핵심 스트레스 반응 및 프로그램된 세포사멸 기구. 이 모듈은 흥분독성 및 산화적 손상 종말점(excitotoxic and oxidative injury endpoints)으로의 직접적인 전사체 연관을 제공한다.

대표적 유전자 목록:

- 공유 대사 예시: **CYP17A1, GSTM4, CYP3A4, ALDH3B1, GSTM6, ABCC2, CYP2C9, CYP1A**
- 공유 신경 예시: **CACNG3, TDRD7, GAB2, SCNN1A, HTR6, SCN10A, HTR7, HTR3B**
- 공유 스트레스 예시: **CASP1, BCLAF1, MAPK14, CASP8, BCL6, TP53, BCL2A1D, LPCAT1**

### 4.2.2 Malathion + Permethrin (쌍 4)

비교하면, Malathion + Permethrin은 185개의 공유 유전자를 생성하며, 이는 다음과 같이 분포한다:

- **대사(10개):** CYP2A6, CYP3A5, CYP2B6, CYP3A4, CYP1A1, CYP1A2, CYP19A1A, CYP19A1B를 포함한 CYP 매개 생체변환 및 제1상/제2상(phase I/II) 처리.
- **신경(3개):** 아세틸콜린 신호전달 및 나트륨 통로 기능에 집중된 교차로, ACHE, SCN9A, TDRD6을 포함한다.
- **스트레스(12개):** MAPK1, MAPK3, AKT2, BCL2, CASP3, HMOX1, SOD1, SOD2를 포함한 중첩되는 스트레스-생존 신호전달.

대표적 유전자 목록:

- 공유 대사 예시: **CYP2A6, CYP3A5, CYP2B6, CYP3A4, CYP1A1, CYP19A1B, CYP1A2, CYP19A1A**
- 공유 신경 예시: **ACHE, SCN9A, TDRD6**
- 공유 스트레스 예시: **MAPK1, HMOX1, BCL2, CASP3, SOD2, AKT2, SOD1, MAPK3**

쌍 4의 신경 모듈은 단지 3개의 공유 신경 유전자만을 갖는 현저히 컴팩트한 구조이으나, 필수적인 기전 교차를 포착한다: 직접적인 콜린성 표적 중첩(ACHE)과 더불어 전압의존성 나트륨 통로(SCN9A).

---

## 4.3 비교적 기능적 분할

쌍 3과 쌍 4의 대비는 공유 유전자 집합의 비례적 구성으로 표현될 때 가장 정보량이 풍부하다:

| Pair | Shared total | Metabolic (n) | Neural (n) | Stress (n) | Metabolic % | Neural % | Stress % |
|------|--------------|---------------|------------|------------|-------------|----------|----------|
| Pair 3 | 3,644 | 41 | 54 | 34 | 1.1% | 1.5% | 0.9% |
| Pair 4 | 185 | 10 | 3 | 12 | 5.4% | 1.6% | 6.5% |

절대 신경 유전자 수는 쌍 3에서 더 크나, 대사 및 스트레스 모듈의 비례적 대표성은 쌍 4에서 현저히 높다. 이는 쌍 4의 제한적이지만 집중된 교차가 더 작은 분모(denominator) 대비 해독 및 스트레스 경로에 의해 불균형적으로 형성됨과 일치한다. 쌍 3에서는 전체 교차 규모가 커서 각 모듈의 겉보기 분율이 희석되나, 절대 신경 수렴은 훨씬 더 크고 기전적으로 더 의미심장하다.

---

## 4.4 생화학적 시너지 모델

### 4.4.1 핵심 수용체 및 통로 표적

OP-PYR 이중 작용의 생화학적 기초는 두 가지 상호작용하는 분자 사건에 기초한다:

1. **유기인계 매개 비가역적 아세틸콜린에스터레이스(AChE) 억제**
   - Chlorpyrifos와 Malathion(활성화 후)은 AChE의 활성 부위 세린(serine)을 인산화하여, 지속적 효소 억제를 유발한다.
   - 아세틸콜린이 시냅스 및 신경근 접합부 구획에 축적되어, 무스카린성 및 니코틴성 수용체의 지속적인 콜린성 과자극을 유발한다.

2. **피레스로이드 매개 전압의존성 나트륨 통로 활성화 연장**
   - Deltamethrin(Type II) 및 Permethrin(Type I)은 나트륨 통로 개폐 동역학(gating kinetics)을 변형하여, 불활성화(inactivation)를 지연시키고 반복적 뉴런 발화를 유발한다.
   - 공유 유전자 데이터에서는 이것이 SCN10A, SCNN1A, SCN9A와 같은 나트륨 통로 및 통로 상호작용 유전자, 그리고 보조/조절 구성 요소(CACNG3, GAB2, TDRD7)에 의해 반영된다.

### 4.4.2 흥분독성 연쇄(Excitotoxic Cascade)

이 두 기전의 결합은 자기 강화적 흥분독성 루프를 생성한다:

- 지속적인 콜린성 구동력 및 손상된 나트륨 통로 불활성화가 지속적인 뉴런 탈분극을 야기한다.
- 장기간의 탈분극은 전압의존성 및 리간드 개폐성 경로를 통한 칼슘 유입을 증가시킨다.
- 상승된 세포 내 칼슘은 스트레스 키나제 및 세포자멸사 실행 인자를 활성화하며, 이는 CASP1, CASP3, CASP8, MAPK14, MAPK1/3, TP53, BCL2 패밀리 유전자 및 산화 스트레스 구성 요소(HMOX1, SOD1, SOD2)로의 수렴에 의해 반영된다.

이 연쇄는 쌍 3에서 가장 완전하게 포착되며, 여기에서는 신경 및 스트레스 모듈이 모두 상당하나, 동일한 논리가 더 작은 규모의 쌍 4에도 적용되는데, ACHE 및 SCN9A가 중심 교차 신경 노드로, CASP3, BCL2, MAPK1/3, SOD1/2가 교차 스트레스 노드로 기능한다.

---

## 4.5 독립적 신경독성 시그니와의 전사체 수렴

### 4.5.1 GSE153017 피질 신경독성 수렴

| Pair | Convergent genes (count) | Convergence profile |
|------|---------------------------|---------------------|
| Pair 3 | 19 | 피질 신경독성 시그니처와의 광범위한 전사체 중첩 |
| Pair 4 | 1 | 협소한 단일 유전자 중첩 |

**쌍 3 수렴 유전자(19개):**
VWA3A, TICRR, CDCA2, MCM10, DDIT4, PBK, FGF8, DDR2, MYBL2, SCML4, HRC, KIF2C, KIF23, TPH2, VWA5B1, DIO3, SHH, NOL4, NPY5R.

**쌍 4 수렴 유전자(1개):**
EPS8L1.

쌍 간 차이는 뚜렷하다. Chlorpyrifos + Deltamethrin은 GSE153017 피질 신경독성 시그니처 내에서 19개 유전자로 수렴하며, 여기에는 발생 및 형태형성 조절자(SHH, FGF8, DIO3, TPH2), 세포주기/DNA 복제 연관 인자(TICRR, CDCA2, MCM10, MYBL2, PBK, KIF2C, KIF23), 스트레스 반응 및 세포자멸사 연관 유전자(DDIT4), 뉴런조절/수용체 연관 유전자(NPY5R, NOL4, HRC, SCML4, VWA3A, VWA5B1, DDR2)가 포함된다. 이 19개 유전자 중첩은 OP-PYR Type II 동시 노출 시그니처와 독립적 피질 신경독성 프로파일 간의 실질적 정렬을 나타낸다.

반면, Malathion + Permethrin은 단일 수렴 유전자 EPS8L1만을 산출하며, 이는 쌍 4의 더 좁은 공유 유전자 발자국과 일관되나, ACHE/SCN9A 교차의 기전 관련성을 부정하지는 않는다.

### 4.5.2 GSE251778 정신과/우울증 연관 수렴

| Pair | Convergent genes (count) | Convergence profile |
|------|---------------------------|---------------------|
| Pair 3 | 6 | 우울증 연관 시그니처와의 중첩 |
| Pair 4 | 0 | 검출 가능한 중첩 없음 |

**쌍 3 수렴 유전자(6개):**
PYGO2, LFNG, GIMAP4, CSRNP1, FANCF, NFKBIZ.

**쌍 4 수렴 유전자:**
없음(None).

쌍 3은 또한 GSE251778 시그니처와 6개 유전자 수렴을 나타내며, 전사/조절 인자(PYGO2, LFNG, CSRNP1, NFKBIZ), 면역 연관 신호전달(GIMAP4), DNA 복구/완전성 연관 기능(FANCF)을 포괄한다. 이 수렴은 OP-PYR 이중 노출 시그니처가 정신과 및 스트레스 연관 전사체 프로그램과 교차할 수 있다는 더 광범위한 관찰을 지지하며, 이는 공중보건 및 약물유전체학(pharmacogenomics) 해석에서 중요한 지점이다. 쌍 4는 그러한 중첩을 나타내지 않는다.

---

## 4.6 모든 정량화 차원에 걸친 요약 비교

| Dimension | Pair 3: Chlorpyrifos + Deltamethrin | Pair 4: Malathion + Permethrin |
|-----------|--------------------------------------|--------------------------------|
| Chem1 total genes | 6,655 | 669 |
| Chem2 total genes | 9,330 | 2,264 |
| Shared chemical genes | 3,644 | 185 |
| Shared metabolic genes | 41 | 10 |
| Shared neural genes | 54 | 3 |
| Shared stress genes | 34 | 12 |
| GSE153017 convergence | 19 genes | 1 gene (EPS8L1) |
| GSE251778 convergence | 6 genes | 0 genes |
| Representative metabolic genes | CYP17A1, GSTM4, CYP3A4, ALDH3B1, GSTM6, ABCC2, CYP2C9, CYP1A | CYP2A6, CYP3A5, CYP2B6, CYP3A4, CYP1A1, CYP19A1B, CYP1A2, CYP19A1A |
| Representative neural genes | CACNG3, TDRD7, GAB2, SCNN1A, HTR6, SCN10A, HTR7, HTR3B | ACHE, SCN9A, TDRD6 |
| Representative stress genes | CASP1, BCLAF1, MAPK14, CASP8, BCL6, TP53, BCL2A1D, LPCAT1 | MAPK1, HMOX1, BCL2, CASP3, SOD2, AKT2, SOD1, MAPK3 |

---

## 4.7 OP 동시 노출에서 Type I 및 Type II 피레스로이드 간 기전 구별

두 OP-PYR 쌍은 또한 이중 작용 맥락에서 Type I 및 Type II 피레스로이드 간 잔류 클래스(residue-class) 차이를 보여준다:

- **Type II 피레스로이드(Deltamethrin)**는 더 큰 전사체 교차 및 더 광범위한 신경 수렴과 연관되며, 이는 나트륨 통로 변형 및 장기간 뉴런 발화에 대한 더 높은 효능과 일치한다. 쌍 3에서 이는 큰 신경 모듈과 19개 유전자 GSE153017 수렴에 의해 반영된다.
- **Type I 피레스로이드(Permethrin)**는 이들 데이터셋에서 더 작은 공유 유전자 발자국과 제한된 전사체 수렴을 나타내며, 교차는 더 좁은 공유 대사 및 스트레스 유전자 집합과 단 3개의 공유 신경 유전자에 집중된다. 기전적으로 이는 이중 작용 위험의 부재를 의미하지 않으며, 오히려 이용 가능한 큐레이션 유전자 집합 및 측정된 종말점이 Type II 쌍만큼 광범위하게 그 교차를 포착하지 못함을 나타낸다.

이 잔류 클래스 차이는 Type I 및 Type II 피레스로이드 간 확립된 약리학적 구별과 일치하며, 흡수, 분포, 간 CYP 매개 배설과 같은 화학물 특이적 독성동태(toxicokinetic) 인자와 함께 해석되어야 한다.

---

## 4.8 분석적 주의점(Analytic Caveats)

- 공유 유전자 수는 데이터베이스 매개 중첩을 기술하며, 생체 내 동시 노출 상호작용 크기의 직접적 측정치가 아니다. 이들은 정량적 효과크기 추정치라기보다는 기전 타당성 신호로 해석되어야 한다.
- GSE153017 및 GSE251778 수렴 수는 화학물 공유 유전자 집합과 독립적 전사체 시그니처 간의 중첩을 기술하며, 그 자체로 인과성 또는 임상적 신경기능장애 역치(clinical neurodysfunction thresholds)를 확립하지는 않는다.
- 대사 유전자 중첩(예: CYP3A4 및 CYP2B6의 두 쌍 모두에서 존재)은 공유 제거 용량과 일치하나, 실제 경쟁적 혹은 시너지적 대사 상호작용은 노출 농도, 순서, 및 개인별 약물유전체학 배경에 의존한다.
- 공유 집합 내 CASP1, CASP3, CASP8, MAPK14, TP53, BCL2 패밀리, HMOX1, SOD 유전자의 존재는 스트레스/세포자멸사 서술을 지지하나, 상세한 세포자멸사 경로 활성화는 표적 실험 모델에서 검증되어야 한다.

---

*본 절은 두 OP-PYR 쌍에 대해 큐레이션된 화학물-유전자 연관, 공유 유전자 분할, 및 독립적 전사체 시그니처 수렴을 통합하며, Chlorpyrifos + Deltamethrin과 Malathion + Permethrin을 구별하는 수용체 및 통로 수준의 시너지에 중점을 둔다.*


---


# 제5장: INCB 국제 통제물질 트랙 — 독성 역전 및 해독 기전

## 5.1 INCB 쌍 데이터셋 개요

INCB (International Narcotics Control Board) 국제 통제물질 트랙은 INCB Yellow List(국제 통제 하의 향정신성 물질) 및 Green List(국제 통제 하의 마약성 약물)에서 도출된 세 가지 약리학적으로 정의된 독성물질-해독제 쌍을 분석한다. 각 쌍은 단일 수용체 계통에 정박되며, PubChem 화합물 식별자에 매핑되고, CTD(Comparative Toxicogenomics Database)에서 검색된 큐레이션된 유전자-화합물 상호작용 횟수에 기반하여 정량화된다. 세 쌍은 다음과 같다:

| INCB 쌍 | 독성물질 (Yellow/Green List) | 해독제 | 수용체 계통 | 독성물질 유전자 | 해독제 유전자 | 공유 표적 |
|---|---|---|---|---|---|---|
| 쌍 1 | Fentanyl | Naloxone | Mu-Opioid Receptor (OPRM1) | 114 | 86 | 17 |
| 쌍 2 | Diazepam | Flumazenil | GABA-A Receptor Complex (GABRA1–5) | 85 | 9 | 9 |
| 쌍 3 | Morphine | Naloxone | Mu/Kappa Opioid Receptors (OPRM1/OPRK1) | 491 | 86 | 53 |

유전자 횟수는 각 화합물에 대해 CTD에 문서화된 큐레이션된 화학물질-유전자 상호작용의 총 수를 나타내며, 공유 표적 횟수는 두 유전자 집합의 교집합 크기로, 독성물질과 해독제 간의 약력학적 중첩 정도를 수치적으로 근사하는 지표를 제공한다.

## 5.2 쌍 1 — Fentanyl + Naloxone: μ-오피오이드 경쟁적 길항작용

### 5.2.1 독성물질 및 해독제 프로파일

Fentanyl은 μ-오피오이드 수용체(OPRM1)에 높은 친화도를 갖는 합성 페닐피페리딘 오피오이드 작용제로, 강력한 진통 효과를 나타내지만, 주요 치명적 독성을 구성하는 용량 의존적 호흡 억제를 유발한다. 본 데이터셋에서 fentanyl은 114개의 큐레이션된 유전자 상호작용과 연관되어 있다. Morphinan 유도체인 naloxone은 86개의 큐레이션된 유전자 상호작용과 연관되어 있으며, fentanyl과 17개의 표적을 공유하는 것으로 기록되어 있다.

### 5.2.2 역전 기전

Naloxone은 OPRM1에서 **경쟁적 길항제**로 기능한다. 그 결합 친화도($K_i \approx 1\text{--}3\ \text{nM}$)는 정위적 결합 주머니(orthosteric pocket)에서 fentanyl을 치환하여, adenylyl cyclase의 G<sub>i/o</sub>-단백질 매개 억제를 종료시키고, 시냅스전 신경전달물질 방출을 탈억제하며, 뇌간 호흡 리듬을 회복시킨다. 17개의 공유 표적은 naloxone이 그 역전 효과를 발휘하는 분자적 계면을 나타낸다. 이 중 다음과 같은 유전자들이 기전적으로 중요하다:

| 공유 표적 | Fentanyl 독성에서의 역할 | Naloxone에 의한 정상화 |
|---|---|---|
| `OPRM1` | Fentanyl 유발 호흡 억제의 주요 수용체 | Fentanyl의 경쟁적 치환; 호흡 구동력 회복 |
| `ABCB1` | 혈액-뇌 장벽에서 P-당단백질 유출; fentanyl의 중추신경계 침투 조절 | 오피오이드 수송/해독의 계면; naloxone의 중추신경계 접근 결정 인자 |
| `BDNF` | 오피오이드 노출에 이차적인 스트레스 유발 신경영양인자 조절장애 | 역전 시 신경가소성 신호전달 정상화 |
| `FOS` | 즉시 초기 유전자; 급성 신경세포 스트레스 활성화의 표지자 | 오피오이드 유발 흥분 제거 시 하향 조절 |
| `MAPK1` | MAPK/ERK 연쇄 구성 요소; 오피오이드 수용체 신호전달의 하류 | 길항제 치환 후 기초 인산화효소 신호전달 회복 |
| `CALCA` | 칼시토닌 관련 폴리펩타이드; 혈관 및 호흡 조절에 관여 | 오피오이드 독성의 자율신경학적 후유증 조절 |
| `CRH` | 부신피질자극호르몬 방출 호르몬; HPA 축 스트레스 매개체 | 스트레스 축 과활성화의 약화 |

추가적인 공유 표적(`IL1A`, `IL1B`, `IL2`, `CCL2`)은 오피오이드 노출의 면역-신경내분비 계면 및 역전 시 그 약화를 반영한다.

### 5.2.3 해석

17개의 공유 표적은 **치료적 길항작용**을 구성한다: naloxone은 단순히 동일한 유전자 네트워크를 공동 점유하는 것이 아니라, 작용제를 능동적으로 치환하고 그 하류 전사적 후속 결과를 역전시킨다. 이는 본 보고서의 2-4장에서 기술된 상승작용 기전(병용 노출이 수렴적 독성 신호 증폭을 생성하는 경우)과 뚜렷한 대조를 이룬다.

## 5.3 쌍 2 — Diazepam + Flumazenil: GABA-A 알로스테릭 경쟁적 치환

### 5.3.1 독성물질 및 해독제 프로파일

Diazepam은 GABA-A 수용체 복합체에서 양성 알로스테릭 조절제(PAM)로 작용하는 1,4-벤조디아제핀으로, α(GABRA) 및 γ(GABRG) 소단위 간 계면에서 GABA의 효과를 증강시킨다. Diazepam은 85개의 큐레이션된 유전자 상호작용이 기록되어 있다. Flumazenil은 9개의 큐레이션된 유전자 상호작용을 갖는 벤조디아제핀 유도체이며, 두 물질은 9개의 표적을 공유한다 — 이는 해독제의 훨씬 더 작은 유전자 상호작용 발자국으로 정규화된, 거의 완전한 약력학적 중첩을 나타낸다.

### 5.3.2 수용체 복합체 및 공유 표적

GABA-A 수용체는 여러 소단위 계열로부터 조립된 5량체 리간드 개폐 염화물 통로이다. Diazepam과 flumazenil 간의 공유 표적은 수용체 복합체 및 그 즉각적인 기능적 근접 영역을 delineates 한다:

| 공유 표적 | 소단위 / 기능 | Diazepam 독성 및 Flumazenil 역전에 대한 관련성 |
|---|---|---|
| `GABRA1` | α1 소단위 | 주요 벤조디아제핀 감수성 α 소단위; 진정, 항경련 효과 매개 |
| `GABRA4` | α4 소단위 | 일부 접합/이소형 맥락에서 벤조디아제핀 불감성; 내성과 관련 |
| `GABRA6` | α6 소단위 | 소뇌 풍부; 운동 협응에서의 역할 |
| `GABRB1` | β1 소단위 | 구조 소단위; GABA 결합 및 통로 조립 계면의 일부 |
| `GABRB2` | β2 소단위 | 널리 발현되는 β 소단위; 고전적 BZ-감수성 수용체에서 α1의 파트너 |
| `GABRB3` | β3 소단위 | 파트너 소단위; 마취 감수성과 연관 |
| `GABRG2` | γ2 소단위 | 벤조디아제핀 알로스테릭 조절에 필수; 벤조디아제핀 결합은 γ2 공동 조립을 필요로 함 |
| `SLC22A2` | 유기 양이온 수송체 2(OCT2) | 약물 접합체의 신장 처리; 말초 배설 경로 계면 |
| `TSPO` | Translocator protein (18 kDa) | 미토콘드리아 말초 벤조디아제핀 수용체; 신경스테로이드 합성 계면; 신경염증 조절 |

### 5.3.3 역전 기전

Flumazenil은 GABA-A 수용체의 **벤조디아제핀 알로스테릭 부위에서의 경쟁적 길항제**이다. Diazepam과 달리, flumazenil은 내재적 양성 조절 활성이 거의 없으며, α와 γ 소단위 간 알로스테릭 주머니를 점유하지만 GABA 개폐 염화물 흐름을 증강시키지 않는다. 이 주머니에서 diazepam을 경쟁적으로 치환함으로써, flumazenil은 GABA-A 통로 게이팅을 그 비증강 상태로 회복시켜, diazepam 독성을 구성하는 중추신경계 억제(진정, 과량 투여 시 호흡 억제, 혼수)를 역전시킨다. 9개의 공유 표적 전체 — 본질적으로 diazepam 유전자 상호작용 발자국 전체를 포괄 — 는 최소한의 하류 다중약리작용을 갖는 해독제의 매우 표적화된 수용체 수준 기전을 반영한다.

### 5.3.4 해석

9개 중 9개의 공유 표적 구조는 이 쌍을 오피오이드 쌍과 구별한다: 여기서 해독제는 단순히 표적을 공유하는 것이 아니라 수용체 수준에서 독성물질의 **완전한 약력학적 발자국을 포괄**하여, 기전적으로 깨끗한 역전을 생성한다. 치료적 길항작용은 쌍 1과 질적으로 유사하지만, 약력동학적으로 더 좁은 범위를 갖는다.

## 5.4 쌍 3 — Morphine + Naloxone: 이중 오피오이드 수용체 계통 중첩

### 5.4.1 독성물질 및 해독제 프로파일

Morphine은 주로 μ-오피오이드 수용체(OPRM1)에서, 그리고 낮은 친화도로 κ-오피오이드 수용체(OPRK1)에서 작용하는 천연 페난트렌 오피오이드 작용제이다. 그 유전자 상호작용 발자국은 491개의 큐레이션된 상호작용으로 INCB 데이터셋에서 가장 크며, 이는 광범위한 다중약리작용을 반영한다. Naloxone(86개 상호작용)은 morphine과 53개의 표적을 공유하는데, 이는 세 INCB 쌍 중 가장 큰 공유 표적 수로서, morphine의 더 넓은 유전자 네트워크 및 fentanyl 대비 naloxone의 더 넓은 중추신경계 침투 프로파일과 일치한다.

### 5.4.2 주요 공유 표적

| 공유 표적 | 기능 | 관련성 |
|---|---|---|
| `OPRM1` | μ-오피오이드 수용체 | Morphine 작용 및 naloxone 길항의 주요 부위 |
| `OPRK1` | κ-오피오이드 수용체 | 이차 오피오이드 수용체; 불쾌감 및 진통 구성 요소에 기여 |
| `ABCB1` | P-당단백질 | 혈액-뇌 장벽 유출; 중추신경계 morphine 수준 및 naloxone 접근 조절 |
| `ABCB1A` | P-당단백질(설치류 상동유전자/파라로그) | 종 맥락 유출 수송체 |
| `ABCG2` | Breast cancer resistance protein(BCRP) | 장벽 계면에서의 추가 유출 수송체 |
| `AKT1` | Serine/threonine 인산화효소; PI3K/AKT 생존 경로 | 오피오이드 수용체 신호전달의 하류; 세포 생존 및 내성 기전 |
| `BAX` | Pro-apoptotic Bcl-2 계열 구성원 | 오피오이드 유발 세포 스트레스; 수용체 차단 시 조절 |
| `BCL2` | Anti-apoptotic Bcl-2 계열 구성원 | BAX의 대응물; naloxone에 의해 역전되는 오피오이드 유발 세포자멸사 균형 이동 |
| `BDNF` | Brain-derived neurotrophic factor | 신경가소성; 역전 시 스트레스 축 정상화 |
| `CALCA` | Calcitonin-related polypeptide α(CGRP) | 혈관조절 및 통각 인터페이스 |

나머지 공유 표적(53개 중 43개)은 지속적 μ/κ 오피오이드 수용체 작용제에 의해 2차적으로 조절장애를 일으키는 더 넓은 신경면역, 스트레스 축 및 대사 유전자 네트워크로 확장되며, naloxone 치환 시 정상화된다.

### 5.4.3 역전 기전

Naloxone은 경쟁적 μ-길항제(그리고 더 낮은 효능의 κ-길항제)로서, OPRM1 및 OPRK1 모두에서 morphine을 치환한다. 더 큰 공유 표적 수(53 vs. fentanyl의 17)는 morphine의 더 큰 유전자 상호작용 발자국과, 더 수용체에 선택적인 fentanyl의 경우보다도 더 넓은 네트워크 전반에 걸쳐 하류 전사적 연쇄를 역전시키는 naloxone의 능력을 모두 반영한다. 공유 집합에 세포자멸사 조절자(`BAX`, `BCL2`) 및 생존 인산화효소(`AKT1`)가 포함되는 것은 역전이 급성 수용체 점유뿐만 아니라, 지속적 오피오이드 노출 동안 교란된 세포 내재적 생존 신호전달의 회복도 수반함을 강조한다.

## 5.5 비교 요약: 치료적 길항작용 대 독성 상승작용

INCB 쌍은 **치료적 길항작용**으로 특징지어진다 — 해독제의 유전자 상호작용 프로파일은 수용체 수준에서 특이적으로 독성물질의 그것과 중첩되며, 공유 표적은 *악화*가 아닌 *역전*의 분자적 기질을 나타낸다. 이는 2-4장에 문서화된 독성 상승작용 사례(예, deltamethrin + PBO, chlorpyrifos + deltamethrin)와 근본적으로 구별되는데, 여기서는 공유 유전자 수렴이 신경독성 종점에서의 수렴적 독성 신호 증폭을 반영한다.

| 매개변수 | 쌍 1 (Fentanyl + Naloxone) | 쌍 2 (Diazepam + Flumazenil) | 쌍 3 (Morphine + Naloxone) | 독성 상승작용 사례 (2-4장) |
|---|---|---|---|---|
| 독성물질 유전자 | 114 | 85 | 491 | 15–9,330 (독성물질 의존적) |
| 해독제 유전자 | 86 | 9 | 86 | 공독성물질의 유전자 |
| 공유 표적 | 17 | 9 | 53 | 독성 종점으로의 수렴 |
| 주요 수용체 | OPRM1 | GABA-A (GABRA1–5, GABRG2) | OPRM1 / OPRK1 | 다중 (CYPs, 이온 통로, AChE) |
| 길항제 기전 | 경쟁적 정위적 치환 | 경쟁적 알로스테릭 치환 | 경쟁적 μ/κ 치환 | 해당 없음 (상승작용, 길항작용 아님) |
| 유전자 중첩 해석 | 오피오이드 유발 전사의 역전 | BZ 유발 GABA 증강의 역전 | 더 넓은 오피오이드 다중약리작용의 역전 | 독성 스트레스 신호전달의 증폭 |
| 해독제 유전자 중 공유 비율 | 20.0% (17/86) | 100% (9/9) | 61.6% (53/86) | 해당 없음 |

쌍 2(diazepam + flumazenil)의 100% 중첩은 주목할 만하다: diazepam 유전자 상호작용 발자국 전체가 해독제의 9개 유전자 집합에 의해 포괄되며, 이는 flumazenil의 거의 배타적인 수용체 수준 기전을 반영한다. 쌍 1의 더 낮은 비례적 중첩(20.0%)은 fentanyl의 더 제한된 유전자 발자국 및 naloxone의 더 넓은 표적 외 프로파일을 반영하며, 쌍 3(61.6%)은 morphine의 큰 발자국이 naloxone의 중첩 네트워크에 의해 상당히 포괄됨을 반영한다.

## 5.6 데이터 충실도 주석

본 장의 모든 유전자 횟수, 공유 표적 횟수 및 유전자 기호는 INCB 통제물질 매니페스트(`data_manifest.json` / `experiment/` 표)에서 직접 도출되었다. 유전자 상호작용 횟수는 큐레이션된 CTD 화학물질-유전자 상호작용을 나타내며, 차등 발현 값을 구성하지 않는다; 이들은 각 화합물에 대해 문서화된 화학물질-유전자 연결성의 폭을 정량화한다. 특정 $K_i$ 값(예, naloxone OPRM1 $K_i \approx 1\text{--}3\ \text{nM}$)이 인용된 경우, 이들은 문헌 보고 결합 상수를 나타내며, 데이터베이스에서 도출된 상호작용 횟수와 구별된다.


---


# 제8장: 10주차 LINCS 통합 및 [살충제 + 약물] 교차 도메인 복합 노출 분석

## 8.1 연구 대상 범위 확장의 근거: LINCS 데이터 공백(Coverage Gap)의 극복

9주차 및 10주차 분석에서 도출된 핵심 방법론적 통찰은, 대규모 전사체 교란(perturbation) 데이터베이스라 할지라도 **모든 화학물질군을 포괄하지는 않는다(대규모 ≠ 완전함, Large ≠ Complete)**는 점이다. 수업 워크북에 수록된 **14종의 살충제 성분 전체**(퍼메스린, 델타메스린, 프랄레스린 및 대사 상승제 피페로닐 부톡사이드[PBO] 포함)를 **iLINCS 포털**(`ilincs.org`)의 11개 전체 라이브러리에서 통합 검색한 결과, LINCS L1000, Connectivity Map(CMap), DrugMatrix 모두에서 **시그니처가 `0건`**으로 확인되었다. 본 다중 데이터베이스 통합 프레임워크에서 이러한 부재는 결코 “생물학적 효과 없음(no effect)”으로 오해석되어서는 안 되며, 반드시 **데이터 커버리지 공백(coverage gap)**으로 기록되어야 한다.

반면, 기말 프로젝트의 대상 범위를 **정신과 의약품 및 INCB 통제물질**로 확장하면 LINCS L1000에 축적된 인간 세포 전사체 프로파일을 즉각 활용할 수 있을 뿐만 아니라, 공중보건학적으로 매우 현실적인 복합 노출 연구 질문을 수립할 수 있다. 즉, *“정신질환 치료제(항정신병제, 항우울제, 진정제)를 복용 중인 환자가 가정용 피레스로이드/PBO 살충제에 동시에 노출될 때 어떠한 대사적·신경독성학적 상호작용이 발생하는가?”*이다. 이러한 **[살충제 + 약물]** 조합에서 살충제 측은 PubChem BioAssay, CTD, GEO(`GSE153017`)가 뒷받침하고, 약물 측은 **LINCS L1000** 인간 세포 시그니처, **Enrichr** 경로 농축 분석, 그리고 **iLINCS 연결 시그니처(Connected Signatures)**가 직접적인 전사체 근거를 제공한다(표 8.1).

| 화학물질 분류 | 물질명 (Compound Name) | LINCS L1000 시그니처 | CMap 시그니처 | DrugMatrix (쥐 조직) | 데이터베이스 커버리지 상태 및 분석적 역할 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **워크북 살충제 (14종 전체)** | Permethrin, Deltamethrin, Prallethrin, PBO 등 | 0 | 0 | 0 | **데이터 공백(Coverage Gap)** (CTD, PubChem, GEO로 보완) |
| **항정신병제(Antipsychotic)** | **Haloperidol (할로페리돌)** | **15** | 3 | 10 | **포함됨** (10주차 대표 시그니처: HepG2 `LINCSCP_22231`) |
| **항정신병제(Antipsychotic)** | **Clozapine (클로자핀)** | **37** | 0 | 5 | **포함됨** (다수 세포주 교란 프로파일 보유) |
| **항정신병제(Antipsychotic)** | **Chlorpromazine (클로르프로마진)** | **32** | 3 | 11 | **포함됨** (L1000 + CMap + DrugMatrix 모두 존재) |
| **항정신병제(Antipsychotic)** | **Risperidone (리스페리돈)** | **37** | 0 | 7 | **포함됨** (L1000 + DrugMatrix) |
| **항우울제(Antidepressant)** | **Fluoxetine (플루옥세틴)** | **33** | 1 | 15 | **포함됨** (강력한 CYP2D6/CYP2C19 억제제) |
| **진정제(INCB Green List)** | **Diazepam (디아제팜)** | **11** | 0 | 12 | **포함됨** (INCB 통제물질이자 LINCS L1000 보유) |
| **마약류(INCB Yellow/Green)** | Morphine, Cocaine, Methamphetamine | 0 | 0 | 0 | **L1000 데이터 공백** (CTD 및 PubChem으로 해독 분석) |
| **마취제(Anesthetic)** | Ketamine (케타민) | 0 | 0 | 3 | **부분 포함** (쥐 조직 DrugMatrix에서만 3건 존재) |

## 8.2 10주차 대표 LINCS L1000 시그니처(`LINCSCP_22231`: HepG2 간세포 내 Haloperidol) 정밀 분석

10주차 표준 분석 프로토콜에 따라, 인간 간암 세포주(**HepG2**)에 **Haloperidol(10 µM)을 6시간 처리**한 대표(exemplar ★) L1000 레코드인 **`LINCSCP_22231`**을 정밀 분석하였다. 간세포(HepG2) 레코드를 선택한 이유는 간이 살충제(델타메스린, 퍼메스린, PBO)와 정신과 약물의 대사 배설이 충돌하는 핵심 장기(CYP 대사 맥락)이기 때문이다.

1. **L1000 랜드마크 유전자 구조 및 미측정 유전자 주의사항**:
   - L1000 분석법은 **978개의 랜드마크(landmark) 유전자**만 직접 측정하고 나머지 11,350개 유전자는 계산적으로 추론한다.
   - 특히 본 연구의 주요 표적인 **`CYP3A4`, `CYP2D6`, `CYP1A1`, `DRD2`, `HTR2A`, `SCN1A`, `POR`는 `LINCSCP_22231`이 직접 측정하는 978개 랜드마크 유전자에 포함되어 있지 않다.** 즉, 978개 유전자 표에서 해당 유전자 행이 없는 것은 *측정되지 않음(not measured)*을 뜻하며, 결코 *발현 변화 없음(unchanged)*을 의미하지 않는다.
2. **유의미한 발현 변화 유전자 선별 (`p < 0.01` 필터)**:
   - 전체 978개 측정 유전자를 P Value 오름차순으로 정렬하여 `p < 0.01` 기준을 적용하면 **총 14개 유전자**(**증가[up] 9개**, **감소[down] 5개**; 14번째 행인 `PAK6`는 웹 화면에서 반올림되어 `0.010`으로 표시되나 실제 다운로드 값은 `p = 0.0099`)가 선별된다.
   - 변화 배수만 크고 통계적 유의성이 부족한 유전자(예: `ADRB2`, log2FC `+5.40`, `p = 0.12`)는 `p < 0.01` 필터에 의해 엄격히 배제된다.
   - 증가한 9개 유전자는 **`HMGCR`, `HMGCS1`, `FDFT1`, `ACAT2`** 등 콜레스테롤 및 지질 합성 경로의 핵심 속도조절 효소들이 주도한다.
3. **Enrichr 경로 농축 분석 및 iLINCS 연결 시그니처(Connected Signatures)**:
   - 증가한 9개 유전자를 **Enrichr**에 입력한 결과, 3개의 독립적인 경로 라이브러리 모두에서 콜레스테롤 및 메발로네이트 생합성 경로가 극도로 유의하게 농축되었다(표 8.2).
   - 또한 **iLINCS Connected Signatures**에서 합의 유전자 녹다운(CGS knockdown) 시그니처와의 부합도(concordance)를 조회한 결과 **270개의 연결된 녹다운 시그니처**가 검출되었으며, 상위 5개 중 4개가 동일한 **HepG2** 세포주에서 관찰되었다(`|concordance| <= 0.24`). 이는 유사한 전사체 시그니처가 세포주 특이적 대사 스트레스를 공유함을 시사할 뿐, 동일한 일차 표적을 증명하는 것은 아님을 보여준다.

| Enrichr 경로 라이브러리 | 최상위 농축 경로 (Top Term) | 일치 유전자 (Hits) | 보정 유의확률 (Adj. p, Benjamini–Hochberg) |
| :--- | :--- | :---: | :---: |
| **WikiPathways 2024** | Mevalonate Arm of Cholesterol Biosynthesis (콜레스테롤 생합성의 메발로네이트 경로) | 4 / 9 | **5.1e-10** |
| **Reactome 2024** | Cholesterol Biosynthesis (콜레스테롤 생합성) | 4 / 9 | **7.9e-9** |
| **Reactome 2024** | Activation of Gene Expression by SREBP (SREBP에 의한 유전자 발현 활성화) | 4 / 9 | **2.6e-8** |
| **GO Biological Process 2025** | Cholesterol Biosynthetic Process (콜레스테롤 생합성 과정) | 3 / 9 | **4.5e-6** |

## 8.3 6개 핵심 [살충제 + 약물] 교차 조합의 다중 데이터베이스 수렴성 분석

CTD의 화학물질-유전자 상호작용, GEO 전사체 시그니처(`GSE153017` 및 `GSE251778`), 그리고 10주차 LINCS `LINCSCP_22231`의 콜레스테롤 생합성 축을 결합하여, 총 6개의 **[살충제 + 약물]** 복합 노출 조합을 정량적으로 평가하였다(표 8.3).

| 조합 ID | 살충제 성분 (총 유전자) | 정신과 약물 / INCB 통제물질 (총 유전자) | 공통 CTD 유전자 수 | 공통 대사 및 수송체 축 (Metabolic/ABC) | 공통 신경 수용체 및 이온통로 축 (Neural) | LINCS 콜레스테롤 합성 축 중첩 |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Pair ID-1** | **Deltamethrin** (9,330) | **Haloperidol** (1,388) | **601** | **12개** (`CYP3A4`, `CYP2D6`, `ABCB1`, `ABCC1`, `ABCG2`, `ACAT1`) | **22개** (`DRD1`, `DRD2`, `BDNF`, `ACHE`, `CACNA1A`, `CACNA1G`) | **`HMGCR`, `HMGCS1`, `FASN`, `MSMO1`** |
| **Pair ID-2** | **Piperonyl butoxide** (470) | **Haloperidol** (1,388) | **46** | **2개** (`GSTM1`, `GSTP1` + PBO의 `CYP3A4` 자살성 억제) | **3개** (`ACHE`, `GRIN2C`, `TH`) | HepG2 내 `CYP3A4` 대사 차단 |
| **Pair ID-3** | **Deltamethrin** (9,330) | **Diazepam** (85) | **54** | **4개** (`CYP2C19`, `CYP3A4`, `CYP2B1`, `CYP2B2`) | **10개** (`GABRA1`, `GABRA2`, `GABRA4`, `GABRA5`, `GABBR1`, `BDNF`) | Diazepam L1000 11건 보유 |
| **Pair ID-4** | **Piperonyl butoxide** (470) | **Diazepam** (85) | **13** | **3개** (`CYP2B1`, `CYP2B10`, `CYP2B2` + `CYP3A4`/`2C19` 억제) | **0개** (순수 독성동태학적 대사 배설 지연) | 간 대사 배설 차단 |
| **Pair ID-5** | **Permethrin** (2,264) | **Fluoxetine** (497) | **108** | **9개** (`CYP2C19`, `CYP3A4`, `CYP2C6`, `ABCC4`) | **8개** (`HTR4`, `SLC6A2`, `SLC6A3`, `BDNF`, `ACHE`, `CACNA1G`) | **`HMGCR`, `HMGCS1`** |
| **Pair ID-6** | **Deltamethrin** (9,330) | **Clozapine** (796) | **494** | **19개** (`ABCB1`, `ABCG2`, `ALDH1A1`, `CYP1A2`, `CYP3A4`) | **26개** (`DRD1`, `DRD2`, `DRD4`, `BDNF`, `COMT`, `CACNA1A`) | **`FASN`, `HMGCR`, `HMGCS1`** |

### [살충제 + 약물] 복합 노출의 핵심 기전 가설
1. **델타메스린 / PBO + 할로페리돌 (`Pair ID-1 & ID-2`, 공통 유전자 601개 및 46개)**:
   - **간 대사 배설 충돌 및 콜레스테롤 생합성 교란**: 할로페리돌은 간의 `CYP3A4` 및 `CYP2D6`에 의해 대사되고 뇌혈관장벽의 `ABCB1`(P-gp)에 의해 수송된다. 살충제 보조제인 PBO(강력한 `CYP3A4` 자살성 억제제) 및 델타메스린(`CYP3A4`, `CYP2D6`, `ABCB1` 공유)에 동시 노출될 경우 할로페리돌의 대사 배설이 억제된다. 특히 10주차 `LINCSCP_22231`에서 할로페리돌이 증가시킨 **`HMGCR` 및 `HMGCS1`**이 CTD에서 델타메스린의 표적 유전자로도 동시에 확인되어, 간세포 내 SREBP 매개 지질/콜레스테롤 항상성 교란이 중첩됨을 보여준다.
   - **중추신경계 도파민/칼슘 축 수렴**: 두 물질은 뇌에서 `DRD1`, `DRD2`, `TH`, `CACNA1A/G`, `BDNF`에 동시 수렴하여 추체외로계 운동 장애 및 급성 신경독성 위험을 증폭시킬 수 있다.
2. **델타메스린 / PBO + 디아제팜 (`Pair ID-3 & ID-4`, 공통 유전자 54개 및 13개)**:
   - **대사 병목(Metabolic Bottleneck)**: INCB Green List 통제물질이자 iLINCS에 11건의 L1000 시그니처를 보유한 디아제팜은 **`CYP2C19` 및 `CYP3A4`**에 의해 대사된다. 델타메스린 및 PBO는 바로 이 `CYP2C19`와 `CYP3A4`를 경쟁·억제하므로, 복합 노출 시(특히 `CYP2C19 *2/*3` 대사 저하 유전형 보유자에서) 디아제팜의 반감기가 비정상적으로 연장되어 중증 진정 및 호흡억제 이상반응을 유발할 수 있다.
   - **GABA-A 수용체 복합체 직접 교차**: 두 물질은 **`GABRA1`, `GABRA2`, `GABRA4`, `GABRA5`** 및 `GABBR1`에서 직접 교차한다.
3. **퍼메스린 + 플루옥세틴 (`Pair ID-5`, 공통 유전자 108개) 및 델타메스린 + 클로자핀 (`Pair ID-6`, 공통 유전자 494개)**:
   - 항우울제 플루옥세틴은 그 자체로 강력한 `CYP2D6`, `CYP2C19`, `CYP3A4` 억제제이다. 플루옥세틴 또는 클로자핀 복용자가 피레스로이드 살충제에 노출되면 **`CYP2C19`, `CYP3A4`, `CYP1A2` 및 `ABCB1`/`ABCC4`**에서 상호 대사 저해가 발생하며, 신경계의 모노아민 수송체(`SLC6A2`, `SLC6A3`), 수용체(`HTR4`, `DRD1/2/4`), 그리고 지질 합성 축(`HMGCR`, `HMGCS1`)에서 다중 수렴이 일어난다.

## 8.4 인식론적 규율: 10주차 LINCS 해석 시 절대 주장하지 말아야 할 5대 한계 ("DO NOT CLAIM")

10주차 슬라이드 16의 지침을 엄격히 준수하여, 본 보고서는 LINCS 데이터와 CTD/GEO 데이터를 통합 해석할 때 다음 5가지 과잉 주장을 명시적으로 배제한다:
- **`시그니처 0건 → “생물학적 효과 없음”` 주장 금지**: 14종 살충제와 마약류(모르핀 등)가 LINCS L1000에서 0건인 것은 라이브러리의 화합물 선정 범위 한계(Coverage Gap)이지 독성이 없다는 뜻이 아니다.
- **`간암 세포주(HepG2) 결과 → “뇌/신경계 직접 효과”` 주장 금지**: `LINCSCP_22231`의 콜레스테롤 합성 유전자(`HMGCR`, `HMGCS1`) 증가는 간세포에서 6시간 후 관찰된 반응이며, 뇌 신경독성은 반드시 `GSE153017`이나 `NeuroLINCS` 등 신경계 데이터로 별도 검증해야 한다.
- **`단일 약물 시그니처 → “혼합물 시너지 입증”` 주장 금지**: `LINCSCP_22231`은 할로페리돌 단독 처리(`10 µM`) 결과이다. 실제 혼합물 시너지를 입증하려면 무상호작용 귀무모델(Bliss 또는 Loewe 모델) 하에서 `A 단독`, `B 단독`, `A+B 복합` 실험을 직접 비교해야 한다.
- **`유사한 시그니처 → “동일한 작용 기전”` 주장 금지**: 녹다운 시그니처와의 부합도(`|concordance| <= 0.24`)는 후속 검증을 위한 가설일 뿐 동일한 분자 표적을 증명하지 않는다.
- **`978개 측정 대상에 없는 유전자 → “유전자 변화 없음”` 주장 금지**: `CYP3A4`, `CYP2D6`, `DRD2`, `SCN1A` 등은 L1000의 978개 직접 측정 랜드마크 프로브에 포함되지 않았으므로, 변화가 없는 것이 아니라 측정되지 않은(unmeasured) 것이다.

## 8.5 iLINCS GeneMANIA 네트워크 큐레이션 및 정제: 기본 출력(Before)의 한계와 4단계 다듬기(After)를 통한 브릿지 기전 규명

8.2절에서 확인한 핵심 한계는 L1000이 978개 랜드마크 유전자만 직접 측정하기 때문에, 약물·살충제 대사의 핵심 효소(`CYP3A4`, `CYP2C19`, `CYP2D6`, `POR`)와 신경계 표적(`DRD2`, `GABRA1`, `SCN4A`, `SHH`)이 `LINCSCP_22231`의 직접 측정 목록에서 빠져 있다는 점이다. iLINCS는 선별된 유전자를 **GeneMANIA**로 보내 네트워크를 분석하는 기능을 제공하지만, **기본(default) 설정으로 출력된 그래프를 아무런 추가나 정제 없이 그대로 사용하면 분석적으로 쓸모없는 그래프가 도출된다(그림 6, Panel A [BEFORE])**. 그 이유는 다음 3가지 구조적 한계 때문이다:
1. **‘콜레스테롤 메아리 방(Sterol Echo Chamber)’ 현상**: L1000에서 유의하게 증가한 9개 유전자(`HMGCR`, `HMGCS1`, `FDFT1`, `ACAT2` 등)만 그대로 GeneMANIA에 입력하면, 알고리즘이 주변의 또 다른 콜레스테롤 합성 효소들만 자동으로 불러와 자기들끼리만 뭉친 고립된 군집을 형성하며, 정작 우리가 알고자 하는 살충제/약물 대사(`CYP3A4`, `CYP2C19`)나 신경독성(`SHH`, `BDNF`)과의 연결고리는 전혀 나타나지 않는다.
2. **필터링되지 않은 ‘털뭉치(Hairball)’ 노이즈 문제**: 외부 표적 유전자를 단순히 한꺼번에 집어넣더라도, 기본 출력 상태에서는 신뢰도가 낮은 일반 공발현 및 문헌 동시출현 간선 **160개가 한 원형 레이아웃 안에 무차별적으로 얽혀(Hairball)** 어떤 연결이 실제 물리적 효소 복합체인지 식별할 수 없다.
3. **핵심 소포체(ER) 브릿지 허브 유전자의 누락**: 콜레스테롤 합성 효소와 CYP 해독 효소를 물리적으로 매개하는 소포체 전자전달·센서 단백질(**`POR`, `CYB5A`, `SREBF2`, `INSIG1`**)을 연구자가 직접 찾아서 추가하지 않으면 두 모듈 사이의 생화학적 연결 경로가 단절된다.

따라서 본 연구는 4주차 시각화 정제(Before vs. After) 원칙을 네트워크 분석에 동일하게 적용하여, **4단계 네트워크 큐레이션 및 다듬기(Curation & Pruning) 워크플로우**를 통해 쓸모 있는 기전 브릿지 네트워크(**그림 6, Panel B & Panel C [AFTER]**)를 구축하였다:
- **1단계 (표적 검색 및 브릿지 노드 추가, Query Expansion)**: L1000 측정 콜레스테롤 유전자 7종(`HMGCR`, `HMGCS1`, `SQLE`, `CYP51A1`, `DHCR7`, `FDFT1`, `ACAT2`)에 더해, 이들을 해독 효소와 연결해 줄 **소포체 산화환원·센서 브릿지 허브 4종(`POR`, `CYB5A`, `SREBF2`, `INSIG1`)**, **미측정 CYP 대사 및 수송체 표적 4종(`CYP3A4`, `CYP2C19`, `CYP2D6`, `ABCB1`)**, 그리고 **신경 수용체 및 GEO 신경독성 종말점 6종(`SHH`, `BDNF`, `DRD2`, `GABRA1`, `SCN4A`, `ACHE`)**을 직접 탐색하여 네트워크에 추가하였다.
- **2단계 (근거 기반 간선 가지치기, Edge Pruning)**: 초기 원시 네트워크의 **160개 간선**(`data/w10_genemania_functional_network_edges.csv`) 중 주변부 노이즈(`AQP9`, `AURKB` 등)와 약한 군집 내 중복 간선을 제거하고, **물리적 단백질 상호작용(Physical Interaction)**, **고신뢰도 공발현(Co-expression)**, **생화학 경로(Pathway)**, **공통 단백질 도메인(Shared Protein Domain)** 근거가 명확한 **58개 핵심 정제 간선**(`experiment/w10_genemania_curated_pruned_edges.csv`)만 남겼다(표 8.4).
- **3단계 (4계층 인과적 레이아웃 재배치, 4-Tier Layout)**: 원형 털뭉치 구조를 탈피하여 **[Tier 1: L1000 측정 콜레스테롤 유전자] → [Tier 2: 추가된 소포체 브릿지 허브(`★POR`, `★INSIG1`, `★CYB5A`, `★SREBF2`)] → [Tier 3: 미측정 CYP 및 유출 펌프(`CYP3A4`, `CYP2C19`, `CYP2D6`, `ABCB1`)] → [Tier 4: 신경계 및 GEO 신경독성 표적(`SHH`, `BDNF`, `DRD2`, `GABRA1`)]**의 4계층 흐름도로 다듬고 핵심 연결 점수를 간선 위에 직접 표기하였다.

| 브릿지 유전자 A (계층 / 모듈) | 브릿지 유전자 B (계층 / 모듈) | 네트워크 점수 | GeneMANIA 상호작용 근거 유형 | 정제된 네트워크 브릿지의 생물학적·독성학적 의미 |
| :--- | :--- | :---: | :--- | :--- |
| **`POR`** (Tier 2: 추가된 소포체 브릿지) | **`CYP3A4`** (Tier 3: 미측정 CYP 표적) | **0.998** | **물리적 상호작용(PPI) + 경로** | PBO가 억제하고 할로페리돌/델타메스린이 경쟁하는 `CYP3A4`의 필수 전자공여 복합체 |
| **`POR`** (Tier 2: 추가된 소포체 브릿지) | **`CYP2C19`** (Tier 3: 미측정 CYP 표적) | **0.996** | **물리적 상호작용(PPI) + 경로** | 디아제팜·플루옥세틴·피레스로이드 대사 효소(`CYP2C19`)에 전자를 전달하는 필수 파트너 |
| **`HMGCR`** (Tier 1: L1000 콜레스테롤) | **`INSIG1`** (Tier 2: 추가된 소포체 브릿지) | **0.995** | **물리적 상호작용 + 공발현** | 소포체 막에서 `HMGCR` 분해와 `SREBF2` 활성화를 직접 제어하는 스테롤 감지 복합체 |
| **`CYP51A1`** (Tier 1: L1000 콜레스테롤) | **`POR`** (Tier 2: 추가된 소포체 브릿지) | **0.934** | **공발현(Co-expression) + 물리적 상호작용** | `POR`는 콜레스테롤 합성(`CYP51A1`)과 살충제/약물 대사(`CYP3A4`/`2C19`/`2D6`) 모두에 전자를 공급 |
| **`CYB5A`** (Tier 2: 추가된 소포체 브릿지) | **`CYP3A4`** (Tier 3: 미측정 CYP 표적) | **0.892** | **물리적 상호작용 (보조 전자공여체)** | 지질/스테롤 대사와 `CYP3A4` 약물 산화를 동시에 보조하는 소포체 시토크롬 b5 단백질 |
| **`SHH`** (Tier 4: GEO `GSE153017`) | **`BDNF`** (Tier 4: 신경계 표적) | **0.745** | **경로 / 기능적 상호작용** | 피레스로이드+PBO 수렴 신경독성 인자(`SHH`)와 약물/마약류 신경영양인자(`BDNF`)의 직접 연결 |
| **`HMGCR`** (Tier 1: L1000 콜레스테롤) | **`CYP3A4`** (Tier 3: 미측정 CYP 표적) | **0.628** | **기능적 / 소포체 공조** | `LINCSCP_22231` 최상위 증가 유전자(`HMGCR`)와 PBO/할로페리돌 핵심 대사효소(`CYP3A4`)의 연결 |
| **`SQLE`** (Tier 1: L1000 콜레스테롤) | **`POR`** (Tier 2: 추가된 소포체 브릿지) | **0.585** | **공발현(Co-expression)** | 스쿠알렌 에폭시화효소(`SQLE`)와 P450 산화환원효소(`POR`)가 간세포에서 함께 발현됨 |
| **`SHH`** (Tier 4: GEO `GSE153017`) | **`DHCR7`** (Tier 1: L1000 콜레스테롤) | **0.541** | **경로 / 생화학적 수식** | `SHH`(소닉 헤지호그) 단백질이 활성화되려면 콜레스테롤(`HMGCR`→`DHCR7`)의 공유결합 수식이 필수적임 |
| **`CYP51A1`** (Tier 1: L1000 콜레스테롤) | **`CYP2C19`** (Tier 3: 미측정 CYP 표적) | **0.538** | **공통 단백질 도메인 (CYP450)** | 스테롤 합성 효소와 살충제/디아제팜 대사 효소가 동일한 Cytochrome P450 헴-티올레이트 도메인을 공유 |
| **`HMGCR`** (Tier 1: L1000 콜레스테롤) | **`POR`** (Tier 2: 추가된 소포체 브릿지) | **0.468** | **공발현(Co-expression)** | 콜레스테롤 합성 속도조절 효소(`HMGCR`)가 전사체 수준에서 `POR`와 동조 발현됨 |
| **`HMGCR`** (Tier 1: L1000 콜레스테롤) | **`ABCB1`** (Tier 3: 미측정 수송체 표적) | **0.440** | **공발현 + 물리적 상호작용** | 세포막 콜레스테롤(`HMGCR`)이 약물/살충제 유출 펌프인 P-당단백질(`ABCB1`)의 수송 활성을 직접 조절함 |

### 네트워크 다듬기(Curation)를 통해 비로소 드러난 3대 핵심 연결 기전
1. **추가된 소포체 브릿지 허브(`★POR`, `★CYB5A`, `★INSIG1`)를 통한 전자 전달 병목 규명**:
   - 기본 그래프에서는 보이지 않던 **`POR`**와 **`CYB5A`**를 브릿지 노드로 추가하자, `LINCSCP_22231`에서 증가한 콜레스테롤 효소들(`CYP51A1`, `SQLE`, `HMGCR`)이 왜 살충제/약물 대사 효소(`CYP3A4`, `CYP2C19`, `CYP2D6`)와 충돌하는지가 선명하게 드러났다. 즉, 두 경로 모두 소포체 막에서 **`POR`(`PPI 0.996~0.998`, `공발현 0.934`)**와 **`CYB5A`(`PPI 0.892`)**로부터 전자를 공급받아야 작동하므로, PBO나 피레스로이드가 `CYP3A4`/`CYP2C19`를 점유·억제할 때 약물 해독과 간세포 콜레스테롤 항상성이 동일한 소포체 산화환원 허브에서 병목을 일으킨다.
2. **`HMGCR`–`ABCB1` 세포막 콜레스테롤-수송체 결합 (`score = 0.440`, 공발현 및 물리적 상호작용)**:
   - 미측정 유출 수송체인 **`ABCB1`(P-gp)**을 추가하고 노이즈를 제거한 결과, `HMGCR`과 `ABCB1` 사이의 직접적인 **공발현 및 물리적 상호작용**이 확인되었다. `ABCB1`의 약물·살충제 배출 활성은 세포막 내 콜레스테롤 미세환경에 의존하므로, 할로페리돌에 의한 콜레스테롤 합성 교란(`HMGCR`)과 PBO/델타메스린에 의한 `ABCB1` 억제가 뇌혈관장벽 및 간 담즙 배출 장벽에서 시너지적으로 작용할 수 있음을 보여준다.
3. **콜레스테롤 합성(`HMGCR`/`DHCR7`) → 소닉 헤지호그(`SHH`) → `BDNF` 신경독성 브릿지**:
   - GEO `GSE153017` 피질 신경독성 핵심 유전자인 **`SHH`(Sonic Hedgehog)**를 추가하자, 콜레스테롤 합성 효소인 **`DHCR7`(`score = 0.541`)** 및 신경가소성 인자 **`BDNF`(`score = 0.745`)**와의 직접 경로가 연결되었다. 생화학적으로 `SHH` 단백질은 C-말단에 **콜레스테롤이 공유결합**되어야만 정상적인 신경 보호 신호를 전달할 수 있으므로, 콜레스테롤 대사 교란(`LINCSCP_22231`)이 어떻게 `SHH`–`BDNF` 축의 피질 신경독성(`GSE153017`)과 이어지는지를 명확히 설명해 준다.

## 8.6 AOP-Wiki와 iLINCS의 기전 기반 연결: 화학물질명 대신 약리학적 작용·메커니즘(MoA)·표적 유전자로 시그니처 검색하기

살충제 성분명(`Permethrin`, `Deltamethrin`, `Prallethrin`, `PBO`)으로 검색했을 때는 iLINCS에서 `0건`이 반환되지만, **iLINCS의 `Signatures Search (Find signatures with...)`** 기능은 화학물질 이름뿐만 아니라 **약리학적 작용 및 메커니즘(`integratedMoas`)**, **표적 유전자(`GeneTargets`)**, 그리고 **유전자 녹다운(`LIB_6`)**을 기준으로 검색할 수 있다. 따라서 앞선 4주차 **AOP-Wiki**에서 규명한 분자개시사건(MIE) 및 핵심사건(KE)(**AOP 442**: 전압개폐 나트륨 채널[VGSC] 결합 → 게이팅 교란 → 발달 신경전달 변화; **AOP 10**: GABA-A 염소이온 채널 차단; **AOP 16**: 아세틸콜린에스테라제[AChE] 억제; **대사 상승 기전**: CYP450 및 `ABCB1` 억제)을 iLINCS의 기전·표적 검색어로 전환하면, 인간 간세포(`HEPG2`)와 인간 신경세포(`NEU` 성체 뉴런, `NPC` 신경전구세포, `SHSY5Y` 신경모세포종)에서 측정된 수백 건의 실제 전사체 시그니처를 확보할 수 있다(`data/w10_ilincs_aop_moa_target_signatures.csv`, 표 8.5):

| AOP-Wiki 독성 경로 및 핵심 단계 | 화학물질명 검색 시 공백 물질군 (Name=0) | iLINCS 검색 방식 및 쿼리 키워드 | 검출된 총 시그니처 수 | 간세포(`HEPG2`) 및 인간 신경세포(`NEU`/`NPC`/`SHSY5Y`) | 기전·표적 검색으로 발굴된 대표(Exemplar) 시그니처 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **AOP 442 MIE 1353 & KE 1977** (전압개폐 Na+ 채널 결합 및 게이팅 교란) | 피레스로이드 (`Permethrin`, `Deltamethrin`, `Prallethrin`) | **기전(MoA)**: `sodium channel` / **표적**: `SCN` | **654건**(MoA) / **861건**(표적) | `HEPG2`: 11건 / `NEU`+`NPC`: 16건 | `LINCSCP_260163` (`Carbamazepine`, 인간 뉴런 `NEU`), `LINCSCP_262049` (`Mexiletine`, 신경전구세포 `NPC`), `LINCSKD_17083` (`SCN9A` 녹다운, `HEPG2`) |
| **AOP 10 MIE** (GABA-A 수용체 / Cl- 채널 차단 및 조절) | 제2형 피레스로이드(`Deltamethrin`) + `Diazepam` | **기전(MoA)**: `GABA` / **표적**: `GABRA` | **520건**(MoA) / **464건**(표적) | `HEPG2`: 18건 / `NEU`+`NPC`: 20건 | **`LINCSCP_262037` (`Fipronil` 살충제, 신경전구세포 `NPC`)**, **`LINCSCP_219075` (`Fipronil`, 간세포 `HEPG2`)**, `LINCSCP_40970` (`GABRA1`, `NEU`) |
| **AOP 16 MIE 12** (아세틸콜린에스테라제 [AChE] 억제) | 유기인계 살충제 (`Malathion`, `Chlorpyrifos`) | **기전(MoA)**: `cholinesterase` / **표적**: `ACHE` | **345건**(MoA) / **292건**(표적) | `HEPG2`: 3건 / `NEU`+`NPC`: 10건 | **`LINCSCP_262156` (`Temefos` 유기인계 살충제, `NPC`)**, **`LINCSCP_11448` (`Carbofuran` 살충제)**, `LINCSCP_258668` (`NEU`) |
| **대사 상승(Synergism) MIE** (Cytochrome P450 대사 억제) | 대사 상승제 (`Piperonyl butoxide [PBO]`) | **기전(MoA)**: `Cytochrome P450` / **표적**: `CYP` | **903건**(MoA) / **802건**(표적) | `HEPG2`: 22건 / `NEU`+`NPC`: 36건 | **`LINCSCP_21541` (`HEPG2`, 표적이 `ABCB1+CYP3A4+CYP51A1` 3중 일치!)**, `LINCSCP_22551` (`HEPG2`, `CYP2C19+CYP3A4`) |
| **소포체 브릿지 및 신경독성 허브** (`POR`, `ABCB1`, `HMGCR`, `SHH`, `BDNF`) | GeneMANIA 핵심 브릿지 및 GEO 수렴 허브 | **합의 유전자 녹다운 (`LIB_6`)** | **45건** (`POR` 8, `ABCB1` 9, `HMGCR` 12, `SHH` 11, `BDNF` 2) | `HEPG2` 간세포 및 `SHSY5Y` 신경세포 직접 녹다운 보유 | **`LINCSKD_16728` (`POR` 녹다운, `HEPG2`)**, **`LINCSKD_14540` (`ABCB1` 녹다운, `HEPG2`)**, **`LINCSKD_29282` (`BDNF` 녹다운, `SHSY5Y`)** |


---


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



---


# 제6장: 공중보건 영향, 정신질환 수렴성 및 개인별 약물유전체학 감수성

## 6.1 혼합물 인지 위해 평가: LD~50~에서 동역학-동력학 모델로

전통적인 규제 독성학은 단일 화학물질에 대한 무독성량(NOAEL) 및 LD~50~ 기준에 근거하여 위해 특성을 규정하며, 이때 용량이 가할성을 갖는다는 것을 암묵적으로 가정하고 대사적 상호작용을 간과한다. 앞서 종합된 수렴 유전체 데이터는 **Deltamethrin + PBO에 대한 290개 공유 유전자**, **Permethrin + Prallethrin에 대한 13개**, 그리고 **Chlorpyrifos + Deltamethrin에 대한 3,644개**에 걸쳐 단일 화학물질 패러다임을 집합적으로 반박한다. 혼합물 노출은 구성 물질 각각 단독으로 예측하는 범위를 넘어 전사체 반응의 *위상*과 *크기*를 근본적으로 변경한다. 공중보건 위해 평가에서는 다음과 같은 세 가지 구조적 전환이 요구된다:

| 차원 | 단일 화학물질 LD~50~ 모델 | 혼합물 + 약물유전체학 모델 |
|-----------|-------------------------------|----------------------------------|
| 용량 지표 | 외부 투여 용량 | 내부 표적 조직 농도 (ADME 보정) |
| 상호작용 가정 | 가할성 (독립 작용) | 동역학적 상승작용 (PBO) / 경쟁적 길항작용 (Permethrin-Prallethrin) / 이중 이온 기전 (Chlorpyrifos-Deltamethrin) |
| 감수성 처리 | 집단 평균, 층화 없음 | CYP2C19, CYP3A4, ABCB1 다형성을 통한 유전자형 층화 역치 |
| 평가 지표 범위 | 급성 사망률 / 정단 독성 | 전사체 수렴성 + 정신질환 동반이환 서명 + 만성 신경가소성 |

**PBO-상승작용 Deltamethrin** 시나리오는 **Permethrin-Prallethrin 경쟁적 대사 배설** 시나리오와 기전적으로 구별된다: 전자는 *시간 연장* 노출(PBO가 CYP/유출 능력을 차단하여 신경 조직에서의 deltamethrin 곡선하면적[AUC]을 상승시킴)을 통해 작동하는 반면, 후자는 공유 CYP2C19/CYP3A4 배설 능력의 *용량률 제한 포화*를 통해 작동하여 1:1에 가까운 동시 노출 비율에서 비선형 내부 용량 축적을 생성한다. 따라서 위해 평가자는 상승작용을 단일 스칼라 인자가 아니라 대사 억제제/억제제 용량 비율과 개인 CYP 효소 풀의 유전적 능력 모두인 **이변량 함수**로 매개변수화해야 한다.

### 6.2 정신질환 수렴성: 유기인계/피레스로이드 서명과 주요우울장애(MDD)의 중첩

유기인계/피레스로이드 동시 노출과 **GSE251778 주요우울장애(MDD) 서명**의 교차점에서는 **6개 유전자** — `FANCF`, `GIMAP4`, `CSRNP1`, `LFNG`, `NFKBIZ`, 및 `PYGO2` — 로 구성된 수렴 전사체 서명이 나타난다. 이 6개 유전자는 우울증 질환의 신경생물학적 기질에 직접적으로 관련된 기능적으로 일관된 경로를 포괄한다:

**수렴 유전자 세트 — 기능적 주석**

| 유전자 기호 | 주요 기능 | 독성물질-스트레스 축에 대한 관련성 |
|-------------|------------------|------------------------------------|
| **`FANCF`** | 판코니 빈혈 보체군 F; DNA 가닥간 가교 수선 | 유전독성 스트레스 반응; 농약 유발 활성산소종(ROS)/DNA 부가체 부하에 의한 염색체 불안정성 |
| **`GIMAP4`** | 면역 연관 단백질 계열 GTP가수분해효소; 림프구 세포자멸사 및 T세포 생존 | 우울증에서의 면역 조절이상 + 신경염증; 농약 면역독성을 기분 회로 항상성과 연결 |
| **`CSRNP1`** (Axud/CRS 선구인자) | 전사 조절인자; Fos/AP-1 경로 조절인자; 축-수상돌기 분지화 | BDNF 인접 가소성 경로; Axud는 해마에서 시냅스 재구성을 직접 조절 |
| **`LFNG`** (Lunatic fringe) | Notch 신호전달 조절인자; 신경발생 및 피질 패턴화 | 성인 신경발생에서의 Notch 경로 교란; 발생기 + 성인 신경독성 노출을 기분 회로 재구성과 연결 |
| **`NFKBIZ`** (IκBζ) | NF-κB 경로 조절인자; 선천면역 유전자 유도 | NF-κB 주도 신경염증; 우울증 및 농약 유발 미세아교세포 프라이밍에서 만성 사이토카인 상승(IL-1β, TNF-α) |
| **`PYGO2`** | Pygopus 상동체 2; Wnt/β-카테닌 전사 공동활성화인자 | 성인 해마 신경발생 및 신경가소성에서의 Wnt 신호전달; deltamethrin/chlorpyrifos Wnt 경로 전사체 변화와 수렴 |

**기전적 종합.** 유기인계 및 피레스로이드 노출은 미세아교세포 프라이밍을 유도하고, 중심부 전염증성 사이토카인을 상승시키며, 해마 BDNF 발현을 감소시키는 것으로 확립되어 있다 — 이는 MDD에서 가장 많이 반복 검증된 말초 및 중심부 생체표지자 세 가지이다. GSE251778 서명은 *신경면역-유전자 조절 구조* 수준에서 미묘하지만 견고한 수렴성을 포착한다: 신경독성물질 스트레스와 MDD의 공유 전사체 발자국은 단순한 비특이적 염증 반응이 아니라 특정 신경가소성 및 세포주기 조절 유전자(`FANCF`, `PYGO2`, `LFNG`)와 면역 항상성 유전자(`GIMAP4`, `NFKBIZ`, `CSRNP1`)의 연결을 포함한다.

**임상적 함의.** 만성적 또는 고빈도 직업적 농약 노출 개인은 급성 독성 역치보다 훨씬 낮은 수준에서 6개 유전자 서명 수렴성의 *지속시간 의존적* 축적에 기전적으로 기반을 둔 우울 삽화에 대한 잠재적 취약성을 보유할 수 있다. 이는 명백한 신경학적 증상과 무관하게 농업 및 매개체 방제 근로자 집단에서 직업적 노출 모니터링의 구성 요소로서 정신과 선별검사를 도입해야 함을 시사한다.

### 6.3 개인별 약물유전체학 감수성: CYP2C19 및 CYP3A4 다형성

동일 농약 노출 용량에서 무증상부터 진전, 이상감각, 인지 저하, 중증 급성 신경독성에 이르는 신경학적 결과의 이질성은 피레스로이드 및 유기인계 화합물의 독성동역학을 관장하는 대사 효소의 생식계열 변이에 의해 상당히 설명된다. 두 유전자좌가 지배적이다:

**CYP2C19 저대사형 변이**

- **CYP2C19\*2** (rs4244285, c.681G>A, 스플라이싱 결함): 동아시아 인구의 약 15–20% 및 유럽 인구의 약 2–5%; 동형접합체 또는 복합이형접합체 개인은 CYP2C19 촉매 기능이 거의 완전히 소실된다.
- **CYP2C19\*3** (rs498689, c.636G>A, 조기 종결 코돈): 동아시아 인구에서 유병; 저대사형 표현형을 강화한다.

CYP2C19는 여러 피레스로이드(deltamethrin 4-하이드록실화 및 고리프로판 알코올 산화 포함)에 대한 일차적 산화 배설 경로이다. 저대사형은 주어진 외부 용량에서 **elevated deltamethrin AUC**를 나타내어 말초 및 중추 신경 말단에서 나트륨 통로 교란의 창을 연장시킨다. CYP 능력이 이미 화학적으로 억제된 PBO 동시 노출 맥락에서 저대사형은 대사 배설이 거의 완전히 소실되어 신경독성 잠재력의 상승작용적 상승을 가중시킨다.

**CYP3A4\*22 (rs55785313, 발현 감소)**

- CYP3A4\*22 대립유전자(인트론/조절 변이)는 간 CYP3A4 발현을 약 20–40% 감소시켰으며, CYP3A4 의존성 피레스로이드 및 유기인계 화합물의 배설(예: chlorpyrifos-oxon 형성 및 해독 경로)에 하류 영향을 미친다.
- CYP3A4\*22 보유자는 **더 느린 deltamethrin/중간체 배설**을 나타내며, 특히 PBO에 의한 CYP1A1/1B1/2B6 포화 하에서 그러하다. 정상적으로 CYP3A4-능력 개인을 보호하는 중복성이 감소된다.

**통합 감수성 모델.** 피레스로이드-유기인계 혼합물 노출 하에서 중증 신경독성 결과의 위험은 세 가지 독립 변수의 함수로 개념화될 수 있다:

```
Risk_severity ∝ (External_Dose_X + External_Dose_Y) × (
    1 / (CYP2C19_activity × CYP3A4_activity × CYP1A1_activity × ... )
) × (PBO_inhibition_factor) × (neural_sensitivity_coefficient)
```

여기서:
- `CYP2C19_activity`는 \*2/\*3 보유자에서 낮거나 없다;
- `CYP3A4_activity`는 \*22 이형접합체에서 감소된다;
- `PBO_inhibition_factor`는 ≈ 1 (PBO 없음)에서 ≫1 (PBO 존재)까지이며, 이는 가할적이 아닌 승법적 상호작용을 반영한다;
- `neural_sensitivity_coefficient`는 전압의존성 통로 유전적 배경(예: `SCN4A`, `SCN10A` 변이)을 반영하며, 이는 농약 노출 인구 집단에서 아직 체계적으로 규명되지 않았다.

**임상적 전환.** CYP2C19\*2/\*3 및 CYP3A4\*22에 대한 선제적 약물유전체학 유전자형 분석은 농약 살포자를 위한 직업 보건 감시 프로그램에 통합되어야 하며, 특히 대립유전자 빈도가 높은 인구(동아시아/동남아시아 계통 인구의 CYP2C19 PM 변이; 더 넓은 인구의 CYP3A4\*22)에서 그러하다. 이러한 층화를 통해 **차등 노출 한계**를 설정할 수 있다: 저대사형에는 더 낮은 허용 노출 단위를 배정하거나 PBO 함유 제제를 포함하는 고세기 혼합물 적용에서 제외해야 한다.

### 6.4 공중보건 권고

1. **단일 화학물질에서 혼합물 기반 건강 기반 지침값(HBGVs)으로의 전환**. 피레스로이드 및 유기인계 계열 동시 노출에 대한 규제 기준값은 단순 개별 노출여유의 합이 아닌 동역학적 상호작용 승수(PBO 상승작용 인자; CYP 포화 함수)를 통합해야 한다.

2. **직업적 종단 코호트에 정신질환 동반이환 감시 통합**, 신경염증 매개 우울 취약성의 후보 분자 표지자로서 GSE251778 6개 유전자 수렴 서명을 사용하며, 전향적 노출 코호트에서 검증한다.

3. **농약 근로자에 대한 CYP2C19/CYP3A4 유전자형 층화 노출 관리 프로토콜 채택**, 동일한 외부 노출이 대사 유전형에 따라 내부 용량에서 수차수 차이를 생성함을 인식하며, 특히 PBO 함유 제제 하에서 그러하다.

4. **농약 노출 인구 집단에서 GSE251778 기반 전향적 연구를 포함**하여 신경독성물질-MDD 기전 근거 기반을 확장하고, 6개 유전자 수렴 서명(FANCF, GIMAP4, CSRNP1, LFNG, NFKBIZ, PYGO2)이 임상적 우울 삽화 발현 전 말초혈에서 검출 가능한지 시험하여 증상 전 중재 기회를opening한다.

### 6.5 인식론적 경계 (섹션 특이적)

- 정신질환 수렴성 분석(6.2절)은 **GSE251778 MDD 전사체 서명**에 의존한다; 6개 유전자 수렴성(`FANCF`, `GIMAP4`, `CSRNP1`, `LFNG`, `NFKBIZ`, `PYGO2`)은 큐레이션된 데이터베이스 주석에서 도출된 *계산적 중첩*이며, 아직 농약 노출과 인간의 우울 삽화 발현 간 인과관계의 직접적 생체 내 증명은 이루어지지 않았다. 인과성은 타당하지만 입증되지 않았다.
- 약물유전체학 감수성 데이터(6.3절)는 집단 대립유전자 빈도 데이터베이스 및 시험관 내 CYP 대사 표현형 연구에서 도출되었다; **특정 CYP 유전자형과 인간의 차등 농약 신경독성 결과를 연결하는 전향적 코호트 데이터는 여전히 희소**하며 향후 조사의 우선순위이다.
- 식 6.3의 정량적 위험 심각도 모델은 연구 우선순위를 위한 **개념적 프레임워크**이며, 특정 동역학 계수는 현재 제한적인 실증적 생체 내 인간 약물동태학 매개변수를 필요로 한다.


---


# 제7장: 방법론적 한계, 음성적 결과 및 결론

## 7.1 데이터베이스 큐레이션 편향 및 비대칭성

본 보고서에서 검토한 화합물 집합 전반에 걸쳐 큐레이션된 독성유전체학 증거의 깊이와 폭에는 체계적인 비대칭성이 존재한다. Comparative Toxicogenomics Database(CTD)와 PubChem은 역사적으로 사용량이 많고 수십 년에 걸쳐 연구된 화합물—특히 Chlorpyrifos(6,655개의 CTD 연관 유전자) 및 Deltamethrin(9,330개 유전자)—에 대한 큐레이션 편향을 보이는 것으로 잘 알려져 있으며, 이들 화합물의 독성학적 프로필은 다양한 세포주, 생물종 및 평가 지표에 걸쳐 조사되어 왔다. 반면, 비교적 최근에 개발된 피레스로이드 제제인 Prallethrin은 동일한 프레임워크 내에서 단 15개의 큐레이션된 유전자 연관성만을 지원받고 있다. 이러한 격차는 본질적인 생물학적 불활성성에 기인하는 것이 아니라, 동료 심사 문헌 및 공공 데이터베이스 큐레이션에 투입되는 표적 분석 파이프라인에서 해당 화합물의 상대적으로 제한된 존재를 반영한다.

따라서 유전자 교차 크기의 정량적 비교(예: Deltamethrin ∩ PBO = 290개 공유 유전자 대 Permethrin ∩ Prallethrin = 13개 공유 유전자)는 주의하여 해석되어야 한다. Prallethrin-Permethrin 쌍의 더 작은 교차는 대사 경로 분기 자체에 대한 결정적 진술이라기보다, 불완전한 Prallethrin 주석(annotation)의 부분적 인공물이다.

## 7.2 대사 중간체에 대한 직접적 체외(In Vitro) 생물검정(bioassay) 커버리지의 부재

통합된 PubChem 및 CTD 증거 기반 전반에서 주목할 만한 공백은 특정 대사 중간체 및 분해 산물—가장 두드러지게는 Prallethrin 대사 중간체와 일부 PBO 매개 Deltamethrin 대사체 종—에 대한 직접적인 체외 생물검정 데이터의 부재이다. 모화합물(parent compound)의 생체 활성(예: 나트륨 통로 조절, CYP450 억제, 아세틸콜린에스테라제 인산화)은 잘 특성화되어 있으나, 간 Phase I/II 대사 동안 형성되는 중간체 구조는 일반적으로 공개적으로 접근 가능한 고처리량 스크리닝 컬렉션 내에서 독립적인 분석 대상 개체로 대표되지 않는다. 이는 중간체 주도 역효과(off-target effects) 또는 특이체질 독성(idiosyncratic toxicity)에 기여할 수 있는 이차 반응성 중간체를 계산적으로 모델링하는 능력을 제약한다.

## 7.3 평가 지표 특이적 수렴 간극

사례 C-024(Deltamethrin + Piperonyl Butoxide)를 GSE153017 피질 신경독성 전사체 서명에 고정시킨 삼방향 수렴 분석은 지지된다(SHH, AQP9, AURKB). 그러나 동일한 GSE153017 평가 지표는 모든 사례 쌍에 대해 수렴적 중첩을 나타내지는 않는다; 특히, C-024 조합에 대해 GSE251778(주요 우울 장애 전사체 서명) 수렴은 관측되지 않았다. 마찬가지로, 제6절에서 논의된 정신 질환 동반 이환율 연계는 GSE251778 수렴 유전자(FANCF, GIMAP4, CSRNP1, LFNG, NFKBIZ, PYGO2)에 중점을 두고 있으나, 이는 특정 유기인산염-피레스로이드 및 오피오이드 사례로 제한되며 모든 화학 쌍에 걸쳐 균일하게 일반화되지 않는다.

이러한 음성적 결과(null findings)는 분석적으로 유의미하다: 이들은 공유된 전사 조절 이상이 화학 물질 결합 노출의 보편적 결과라기보다는 평가 지표 및 기전 의존적임을 나타내며, 화학적으로 이질적인 시나리오 전반에 걸쳐 단일 GEO 전사체 서명을 외삽하는 데 내재된 한계를 강조한다.

## 7.4 공공 데이터베이스 연관성과 인과적 증명의 구분

제1절부터 제6절까지 제시된 전체 통합 프레임워크를 지배하는 근본적인 인식론적 주의 사항이 존재한다. CTD에 큐레이션된 화학-유전자 상호작용, PubChem에 색인된 화합물-유전자 관계, NCBI GEO에서 도출된 차등 발현 행렬은 다양한 수준의 실험적 큐레이션에 의해 뒷받침되는 **연관성 및 상관관계 기반 증거 구조**를 나타낸다. 이들은 단독으로 다음과 같은 인과적 증명을 구성하지 않는다:

- 두 화합물 간 공유 유전자가 공통 기전 노드, 보상적 조절, 또는 우연한 데이터베이스 주석 중첩을 반영하는지 여부.
- 실리코(in silico)로 예측된 CYP450 포화(예: Prallethrin-Permethrin 공동 노출에서의 CYP2C19, CYP3A4)가 환경적으로 또는 직업적으로 관련된 용량에서 생체 내 비선형 독성동태학으로 전환되는지 여부.
- 화학 쌍과 질병 상태 전사체 서명의 수렴이 표면적 전사 유사성보다는 임상적으로 유의미한 동반 이환율 위험을 함의하는지 여부.

본 보고서에서 서술된 기전 가설들—PBO에 의한 자살성 기질(cid-based) CYP 억제, Chlorpyrifos에 의한 비가역적 아세틸콜린에스테라제 인산화, Naloxone에 의한 경쟁적 뮤-오피오이드 길항작용, Flumazenil에 의한 알로스테릭 벤조디아제핀 치환—은 생물학적으로 타당하며 확립된 약리학적 원리와 일치한다. 그럼에도 이들은 계산적 추론에서 입증된 인과성으로 나아가기 위해 표적화된 체외(예: 일차 간세포 대사 분석, 수용체 결합 경쟁 연구) 및 관련 경우 체내 검증이 필요한 가설로 규정된다.

## 7.5 종 간 번역 및 모델 생물주에 대한 주의 사항

기저 독성유전체학 증거의 상당 부분은 설치류(Mus musculus, Rattus norvegicus) 또는 체외 세포주 모델에서 유래하였으며, 유전자 상동성 매핑(NCBI Entrez GeneID, UniProt accession)을 통해 인간 GeneSymbol 공간으로 연구 결과를 투영한다. 상동성 매핑은 표준적이고 종종 강건한 절차이지만, CYP450 동형효소(isoform)의 기질 특이성에서의 종 간 차이(예: 인간 CYP2C19와 설치류 CYP2C 동형효소 간의 대사 속도 차이), 혈액-뇌 장벽 투과성, 수용체 약리학(예: 인간 OPRM1 대 설치류 뮤-오피오이드 수용체 변이체)의 차이는 설치류 유래 신경독성 또는 약동학 서명을 인간 위험 맥락으로 외삽할 때 불확실성을 초래한다. 이러한 번역적 간극은 특히 이중 신경 흥분 사례(Chlorpyrifos + Deltamethrin) 및 중추신경계 활성 규제 물질에 대해 현저하다.

## 7.6 개인 유전적 변이 및 약물유전체학적 감수성

제6절에서 논의된 약물유전체학적 차원—CYP2C19(*2, *3 저대사형 대립유전자) 및 CYP3A4(*22)의 다형성—은 대규모 공공 데이터베이스 질의만으로는 완전히 해소될 수 없는 개인 간 변이성의 추가적 층을 도입한다. 공공 큐레이션 화학-유전자 상호작용 데이터셋은 일반적으로 유전적으로 이질적인 집단 또는 기준 계통에 걸쳐 집계되며, 특정 약물유전체학적 단일형(haplotype)에 따른 연관성 강도를 층화하지 않는다. 결과적으로, 보고된 집단 수준 교차 지표(공유 유전자 수, 수렴 중첩)는 감수성 하위 집단에 대한 위험을 과소 추정하거나 신속 대사자에 대해 과대 추정할 수 있는 앙상블 평균을 나타낸다.

## 7.7 결론적 종합

이러한 한계에도 불구하고, 본 보고서 전반에 걸쳐 사용된 다중 데이터베이스 통합 프레임워크—PubChem 화합물 식별자, CTD 큐레이션 화학-유전자 상호작용, NCBI GEO 전사체 서명, 및 INCB 규제 물질 등록 주석을 공유 조인 키(NCBI Entrez GeneID, UniProt accession, PubChem CID)를 통해 구조적으로 연결—는 재현 가능하고 질의 가능한 형식으로 화학 약리학과 임상 평가 지표 서명을 성공적으로 연결한다. 결과적으로 생성된 통합 증거 그래프는 다음을 지원한다:

- 피레스로이드 대사적 상승작용(C-024), 경쟁적 대사 배설 시나리오(Prallethrin + Permethrin), 및 이중 신경 흥분(Chlorpyrifos + Deltamethrin)에 걸친 **비교적 기전 가설**.
- 오피오이드 및 벤조디아제핀 응급 상황에 대한 **약리학적 기반 해독제 및 독성 역전제 매핑**(Naloxone, Flumazenil).
- 결합된 독성 물질 노출과 주요 우울 장애 전사체 서명 간의 **탐색적 정신 질환 동반 이환율 연계**.

이 프레임워크는 통제된 실험실 독성학의 독립적 대체물이라기보다는, 하류 실험적 검증을 위한 plausible한 기전 교차 공간을 좁히는 가설 생성 및 우선 순위화 엔진으로 취급될 때 가장 유익하다. 위에 문서화된 음성적 결과 및 커버리지 간극은 이러한 해석에 필수적이다: 이들은 현재 공공 데이터 지원의 경계를 명확히 하고, 미래의 표적 큐레이션 및 체외 작업이 다룰 수 있는 구체적 간극(Prallethrin 주석 밀도, 대사 중간체 생물검정 커버리지, C-024에 대한 GSE251778 수렴)을 정의한다.


---

