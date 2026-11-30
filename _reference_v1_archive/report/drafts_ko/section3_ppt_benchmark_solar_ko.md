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