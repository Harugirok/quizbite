# V0.7H 검색 공개 준비 — 운영자 검토용

새 브랜치 release/v0.7h-search-readiness. 현재 실제 Workers가 연결된 develop/v0.7d-ads-readiness 및 GitHub Pages main은 변경하지 않음. 자동 배포 설정은 그대로 유지. 실제 배포 전 별도 승인.

- workers/privacy.html: Workers 전용 개인정보 안내 초안. 기존 GitHub Pages privacy/index.html은 그대로.
- workers/release-review.json: 운영자 확인값은 모두 false, 새 Google/Naver 인증 코드 빈 문자열. 계정 확인 전 임의 확정 금지.
- wrangler.jsonc: observability.enabled=false 설정. Cloudflare 자체 보안·접속 처리 및 Web Analytics 자동 삽입과 별개. 실제 대시보드 및 응답 확인 필요.
- 기본 build는 계속 noindex, sitemap 미공개, 분석·광고 비활성화. --public --policy-reviewed는 확정 정책 및 5개 검토 플래그가 충족돼야 동작. CI는 임시 저장소 안에 가짜 검토값과 인증 코드만 넣어 공개 빌드 검증하고 제거. 가짜 값은 실제 배포 불가.
- 소유확인용 HTML 태그는 실제 값이 설정됐을 때만 신규 홈페이지 head에 삽입. 소유확인 자체는 색인 요청과 별개. 구글은 URL-prefix로 https://quizbite.harugirok-lab.workers.dev/ 추가 후 HTML 태그 선택. 네이버도 해당 호스트 등록 후 HTML 태그 선택. 발급받은 태그를 운영자에게 받아 반영. 기존 호스트 토큰 재사용 금지.
- 공개 준비 후 https://quizbite.harugirok-lab.workers.dev/sitemap.xml (31개) 제출. 운영 URL 테스트 및 noindex HTTP/HTML 제거 여부 검증 후 색인 요청. 구 주소의 canonical 전환은 신 사이트 실제 공개 확인 뒤 별도 결정.

## 운영자 확인 (미완료)
1. 문의 주소 harugirok.review@gmail.com 및 운영자 이름 한입 사용 여부, 이메일 처리/보유 및 삭제 기준(예: 문의 종결 후 30일, 법정 보관 의무 예외 — 제안, 미확정), 담당자 및 권리 처리 절차.
2. Cloudflare 계정의 quizbite Web Analytics 자동 삽입, Observability/Logs, 기타 로그 저장·전송 설정. 수탁자/처리 국가/기간·방법/국외 이전 근거 및 보호 조치 검토. 이메일 서비스 제공자 조건도 해당 시 검토.
3. 만 14세 미만 아동 관련 처리 및 권리 보장, 시행일 확정. 실제 운영자 승인 후 초안 문구와 검토 플래그를 확정. 법적 준수 보장 아님.
4. 실제 라이브 배포와 운영 반영은 별도 승인. 광고는 여전히 OFF.

참고: https://developers.cloudflare.com/workers/observability/logs/workers-logs/ ; https://developers.cloudflare.com/web-analytics/get-started/ ; https://support.google.com/webmasters/answer/9008080 ; https://www.law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1033215841
