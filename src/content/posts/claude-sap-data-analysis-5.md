---
title: "돈 들이지 않고, SAP 정책 안에서 — 클로드로 SAP 데이터를 묻는 현실적인 답"
subtitle: "무료·실시간·외부 AI 직결·정책 준수, 넷을 다 가질 수는 없다"
description: "클로드(Claude)로 SAP 데이터를 즉문즉답하는 구성이 SAP API Policy 앞에서 어디까지 가능한지, 정책 안의 실시간 경로와 그 비용, 그리고 추가 비용 없이 정책 안에서 쓰는 길(고정 배치와 사본 조회)과 그 대가를 정리했습니다."
date: 2027-01-17T09:00:00+09:00
category: ai-agent
tags: ["클로드", "Claude", "SAP", "SAP API Policy", "MCP", "스테이징", "AI 데이터 분석"]
series: "클로드로 SAP 데이터 분석하기"
seriesOrder: 5
draft: true
---
> **먼저 읽어 주세요 — SAP 확인이 우선입니다.** 이 연재는 테스트 환경에서 직접 붙여 본 기록입니다. SAP API Policy(v.4.2026a)는 AI 에이전트가 SAP API를 부르는 구성과 우회 경로에 제한을 두고 있고, 어떤 구성이 허용되는지는 시스템·계약·연결 방식에 따라 해석이 달라질 수 있습니다. 이 글의 구성을 운영 환경에 가져가기 전에는 **우리 계약과 구성을 SAP에 서면으로 확인하고, 그 결과를 이 글보다 우선**해 주세요. 정책의 배경은 [ODP-RFC 글](/posts/sap-odp-rfc-block-2026/)에 정리했습니다.

연재를 네 편 쓰고 나니 질문이 두 개 남았습니다. 하나는 "클로드에게 SAP 데이터를 실시간으로 묻는 것, 정책 안에서 되는가"이고, 다른 하나는 "되더라도 돈이 드는가"입니다. 현장에서 실제로 받는 질문도 결국 이 둘입니다. 이번 글은 그 답을 정리한 것입니다.

결론부터 적습니다. **무료, 실시간, 외부 AI 직결, 정책 준수 — 이 넷을 한꺼번에 가질 수는 없습니다.** 하나를 내려놓아야 하고, 돈을 들이지 않으면서 정책 안에 머물려면 내려놓을 것은 실시간입니다.

## 정책이 막는 것은 '즉문즉답'이 아니다

먼저 오해 하나를 풀어 두겠습니다. SAP API Policy가 AI로 SAP 데이터를 묻는 것 자체를 막는 것은 아닙니다. 막는 것은 **누가, 어떤 길로 부르느냐**입니다.

- **2.2.2항 (a)** — SAP가 승인한 아키텍처·경로를 거치지 않으면, API 호출을 스스로 계획·선택·실행하는 (반)자율·생성형 AI와의 연동을 금지합니다.
- **2.2.2항 (b)** — 같은 조건에서, 체계적·대규모 추출이나 복제를 위한 API 사용을 금지합니다.
- **3항** — 프록시·게이트웨이·커스텀 코드 같은 우회도 금지합니다.

이 연재의 구성, 즉 클로드가 MCP 서버의 도구를 골라 S/4HANA를 실시간으로 부르는 모양은 (a)에 가장 가깝습니다. 클로드가 카탈로그 항목을 고르는 순간 "AI가 호출을 선택"하는 셈이기 때문입니다. 그래서 운영 환경에서 실시간 즉문즉답을 하려면 정책을 피할 방법을 찾을 것이 아니라 **정책 안의 길**을 골라야 합니다.

## 정책 안의 실시간 길, 그리고 통행료

SAP가 지금까지 승인 경로의 예로 든 것을 실시간 질의에 맞춰 보면 이렇습니다.

