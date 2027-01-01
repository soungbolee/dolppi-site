---
title: "Joule로 붙일까, 클로드로 붙일까 — 같은 S/4HANA를 두 길로 연결해 보니"
subtitle: "서버는 하나, 들어오는 문은 둘. 연결·권한·정책에서 갈린 지점"
description: "같은 S/4HANA CDS 뷰와 같은 MCP 서버를 SAP Joule Studio와 클로드(Claude) 커넥터 두 길로 연결해 본 기록. 연결 설정, 로그인과 사용자 권한 전달, SAP API Policy 앞에서의 위치, 고르는 기준을 비교했습니다."
date: 2027-01-03T09:00:00+09:00
category: ai-agent
tags: ["클로드", "Claude", "Joule", "Joule Studio", "SAP", "S/4HANA", "MCP", "OAuth"]
series: "클로드로 SAP 데이터 분석하기"
seriesOrder: 3
draft: false
---
> **먼저 읽어 주세요 — SAP 확인이 우선입니다.** 이 연재는 테스트 환경에서 직접 붙여 본 기록입니다. SAP API Policy(v.4.2026a)는 AI 에이전트가 SAP API를 부르는 구성과 우회 경로에 제한을 두고 있고, 어떤 구성이 허용되는지는 시스템·계약·연결 방식에 따라 해석이 달라질 수 있습니다. 이 글의 구성을 운영 환경에 가져가기 전에는 **우리 계약과 구성을 SAP에 서면으로 확인하고, 그 결과를 이 글보다 우선**해 주세요. 정책의 배경은 [ODP-RFC 글](/posts/sap-odp-rfc-block-2026/)에 정리했습니다.

SAP 데이터를 AI에게 물어보게 하려는 회사가 가장 먼저 듣는 질문은 대개 이것입니다. "Joule 쓰면 되는 거 아니에요?" 반대로 클로드를 써 본 사람은 "그냥 클로드에 붙이면 되잖아요"라고 합니다.

저는 둘 다 해 봤습니다. S/4HANA 테스트 환경의 분석용 CDS 뷰(운전자본, 매출채권, 매입채무, 재고, 판매 등)를 OData로 읽는 MCP 서버를 하나 만들고, 그 서버를 **SAP Joule Studio**와 **클로드 커넥터** 양쪽에 붙였습니다. 서버는 같고 들어오는 문만 다릅니다. 그런데 문이 다르니 막히는 곳도, 지켜야 할 것도 달랐습니다. 이 글은 그 차이를 적은 것입니다.

