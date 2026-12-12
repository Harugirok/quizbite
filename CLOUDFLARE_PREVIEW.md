# V0.7E — Cloudflare 이전 준비 (미리보기 전용)
 
현재 GitHub Pages 운영 URL 및 main 유지. Cloudflare 프로젝트 또는 도메인을 만들거나 연결하지 않았다. 신규 사이트에는 Cloudflare Workers도 권장되고 있으나 기존 수학한입 운영 방식과 일관성을 위해 Pages 검토를 우선한다.

## 검증
- Python 3 및 Node.js 설치 후 저장소 개발 브랜치에서 `python tools/test.py --static-only` 실행.
- Playwright 및 Chromium 설치 후 `python tools/test.py` 실행.
- 미리보기 패키지 생성: `python tools/build_preview.py --site-url https://quizbite.example.invalid/` (예시 호스트, 실제 미리보기에는 운영자가 확인한 HTTPS 호스트를 사용).
- dist는 새 폴더여야 한다. 패키지는 임시 폴더에서 원본 생성기를 실행하고 정적 검증을 거친 뒤 허용된 공개 자산과 34개 페이지를 복사한다. 운영 저장소의 파일은 수정하지 않는다.
- 미리보기는 GA 로딩을 끄고 Cloudflare beacon을 제거하며 HTML robots 및 _headers로 색인을 제한한다. robots.txt가 크롤링 자체를 차단하지 않아 noindex를 읽을 수 있다. 검색 인증 파일, 운영 sitemap, ads.txt, 작업 문서, tools는 포함하지 않는다. 실제 호스트 응답 헤더와 네트워크를 추가 확인해야 한다.
- 이 패키지를 운영에 사용하지 않는다. 미리보기 공유 전 개인정보 공개 범위 및 접근 제한을 확인한다.

## 운영 이전 게이트 (미완료)
1. Cloudflare Pages 프로젝트의 실제 주소를 확정하고 GitHub 연결, 운영 브랜치 및 미리보기 브랜치 설정을 확인한다. 기존 서비스와 동일한 주소를 추정하지 않는다.
2. 개인정보 고지 확정(호스팅, 통계, 국외 이전, 보유 기간, 어린이, 문의), 소유권 및 광고 정책 검토. 광고 승인 전 코드/ads.txt 사용 금지.
3. 별도 운영 패키지 생성기를 추가하고 새 주소로 canonical, OG, sitemap, robots, 검색 소유권 확인 파일 및 상호 사이트 링크를 동기화. 기존 GitHub Pages는 유지하고 이전/리디렉션 방법과 기록·공유 링크 호환을 검토.
4. 새 호스트의 정적·브라우저·모바일, 공유, 검색 및 GA/Cloudflare 통계 수신 검증; Cloudflare 자동 삽입과 기존 beacon 중복 금지.
5. 운영자 승인 후에만 운영 배포. 승인 후에도 광고는 별도 게이트.

공식 참고: https://developers.cloudflare.com/pages/framework-guides/deploy-anything/ 및 https://developers.cloudflare.com/pages/configuration/preview-deployments/