| 길 | 어떻게 | 무엇을 감수하나 |
|---|---|---|
| Joule · Joule Studio 에이전트 | SAP 에이전트가 MCP 도구를 부름 | [3편](/posts/claude-sap-data-analysis-3/)에 적은 신원 전달 문제, 사용량 과금 |
| SAP Integration Suite를 거치는 MCP | 자체 MCP 서버 앞에 SAP의 API 관문을 둠 | Integration Suite 구독 |
| BDC · Datasphere 짧은 주기 복제 | 승인된 추출 경로로 자주 옮기고 AI는 사본을 봄 | 복제 주기만큼의 지연, CU 비용 |
| SAP 안의 클로드 | 2026년 5월 발표된 SAP–Anthropic 통합 | 아직 계획 단계, 제공 시기 미정 |

어느 길이든 **통행료**가 있습니다. [데이터 활용 글](/posts/sap-data-usage-limits-2026/)에서 이 구조를 "연결은 해도 되는데 톨게이트는 SAP 것을 지나가라"고 적은 적이 있는데, 실무에서는 그 톨게이트가 구독료와 사용량 비용으로 돌아옵니다. BDC 쪽 비용은 [비용 계산 글](/posts/sap-bdc-data-movement-cost-2026/)에 따로 계산해 두었습니다.

이미 그 통행료를 내고 있는 회사라면 이야기가 다릅니다. 인터페이스용으로 Integration Suite를 이미 쓰고 있거나 BTP 크레딧이 남아 있다면, 새 구독이 아니라 추가 사용량만 붙습니다. 문제는 그런 기반이 없는 회사입니다. 자연어로 몇 가지 묻자고 새 구독을 들이기는 부담스럽습니다.

## 돈을 들이지 않는 세 가지 길

### 1. 고정 배치로 집계값을 꺼내고, 클로드는 사본만 본다

가장 현실적인 길입니다.

- 하루 한두 번, **정해진 프로그램**이 필요한 **집계값만** 꺼내 우리 쪽 저장소(로컬 DB나 파일)에 둡니다.
- 클로드는 그 사본만 읽습니다. **SAP를 부르는 도구는 아예 갖지 않습니다.**
- 꺼내는 수단은 이미 가진 것으로 충분합니다. Public Cloud는 released API나 커스텀 CDS를 통신 설정으로 노출하면 되고(구독에 포함), On-Premise와 ECC는 자체 ABAP으로 됩니다. [4편](/posts/claude-sap-data-analysis-4/)의 ECC 구성 — 함수모듈과 HTTP 서비스 — 이 그대로 이 길입니다.

추가로 드는 것은 개발 공수뿐입니다. AI 쪽 비용은 이미 쓰고 있는 클로드 구독이면 됩니다.

이 길이 정책 앞에서 설명하기 쉬운 이유는 (a)에서 벗어나기 때문입니다. 클로드는 SAP API를 계획하지도, 고르지도, 실행하지도 않습니다. 다만 아래 "사본이 풀지 못하는 것"에서 적듯이, 문제가 사라지는 것이 아니라 **사본을 채우는 단계로 옮겨 갈 뿐**입니다.

### 2. 사람이 다리가 된다

정책 리스크가 0인 길입니다.

- 클로드가 "이 화면에서 이 조건으로 조회하세요"를 알려 줍니다.
- 사람이 SAP 표준 화면(조회 앱, 분석 앱 등)에서 직접 조회하고, 결과를 붙여 넣습니다.
- 클로드는 그 결과를 해석하고, 다음에 볼 곳을 짚어 줍니다.

AI가 SAP를 부르지 않으니 정책 문제가 없고, 비용도 들지 않습니다. 대신 번거롭습니다. [2편](/posts/claude-sap-data-analysis-2/)의 질의 콘솔에 있는 [질의 복사]를 반대 방향으로 쓰는 셈입니다.

### 3. 이미 산 SAP 기능 안에서

S/4HANA Public Cloud의 내장 분석, 회사가 SAP Analytics Cloud를 쓰고 있다면 그 안의 자연어 질의처럼 **이미 라이선스에 들어 있는 기능**을 쓰는 길입니다. 정책 걱정도 추가 비용도 없습니다. 대신 답의 자유도와 품질은 이 연재에서 만든 구성에 못 미칩니다. 고급 AI 기능에는 별도 사용량 과금이 붙는 경우가 있으니, 어디까지가 포함 범위인지는 계약에서 확인해야 합니다.

