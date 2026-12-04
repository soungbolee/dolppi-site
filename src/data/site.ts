// 사이트 전체 설정 — 문구·연락처는 여기 한 곳에서 고칩니다.
export const SITE = {
  name: '돌삐',
  tagline: '데이터와 AI, 현장의 기록',
  url: 'https://dolppi.com',
  description:
    'SAP와 Snowflake로 데이터를 연결하고, 지식그래프로 관계를 잇고, 클로드·Joule 같은 AI 에이전트를 붙여 보며 직접 겪고 확인한 것을 기록합니다.',
  author: '돌삐',
  linkedin: '', // 예: https://www.linkedin.com/in/...
  email: '', // 개인 이메일
  // 네이버 서치어드바이저·구글 서치콘솔 소유 확인 코드 (발급받으면 입력)
  naverVerification: 'c62751a143991bfacf1a8c957f60f1bf00c4c9c2',
  googleVerification: '7qgKJ-Ai8MGRFG7ScekCCDrAFPHzZ_BU28h3LqpL_u4',
  // Google Analytics 4 측정 ID (비우면 GA 코드를 넣지 않음)
  gaMeasurementId: 'G-9LGJNTS34H',
  // GA4 속성 ID(숫자, 관리 > 속성 설정). 넣으면 방문 통계 바로가기가 이 속성 화면으로 바로 열림
  gaPropertyId: '567472150',
  // Looker Studio 보고서 퍼가기 URL(공유를 '제한됨'으로 두면 내 구글 계정으로 로그인했을 때만 보임)
  lookerEmbedUrl: 'https://datastudio.google.com/embed/reporting/eab33832-a16a-4af7-8338-ed6c4a743aa6/page/gc0EG',
  // 댓글(giscus). 저장소 Discussions 켜기 + giscus 앱 설치 뒤 categoryId 를 채우면 글 아래에 댓글이 켜짐
  giscus: {
    repo: 'soungbolee/dolppi-site',
    repoId: 'R_kgDOVz4BGA',
    category: 'Announcements',
    categoryId: 'DIC_kwDOVz4BGM4DMsbm',
  },
};

export const CATEGORIES = [
  { slug: 'snowflake', name: 'Snowflake 실전', desc: 'Cortex AI, 비용 관리, 직접 써 본 기능들' },
  { slug: 'data-integration', name: '데이터 연결·통합', badge: '이슈 해결기', desc: 'SAP–Snowflake 연동, BDC·Datasphere, 연결에서 막힌 지점과 해결' },
  { slug: 'ai-agent', name: 'AI 에이전트·LLM 활용', desc: '클로드·제미나이·Joule, MCP로 업무 데이터에 AI 붙이기' },
  { slug: 'knowledge-graph', name: '지식그래프·온톨로지', desc: '관계로 묻고 답하기, 시맨틱 레이어 설계' },
  { slug: 'platform-bi', name: '데이터 플랫폼 · 분석·BI', desc: 'BDC·Databricks·Fabric 비교, SAC·Power BI·경영계획' },
  { slug: 'governance', name: '품질·보안·거버넌스', desc: '정합성 진단, 권한, 마스킹, 감사' },
  { slug: 'work-trends', name: 'AI로 일하는 법 · 트렌드', desc: '업무 자동화, 발표 해설, 회고' },
] as const;

export type CategorySlug = (typeof CATEGORIES)[number]['slug'];
export const categoryName = (slug: string) => CATEGORIES.find((c) => c.slug === slug)?.name ?? slug;