서버를 어떻게 설계해야 하는지(질문 단위 도구, 서버 집계, 응답에 적용 범위 담기)는 두 길 모두 똑같았고, 회사 블로그의 [Joule Agent와 MCP로 S/4HANA에 자연어로 질문하기](https://blog.aspn.co.kr/joule-agent-mcp-s4hana)에 자세히 정리해 두었습니다. 여기서는 **두 길이 갈리는 지점**만 다룹니다.

## 한눈에 보는 차이

| | Joule Studio | 클로드 커넥터 |
|---|---|---|
| 서버를 붙이는 곳 | BTP 서브계정의 Destination | 클로드의 사용자 지정 커넥터 (공개 인터넷 주소) |
| 로그인 | Destination이 서버에 접속 | 사용자가 OAuth로 직접 로그인 |
| 사용자 권한 전달 | 기존은 서비스 신원, 새 버전은 사용자 신원 (SAP API만) | 로그인한 사람의 신원을 ERP까지 이을 수 있었음 |
| SAP API Policy 앞에서 | SAP가 예로 든 승인 경로 | SAP 바깥의 AI — 계약·정책 확인 필요 |
| 쓰는 사람의 화면 | SAP 업무 화면 안 | 클로드 대화창 (다른 업무 도구와 함께) |

표만 보면 한쪽이 더 나아 보일 수 있지만, 실제로는 **권한과 정책이 서로 반대 방향으로 갈렸습니다.** 아래에서 하나씩 적습니다.

## 1. 연결 — Joule은 설정 두 줄, 클로드는 로그인과의 씨름

**Joule 쪽**은 제가 쓴 기존(classic) Joule Studio 기준으로, BTP 서브계정에 HTTP Destination을 만들고 Agent Builder의 도구 목록에서 고르면 됩니다. 놓치기 쉬운 것은 두 가지였습니다.

- Destination 추가 속성 `sap-joule-studio-mcp-server = true`가 없으면 Joule Studio의 MCP 서버 목록에 아예 나타나지 않습니다.
- Destination URL은 서버 루트까지만 적습니다. `/mcp`는 Joule Studio 쪽에서 붙입니다.

이 두 가지를 알고 나면 연결 자체는 금방 끝납니다.

**클로드 쪽**은 연결보다 로그인에서 시간을 훨씬 많이 썼습니다. 클로드의 사용자 지정 커넥터는 공개 인터넷에서 닿는 MCP 서버에 OAuth로 로그인해 붙습니다. 서버는 SAP BTP에 올렸고, 여기서 세 번 막혔습니다.

**인증 서버를 찾지 못하는 문제.** MCP 규격에서는 클라이언트(클로드)가 MCP 서버에 처음 붙을 때 정해진 표준 경로의 메타데이터를 읽어 "어느 인증 서버로 로그인해야 하는지"를 알아냅니다. 그런데 제가 쓴 인증 서비스가 클로드가 찾는 경로에 응답하지 않아 연결이 거기서 멈췄습니다. MCP 서버가 인증 서버 정보를 대신 알려 주도록 바꿔 해결했습니다. 인증 서비스를 고르기 전에 **MCP 규격이 요구하는 메타데이터 경로를 그 서비스가 제공하는지**부터 확인하면 시간을 많이 아낄 수 있습니다.

**로그인 경로가 여러 개인 문제.** 로그인 화면에 고를 수 있는 경로가 여러 개 떴는데, **ERP와 신뢰가 맺어진 경로로 로그인해야만** 내 권한으로 조회가 됐습니다. 다른 경로로 로그인하면 로그인은 되는데 조회가 되지 않았습니다. 경로를 하나로 고정하거나, 적어도 어느 쪽을 골라야 하는지 안내해야 합니다.

**한 시간 뒤 갑자기 끊기는 문제.** 로그인 토큰은 한 시간 정도면 만료됩니다. 갱신 토큰을 켜 두지 않으면 대화 도중에 조회가 실패하고, 사용자는 왜 안 되는지 알 수 없습니다. 갱신 토큰 발급과 "다시 로그인하세요"라는 분명한 오류 메시지, 둘 다 챙겨야 합니다.

## 2. 권한 — 여기서 길이 갈렸다

재무 데이터를 AI에 붙이면 반드시 나오는 질문이 "아무나 다 보게 되는 것 아니냐"입니다. 제 답은 한결같았습니다. **볼 수 있는 범위는 AI가 아니라 ERP가 정해야 한다.** 로그인한 사람의 신원이 S/4HANA까지 이어지면, CDS 뷰의 데이터 권한(DCL)이 그 사람이 볼 수 있는 회사의 데이터만 돌려줍니다.

**클로드 쪽**은 사용자가 OAuth로 직접 로그인하니, 그 신원을 ERP까지 잇는 구성이 가능했습니다. 위에서 적은 "신뢰가 맺어진 로그인 경로"가 바로 그 고리입니다. 권한이 다른 두 사용자로 같은 질문을 던져 결과가 다르게 나오는 것을 확인했습니다.

**Joule 쪽**은 제가 처음 붙였을 때 사정이 달랐습니다. Joule이 Destination을 통해 MCP 서버를 부를 때 서비스 신원으로 호출되어, 사용자 신원이 첫 단계에서 이어지지 않았습니다. 그래서 설계를 나눴습니다.

- 민감도가 낮은 마스터·구조 조회는 기술 사용자와 도구 단위 통제로 Joule에 열고,
- 사용자별 데이터 범위가 꼭 필요한 조회는 신원이 이어지는 경로로 분리했습니다.

그 뒤로 이 부분이 바뀌었습니다. Joule 자체가 고객이 BTP에서 구독해 Destination으로 연결하던 방식(customer-managed)에서, SAP가 운영하는 Joule Work(SAP-managed)로 옮겨 가고 있습니다. 여기에 맞춘 **새 Joule Studio**에서는 MCP 서버를 직접 띄우지 않습니다. 에이전트에 필요한 SAP API(OData·REST)를 Joule Studio가 골라 도구 명세로 만들고, SAP의 Agent Gateway가 그 명세대로 API를 대신 부릅니다. 인증은 **사용자 신원 전달(principal propagation)만** 지원하므로, 처음부터 로그인한 사람의 권한으로 호출됩니다. SAP API를 부르는 범위에서는 제가 처음 부딪혔던 문제가 구조 차원에서 풀린 셈입니다.

다만 지금 쓰려면 조건이 있습니다.

- 에이전트와 백엔드 시스템이 formation으로 묶여 있고, 그 formation에 SAP의 신원 전달 기능(SPII)이 켜져 있어야 합니다. 신원 전달을 지원하지 않는 API는 쓸 수 없습니다.
- 대상은 SAP API입니다. 직접 만든 외부 MCP 서버를 붙이는 기능은 이후 릴리스로 예고되어 있고, 고객이 만든 OData 서비스(이 글의 분석용 CDS 뷰 같은)가 후보로 잡히는지는 문서에 나오지 않습니다.
- 기능이 단계적으로 열리고 있어 리전이나 환경에 따라 아직 없을 수 있습니다.

신원을 끝까지 잇는 다른 길도 공개되어 있습니다. 기존(customer-managed) Joule에 연결한 에이전트가 SAP Integration Suite의 **MCP Gateway**를 거쳐 S/4HANA를 부르면서 로그인한 사용자 신원을 유지하는 구성으로, SAP 커뮤니티에 코드와 함께 올라와 있습니다. 다만 예제는 SAP 표준 API를 도구로 바꾼 것이고, 직접 만든 MCP 서버를 게이트웨이 뒤에 두는 방법은 다루지 않습니다. 그 글은 Integration Suite의 Enhanced Edition이 필요하다고 적고 있는데, 에디션 구성은 자료마다 설명이 달라 도입 전에 SAP에 확인하는 편이 좋습니다. 이 구성에서 조심할 함정이 하나 있습니다. Destination에서 사용자 토큰을 검증할 주소(`x_user_token.jwks_uri`)를 빠뜨리면 오류 없이 기술 사용자로 바뀌어 호출되고, 겉으로는 성공한 것처럼 보일 수 있습니다. 권한이 다른 두 사용자로 결과를 비교해 봐야 하는 이유입니다.

그래서 제 서버처럼 분석용 CDS 뷰를 집계해 돌려주는 자체 MCP 서버를 새 Joule에 그대로 붙이는 길은 아직 열려 있지 않고, 위에서 나눈 설계도 당분간 유효합니다. 반대로 표준 SAP API 조회로 충분하다면, 새 Joule Studio에서는 신원 문제가 훨씬 가벼워졌습니다.

이 부분은 SAP가 빠르게 바꾸고 있는 영역입니다. Joule로 가기로 했다면 **도입 시점에 신원 전달 방식부터 다시 확인**하기를 권합니다. 신원을 잇는 방법과 끊기기 쉬운 지점은 [AI가 ERP를 조회할 때, 사용자 권한은 어떻게 지켜질까?](https://blog.aspn.co.kr/ai-agent-erp-user-authorization)에 따로 정리했습니다.

### 놓치기 쉬운 함정 — 로그인은 되는데 조회가 안 될 때

신원을 잇는 구성에는 만들 때 잘 보이지 않는 함정이 하나 있습니다. 클로드 커넥터 로그인은 문제없이 되는데, 조회를 하면 "사용자 신원 전달에 실패했다"는 오류가 돌아오는 경우입니다. 저도 코드와 설정을 그대로 둔 구성에서 이 오류를 만났습니다.

서버 로그를 따라가 보니 클로드 로그인 토큰 검증, BTP 인증 토큰 발급, Destination 조회까지 앞 단계는 모두 정상이었습니다. 마지막 단계에서 S/4HANA가 BTP가 보낸 SAML 신원 증명을 거절하고 있었습니다(`Error in ST program SAML2_ASSERTION`). 원인은 BTP 서브계정의 **Destination Trust 서명 인증서 만료**였습니다. 제 환경에서는 유효 기간이 2년이었고, 예비(Passive) 인증서도 같은 날 함께 만료되는 상태였습니다.

해결은 간단했습니다. BTP에서 인증서를 새로 만들고, 그 인증서를 S/4HANA의 통신 시스템(OAuth 2.0 Identity Provider)에 다시 올리자 바로 정상으로 돌아왔습니다. 앱을 다시 배포할 필요도 없었습니다.

운영에 들어간다면 두 가지를 미리 챙겨 두세요.

- **로그인 성공과 권한 전달은 따로 확인합니다.** 사용자 눈에는 로그인까지 정상이고, 끊긴 곳은 그 뒤 서버와 ERP 사이입니다. 서버가 실패를 분명한 오류로 돌려주게 만들어 두면 원인을 훨씬 빨리 찾습니다.
- **서명 인증서의 만료일을 관리합니다.** BTP Destination으로 사용자 신원을 넘기는 구성이라면 클로드든 다른 클라이언트든 같은 인증서에 기댑니다. 예비 인증서를 미리 갱신해 두고, 만료 전에 바꿔 끼우는 일정을 달력에 올려 두는 것이 가장 싼 예방입니다.

## 3. 정책 — 이번에는 반대로 갈렸다

권한만 보면 클로드 쪽이 앞섭니다. 그런데 SAP API Policy를 놓고 보면 순서가 뒤집힙니다.

[지난 데이터 연계 글](/posts/sap-odp-rfc-block-2026/)에서 적었듯이, SAP API Policy는 AI 에이전트가 SAP API를 이리저리 부르는 구성과 프록시·게이트웨이 같은 우회를 문제 삼을 수 있습니다. SAP가 지금까지 예로 든 승인 경로는 Joule 같은 SAP 에이전트, SAP Integration Suite를 거치는 MCP, BDC 정도입니다.

- **Joule**은 그 승인 경로 안에 있습니다.
- **클로드 커넥터로 직접 붙인 구성**은 SAP 바깥의 AI가 SAP API를 부르는 모양입니다. 분석용 CDS 뷰를 필요한 만큼 조회하는 구성이라도, 운영 환경에 가져가기 전에는 우리 계약과 API Policy에 비춰 **SAP에 서면으로 확인하는 것이 먼저**입니다.

제가 한 것은 테스트 환경에서의 기록입니다. "클로드로도 이렇게 된다"는 것과 "운영에서 이렇게 써도 된다"는 것은 다른 문제입니다.

## 4. 두 길이 만날 수도 있다

변수가 하나 있습니다. SAP는 2026년 5월 Sapphire에서 Anthropic과 손잡고 클로드를 SAP Business AI 플랫폼과 Joule에 넣겠다고 발표했습니다. 클로드가 Joule과 Joule 에이전트 안에서 추론과 에이전트 기능을 맡고, MCP로 S/4HANA 같은 시스템과 연동한다는 내용입니다. 다만 발표는 계획("plan to")으로 소개되었고, 2027년 1월 현재 발표문에는 제공 시기가 적혀 있지 않습니다.

이것이 실제로 제공되면 "Joule이냐 클로드냐"는 질문이 "SAP 안의 클로드냐, SAP 바깥의 클로드냐"로 바뀔 수 있습니다. 그때도 오늘 적은 기준, 즉 **권한이 누구 신원으로 이어지는가**와 **어느 경로가 승인된 경로인가**는 그대로 남을 것입니다.

## 고르는 기준

| 이런 상황이라면 | 먼저 볼 길 |
|---|---|
| 운영 환경, SAP 계약·정책 검토를 통과해야 한다 | Joule (승인 경로) — 단, 신원 전달 방식 확인 |
| 사용자마다 볼 수 있는 범위가 달라야 하는 재무·인사 데이터 | 신원이 ERP까지 이어지는 길 — 도입 시점에 양쪽 다 시험 |
| SAP 데이터와 메일·문서 등 다른 업무 도구를 한 대화에서 엮고 싶다 | 클로드 커넥터 — 단, 정책 확인 후 |
| SAP AI 도입 계획이 아직 없거나, 도입 전에 쓸모부터 가늠하고 싶다 | 범용 AI(클로드 등)로 테스트 환경에서 먼저 — 단, 정책 확인 후 |
| 아직 검증 단계, 테스트 환경에서 가능성을 보고 싶다 | 어느 쪽이든. 서버 설계를 먼저 단단히 |

어느 길이든 공통으로 확인할 것은 세 가지입니다.

- **권한이 다른 두 사용자로** 같은 질문을 던져 결과가 다르게 나오는가, 그리고 **신원 전달에 쓰는 서명 인증서의 만료일**을 알고 있는가
- 운영 전에 **우리 계약과 SAP API Policy**에 비춰 SAP에 확인했는가
- 서버가 **집계하고, 적용 범위를 돌려주고, 호출 기록을 남기는가** — 이건 문이 어디든 서버의 몫입니다

### 지금이라면 어느 쪽부터 시작할까

기술보다 계약에서 출발선이 다릅니다. 2027년 1월에 확인한 SAP 안내를 기준으로 적으면 이렇습니다.

- **Joule 쪽**은 Joule Studio로 직접 만든 에이전트를 운영하려면 BTP 계약이 있어야 합니다. SAP가 제공하는 Joule 에이전트까지 함께 쓰려면 AI Units 구독이 필요한데, 연 100개 묶음으로 팝니다. 얼마나 쓸지 모르는 단계에서는 이 최소 단위부터가 부담일 수 있습니다. 조건이 맞는 신규 고객에게는 무료 체험(AI Units 500개, 12개월)도 있으니, 대상이 되는지 SAP에 먼저 물어보세요.
- **클로드 쪽**은 S/4HANA를 이미 쓰고 있다면 MCP 서버를 올릴 BTP(Cloud Foundry 등) 사용료와 클로드 구독이 추가로 듭니다. 이 구성 자체에는 AI Units가 필요하지 않았습니다. 다만 외부 AI의 조회가 간접 사용(디지털 액세스) 과금에 해당하는지는 계약에 따라 다를 수 있어 SAP에 확인해야 합니다.

제가 두 길을 모두 바로 시험해 볼 수 있었던 것은 회사에 SAP와 AI 환경이 이미 갖춰져 있었기 때문입니다. 처음부터 시작하는 회사라면 이 준비에 드는 비용과 시간을 먼저 셈해야 합니다.

그래서 SAP AI를 계약하기 전에 AI를 어디에 쓸지 고민하는 회사나 SAP AI 도입 계획이 아직 없는 회사라면, **범용 AI로 가능성을 먼저 타진해 보는 것이 상당한 의미가 있다**고 생각합니다. 우리 회사 사람들이 실제로 무엇을 묻는지, 어떤 질문에 답이 맞고 어디서 틀리는지, 권한은 어디까지 이어져야 하는지를 비교적 작은 비용으로 알 수 있습니다. 그렇게 정리한 질문 목록과 집계 기준, 권한 시험 방법은 나중에 Joule로 가더라도 그대로 쓸 수 있습니다.

다만 시험이라고 해서 SAP API Policy가 비켜 가는 것은 아닙니다. 테스트 환경과 민감하지 않은 데이터로 범위를 좁히고, 이 구성으로 시험해도 되는지 SAP에 먼저 확인한 뒤 시작하세요.

다음 글에서는 S/4HANA Public Cloud를 벗어나, 같은 구성을 **On-Premise S/4HANA와 ECC에 붙여 보며 바뀐 것**을 적습니다. Gateway도 HANA도 없는 ECC에서 실제로 간 길까지 다룹니다.

---

**참고**

- SAP News, [SAP and Anthropic to Bring Claude to SAP Business AI Platform](https://news.sap.com/2026/05/sap-anthropic-to-bring-claude-sap-business-ai-platform/) (2026-05-12, 2027-01 확인)
- SAP, [SAP API Policy (latest)](https://help.sap.com/doc/sap-api-policy/latest/en-US/API_Policy_latest.pdf)
- Model Context Protocol, [Specification (2026-07-28) — Authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) (2027-01 확인)
- SAP Learning, [Identifying Key Updates to the AI Commercial Model](https://learning.sap.com/courses/positioning-ai-in-the-autonomous-enterprise-1/identifying-key-updates-to-the-ai-commercial-model_f065a4e7-5012-4a1a-9141-0088705bf8f4) (2027-01 확인)
- SAP, [AI Units](https://www.sap.com/products/artificial-intelligence/ai-units.html) (2027-01 확인)
- SAP, [SAP Business AI — Pricing](https://www.sap.com/products/artificial-intelligence/pricing.html) (2027-01 확인)
- SAP Help, [Joule Studio — MCP Servers](https://help.sap.com/docs/joule-studio/joule-studio/mcp-servers) (2027-01 확인)
- SAP Community, [Joule A2A: MCP Gateway to S/4HANA with Principal Propagation](https://community.sap.com/t5/technology-blog-posts-by-sap/joule-a2a-mcp-gateway-to-s-4hana-with-principal-propagation/ba-p/14508428) (2026-10-21, 2027-01 확인)
- SAP Community, [Joule A2A: From Customer-Managed to SAP-Managed – Options for BTP Code-Based Agents](https://community.sap.com/t5/technology-blog-posts-by-sap/joule-a2a-from-customer-managed-to-sap-managed-options-for-btp-code-based/ba-p/14522137) (2026년 11월 기준, 2027-01 확인)
- Claude Help Center, [Get started with custom connectors using remote MCP](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp) (2027-01 확인)

---

*글쓴이 돌삐 — 데이터와 AI, 현장의 기록. 이 블로그의 글은 개인 의견이며 소속 회사의 공식 입장이 아닙니다.*