## 사본이 풀지 못하는 것

1번 길을 고르면 세 가지를 따로 챙겨야 합니다.

**채우는 방식이 2.2.2항 (b)에 걸릴 수 있습니다.** 사본은 결국 복제입니다. 범용 테이블 읽기로 원시 행을 매일 대량으로 당겨오면 "체계적·대규모 추출"이라는 질문을 바로 받습니다. 그래서 [ODP-RFC 글](/posts/sap-odp-rfc-block-2026/)의 원칙대로 **용도별 고정 조회**로 만들고, 원시 행이 아니라 **카탈로그 항목에 필요한 집계값**만 꺼내는 편이 설명하기 쉽습니다. 그래도 회색지대이니 SAP 확인 대상입니다.

**사본이 캐시처럼 동작하면 3항의 우회가 됩니다.** 질문이 오면 그때 SAP에서 가져와 잠깐 담아 두는 구조라면, 실시간 조회에 프록시를 하나 끼운 것과 다르지 않습니다. 사본은 **질문과 무관하게 정해진 일정에만** 채워져야 하고, 클로드의 질문이 SAP 호출을 일으키는 길은 어디에도 없어야 합니다. 사본을 "지금 새로 고치는" 도구를 클로드에게 열어 두는 것도 같은 이유로 안 됩니다.

**권한이 ERP 밖으로 나갑니다.** 이게 가장 큰 대가입니다. 실시간 구성에서는 질문할 때마다 사용자 신원이 S/4HANA까지 가고, 데이터 권한(DCL)이 범위를 정했습니다. 사본을 만들면 S/4HANA는 배치를 돌리는 계정 하나만 봅니다. [4편](/posts/claude-sap-data-analysis-4/)에 적은 회사코드·조직축 권한을 사본 쪽에서 다시 지켜야 합니다. 돈이 들지 않는 방법은 둘입니다.

- 사본을 **범위별로 따로 만든다** — 회사코드별 파일이나 스키마로 나누고, 사람마다 자기 범위의 사본만 붙인다.
- MCP 서버의 **인가 규칙으로 사본을 거른다** — 이미 만들어 둔 사용자별 범위 등록을 사본 조회에 그대로 적용한다.

어느 쪽이든 "권한은 ERP가 판단한다"는 원칙에서 한 발 물러나는 것이고, 사본의 범위와 S/4HANA의 역할을 계속 맞춰야 하는 일이 새로 생깁니다. 이 점은 숨기지 말고 밝혀 두는 것이 맞습니다.

## 질의 카탈로그와 짝지어 보면

[2편](/posts/claude-sap-data-analysis-2/)에서 나눈 세 층에 이 길들을 짝지으면 이렇게 됩니다.

| 층 | 성격 | 길 |
|---|---|---|
| 0층 · 대시보드 | 매일 보는 핵심 지표 | 고정 배치 사본 — 하루 전 기준으로 충분 |
| 1층 · 질의 카탈로그 | 자주 묻는 정형 질문 | 고정 배치 사본 — 항목별 집계값을 미리 담아 둠 |
| 2층 · 심화 질의 | 그때그때 다른 질문 | 사본 범위 안에서만 답하거나, 사람이 다리가 되거나, 정책 안의 실시간 길로 |

카탈로그는 처음부터 "미리 정해 둔 질문"이라 사본과 궁합이 좋습니다. 매일 묻는 질문 대부분은 하루 전 숫자로도 업무에 지장이 없었습니다. 진짜 실시간이 필요한 질문은 생각보다 적고, 통행료는 그 소수에만 내면 됩니다.

## SAP에 보낼 질의서 — 가져다 쓰셔도 됩니다

