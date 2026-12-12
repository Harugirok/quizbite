# 초기 방문자 확보 실험 (V0.7A)

목표: 검색 노출과 자발적 공유로 실제 이용자를 확보하고 유입·퀴즈 완료·재방문을 측정한다. 현재 측정값은 미확인. 유료 광고, 자동 도배, 인위적 백링크는 사용하지 않는다.

## 홍보 소재 (운영자 게시용)
- 블로그: 직접 만든 무료 퀴즈 사이트 — 상식부터 관찰력까지 1,000문제, 30개 분야, 가입 없이 하루 10문제. 개발자임을 밝히고 사용 후기와 실제 화면을 함께 올린다.
- 짧은 SNS: 기린의 목뼈는 몇 개일까요? 7 / 12 / 18 / 24. 정답 7개. 더 풀기: 동물 퀴즈. 게시판 규칙과 홍보 허용 여부 확인.
- 친구 공유: 심심할 때 딱 10문제! 같이 점수 내기. 사이트에서 도전 결과 링크를 복사해 친구에게 전달.

## 유입 구분 URL
- Naver 블로그: https://harugirok.github.io/quizbite/?utm_source=naver_blog&utm_medium=organic_social&utm_campaign=launch
- Threads: https://harugirok.github.io/quizbite/odd-letter/?utm_source=threads&utm_medium=organic_social&utm_campaign=launch
- 동물 퀴즈: https://harugirok.github.io/quizbite/animals/?utm_source=instagram&utm_medium=organic_social&utm_campaign=launch
- 수학한입: https://mathbite.pages.dev/?utm_source=quizbite&utm_medium=referral&utm_campaign=hanip_series (수학한입 설정에서 UTM 수집 지원 여부 별도 확인)

## 7일 실행
1. 검색 콘솔 색인·사이트맵 확인, GA4 스트림 준비(동의 기반 계측 전 실제 집계 불가).
2. 네이버 블로그 첫 소개글 1개 게시.
3. 관찰력 퀴즈 짧은 게시물 1개 게시.
4. 주변 5~10명에게 테스트 요청, 불편한 점과 재미있는 분야 기록(허위 후기 금지).
5. 반전·동물 퀴즈 콘텐츠 1개 게시.
6. 실제 유입·완료율 확인, 문제 오류 수정.
7. 검색 노출/클릭·채널별 방문·도전 시작/완료·재방문 검토. 데이터 부족 시 결론 보류.

## 초기 계측 계획 (V0.7A 당시, 이후 설치됨)
GA4 측정 ID 제공 및 개인정보 안내/동의 검토 후 page_view, quiz_start, quiz_complete, share_click, category 선택. 답안·필기·개인식별 정보 전송 금지. Search Console 검색 노출과 클릭은 별도 지표. 첫 7일 100명은 실험 목표이지 예상이나 보장이 아님.

## V0.7D 운영용 첫 홍보 소재 (2026-12-12)
현재 공개 URL 기준, 실제 게시 전 링크·모바일 화면·답안 검증. 운영자임을 밝히고 게시판 규칙 준수. 게시하지 않았음.

- 네이버 블로그 제목: 직접 만든 무료 퀴즈 사이트, 퀴즈한입 1,000문제. 본문: 제가 만든 퀴즈한입은 가입 없이 상식, 초성, 관찰력 등 30개 분야를 즐길 수 있는 무료 사이트입니다. 오늘의 퀴즈 10문제로 가볍게 도전하고 정답 해설도 확인해 보세요. https://harugirok.github.io/quizbite/?utm_source=naver_blog&utm_medium=organic_social&utm_campaign=launch
- Threads: 8+2×5의 답은? ① 18 ② 50. 정답 18, 곱셈을 먼저 계산합니다. 더 풀어보기: https://harugirok.github.io/quizbite/brain-math/?utm_source=threads&utm_medium=organic_social&utm_campaign=launch
- 릴스 대본: 0~3초 '5초 안에 다른 글자 찾기!' / 3~8초 퀴즈한입 실제 화면으로 도전 / 8~11초 실제 정답 공개 / 11~15초 '40개 관찰력 문제, 무료로 도전'. 링크: https://harugirok.github.io/quizbite/odd-letter/?utm_source=instagram&utm_medium=organic_social&utm_campaign=launch (실제 화면 녹화 및 답 검증 후 게시).

GA4 설치 및 동의 기반 측정, Cloudflare 기본 통계 적용은 V0.7B/C에서 구현됨. 실제 데이터 수신은 미확인. 호스팅 이전 시 홍보 URL도 변경. 광고 클릭 유도 금지.