결국 답은 SAP의 확인에서 나옵니다. 그런데 "데이터를 꺼내도 되나요"라고 물으면 "정책을 따르십시오"라는 답이 돌아오기 쉽습니다. 답을 받으려면 **우리 구성을 구체적으로 적고, 질문을 좁히고, 어떤 형태로 답해 달라는지까지** 적어야 합니다. 이 연재를 쓰며 정리한 질문을 양식으로 묶었습니다. 필요한 분은 빈칸을 채워 SAP 계정 담당을 통해 보내시면 됩니다.

몇 가지만 미리 적어 둡니다.

- 이 양식은 **법률 자문이 아닙니다.** 실제 문구와 계약 반영은 회사 법무와 함께 정하세요.
- **협상력이 있을 때** 보내는 것이 좋습니다. 계약 갱신, RISE 전환, 신규 구독 시점입니다.
- 영업 담당의 이메일보다 **근거 문서와 판을 적은 공식 회신**, 더 좋게는 **주문서·계약 부속서의 조항**이 힘이 있습니다.
- SAP 파트너와 함께 파트너 채널로 올리거나, 같은 고민을 가진 회사들이 사용자 그룹을 통해 모아 묻는 것도 방법입니다.

### 1. 우리 구성

| 항목 | 적을 내용 (예시) |
|---|---|
| 대상 시스템 | 예: ECC 6.0 EhP6 온프레미스 / S/4HANA 2025 온프레미스 / S/4HANA Cloud Public Edition |
| 꺼내는 방식 | 예: 고객 네임스페이스 ABAP 함수모듈 + HTTP 서비스 / ODP over OData / 공개 OData API / SAP Integration Suite iFlow |
| 주기와 양 | 예: 하루 1회, 정해진 일정, 업무 영역별 집계값 수천 행 (원시 전표 행 아님) |
| 꺼낸 데이터의 위치 | 예: 사내 DB / 클라우드 데이터 플랫폼 |
| 목적 | 예: 사내 경영 분석, 자연어 질의(AI) |
| AI의 관여 방식 | 예: AI는 사본만 조회하고 SAP API를 직접 호출하지 않음 / AI가 MCP 서버를 통해 SAP OData를 실시간 호출함 |
| 사용자 권한 처리 | 예: 사용자 신원을 SAP까지 전달하고 CDS 데이터 권한 적용 / 사본 쪽에서 회사코드별로 범위 제한 |
| 기준 문서 | SAP API Policy v.4.2026a, SAP Note 3255746(v12) — 질의 시점의 최신 판으로 고쳐 적기 |

### 2. 질문

1. **정기 반출.** 위 방식으로 업무 영역별 집계값을 정해진 일정에 고정 프로그램으로 꺼내는 것이 API Policy 2.2.2항 (b)의 "체계적·대규모 추출·복제"에 해당합니까? 해당한다면 허용되는 조건(빈도·양·형태)이나 대신 써야 할 경로는 무엇입니까?
2. **사람이 실행하는 고정 질의.** 사용자가 화면에서 직접 실행하고 미리 정해 둔 조회만 도는 앱은 2.2.2항 (a)의 "(반)자율·생성형 AI와의 연동"에 해당합니까?
3. **AI 실시간 조회의 경로.** BTP에 올린 고객 자체 MCP 서버를 SAP Integration Suite(MCP Gateway·API Management) 뒤에 두면, 2.2.2항이 말하는 SAP가 승인한 아키텍처로 봅니까? 아니라면 승인된 경로는 무엇입니까?
4. **Integration Suite를 통한 반출.** Integration Suite iFlow로 ODP over OData나 고객 자체 ABAP을 정기 호출해 데이터를 외부로 보내는 것은 2.2.2항 (b)의 대상입니까?
5. **ODP-RFC.** SAP Note 3255746에서 말하는 ODP-RFC 사용 제한이 SAP 제품(Integration Suite, Data Services 등)을 거치는 경우에도 적용됩니까?
6. **라이선스.** 위 구성이 디지털 액세스(간접 사용) 과금이나 추가 라이선스의 대상입니까?
7. **우선순위와 유예.** 우리 계약과 API Policy가 다를 때 무엇이 우선합니까? 이번에 확인받은 구성은 이후 정책이 바뀌어도 일정 기간(예: S/4HANA 전환 완료 시점까지) 유지될 수 있습니까?

### 3. 요청하는 회신 형태

- 근거로 삼은 문서와 판(API Policy, 해당 SAP Note)을 명시한 **서면 회신**
- 허용된다면 그 범위와 조건, 허용되지 않는다면 대신 쓸 경로
- 가능하다면 확인된 구성과 유예 기간을 **주문서 또는 계약 부속서에 반영**

<details>
<summary>English version of the questions</summary>

1. **Scheduled extraction.** Does extracting aggregated business data on a fixed schedule with a fixed program, as described above, fall under "systematic or large-scale extraction or replication" in Section 2.2.2(b) of the SAP API Policy? If so, under what conditions (frequency, volume, form) is it permitted, or which path should be used instead?
2. **Fixed queries run by users.** Does an application in which users manually trigger only predefined queries fall under Section 2.2.2(a), integration with (semi-)autonomous or generative AI systems?
3. **Path for real-time AI queries.** If a customer-built MCP server on SAP BTP is placed behind SAP Integration Suite (MCP Gateway / API Management), is it considered an SAP-approved architecture under Section 2.2.2? If not, what is the approved path?
4. **Extraction via Integration Suite.** Is scheduled extraction to external systems through Integration Suite iFlows calling ODP over OData or customer ABAP subject to Section 2.2.2(b)?
5. **ODP-RFC.** Do the restrictions on ODP-RFC in SAP Note 3255746 also apply when ODP-RFC is used through SAP products such as Integration Suite or Data Services?
6. **Licensing.** Is the configuration above subject to Digital Access (indirect use) charges or additional licenses?
7. **Precedence and grandfathering.** If our contract and the API Policy differ, which prevails? Can the configuration confirmed here remain permitted for a defined period (e.g., until our S/4HANA migration is complete) regardless of later policy changes?

Please reply in writing, citing the documents and versions relied upon (API Policy, relevant SAP Notes), and, where possible, reflect the confirmed configuration and grandfathering period in our order form or a contract addendum.

</details>

## 시작 전 체크리스트

- [ ] 실시간이 꼭 필요한 질문과 하루 전 숫자로 충분한 질문을 나눴는가
- [ ] 클로드가 가진 도구 가운데 SAP를 직접 부르는 것이 없는가 (갱신 도구 포함)
- [ ] 사본은 질문과 무관하게 정해진 일정에만 채워지는가
- [ ] 원시 행이 아니라 용도에 맞춘 집계값만 꺼내는가
- [ ] 사본 쪽에서 사용자별 범위를 어떻게 지킬지 정했는가
- [ ] 이미 내고 있는 SAP 구독(Integration Suite, BTP 크레딧, SAC 등)으로 쓸 수 있는 것이 있는지 확인했는가
- [ ] 위 질의서로 우리 구성을 SAP에 서면으로 물었는가

---

**참고**

- SAP, [SAP API Policy (latest)](https://help.sap.com/doc/sap-api-policy/latest/en-US/API_Policy_latest.pdf) 2.2.2항·3항
- 이 블로그, [SAP 데이터를 꺼내던 뒷문이 닫히고 있습니다 — ODP-RFC 차단과 AI 시대의 데이터 통로](/posts/sap-odp-rfc-block-2026/)
- 이 블로그, [가져온 SAP 데이터, 어디까지 써도 될까](/posts/sap-data-usage-limits-2026/)
- 이 블로그, [그래서 얼마나 드나 — SAP 데이터가 BDC를 거쳐 가는 길의 비용 계산](/posts/sap-bdc-data-movement-cost-2026/)

---

*글쓴이 돌삐 — 데이터와 AI, 현장의 기록. 이 블로그의 글은 개인 의견이며 소속 회사의 공식 입장이 아닙니다.*
