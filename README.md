# 퀴즈한입 V0.6D — 1,000문항

회원가입 없는 성인 취미용 무료 퀴즈. 30개 분야 총 1,000문항(기존 850문항과 신규 시각 퀴즈 150문항)을 제공하고 기존 게임 모드를 유지하며 각 분야를 별도의 HTML 페이지로 제공합니다.

## 로컬 실행
압축을 풀고 폴더에서 `python -m http.server 8000` 실행 후 `http://localhost:8000/` 접속. Python은 로컬 확인과 페이지 재생성에만 필요하며 공개 사이트에는 서버 코드나 외부 라이브러리가 필요 없습니다.

## 배포
1. 기존 mathbite와 분리된 공개 저장소 `quizbite`를 GitHub에 생성합니다.
2. 압축 안의 파일과 폴더를 저장소 루트에 복사합니다. `.nojekyll`도 포함합니다.
3. 현재 canonical, OG URL 및 sitemap은 **미확정 예상 주소** `https://harugirok.github.io/quizbite/` 기준입니다. 실제 배포 주소가 다르면 `python tools/build.py --base-url https://실제주소/` 실행 후 재생성한 HTML, sitemap.xml, robots.txt, assets/data.js를 함께 커밋합니다. 수학한입 주소가 확인되면 `--mathbite-url https://수학한입실제주소/`도 함께 지정합니다.
4. Settings → Pages → Deploy from a branch → main / (root) → Save. 공개 주소를 확인합니다.
5. Google Search Console에 실제 사이트 URL 접두어 속성을 추가하고 소유권 확인 후 `sitemap.xml`을 제출합니다. 검색 등록/상위 노출은 보장되지 않습니다.
6. GitHub 프로젝트 페이지의 `/quizbite/robots.txt`는 호스트 루트 `/robots.txt`가 아니므로 검색 로봇 규칙으로는 효력이 없습니다. 해당 환경에서는 Search Console에 sitemap을 직접 제출하고 호스트 루트 정책을 확인하세요. 독립 도메인 루트 배포 시 동봉된 robots.txt를 사용할 수 있습니다.
7. 공개 주소에서 직접 링크 이동, 모바일 실기기, 공유 링크, 기록 저장 및 새로고침 후 복원을 확인하세요.

## 수학한입 연결
메인 화면과 각 페이지 푸터에 수학한입 안내를 유지합니다. 수학한입 release-config.json의 운영 URL `https://mathbite.pages.dev/`를 기본 연결 주소로 설정했습니다. 다른 주소로 변경할 때 `--mathbite-url`을 지정하세요. 공개 사이트 접속은 별도 확인이 필요합니다. 기존 수학한입 소스·저장소는 수정하지 않습니다. 수학한입 문제는 퀴즈한입의 1,000문항 집계에 포함되지 않으며 풀이 기록도 공유하지 않습니다.

## 문항 확장
`tools/questions.json`의 `raw`에서 각 분야 배열에 `[문제, 정답, 오답1, 오답2, 오답3, 해설]`을 추가합니다. `python tools/build.py --base-url 실제주소 --mathbite-url 확인된수학한입주소` (수학한입 주소 미확인 시 해당 옵션 생략)를 실행하면 HTML 문제 모음, 데이터 JS, 메타 정보, 사이트맵이 함께 갱신됩니다. 기존 공유 링크(v 미지정 또는 v=1)는 원래 10개 분야의 각 6문항을 사용합니다. v=2는 원래 10개 분야 각 30문항을 사용합니다. v=3은 기존 10개 분야 각 30문항과 신규 4개 분야 각 12문항을 사용합니다. v=4는 V0.6A의 500문항 범위를 고정합니다. v=5는 V0.6B의 700문항 범위를 고정합니다. v=6은 V0.6C의 850문항 범위를 고정합니다. v=7은 V0.6D의 1,000문항 범위를 고정합니다. 이후 확장 시 기존 데이터의 순서와 ID, 버전별 범위를 유지하고 새 버전을 추가하세요. 신규 카테고리는 별도의 데이터 버전과 SEO 메타를 추가해야 합니다.

## 테스트
`python tools/test.py --static-only`로 문항 구조, 수학 정답, HTML/사이트맵/링크, 로컬 HTTP, JS 문법을 검사합니다(Node.js 필요). `python tools/test.py`는 추가로 Playwright와 `/usr/bin/chromium`을 사용해 브라우저 주입 테스트를 수행합니다. `python tools/test_deploy.py`는 프로젝트 하위 경로의 실제 HTTP 브라우저 이동·국기 이미지·기록 저장·공유 재접속 검증용입니다. Playwright와 Chromium이 필요합니다(`pip install playwright`, `python -m playwright install chromium`). 이번 환경에서는 브라우저의 로컬 URL 접속이 ERR_BLOCKED_BY_ADMINISTRATOR로 차단되어 이 테스트를 완료하지 못했습니다. 실제 공개 URL과 실기기 테스트는 배포 후 진행하세요.

## 파일 구조
- `index.html`, 카테고리별 `index.html`: 정적 페이지 (JS 없이도 문제/해설 및 링크 확인 가능)
- `assets/app.js`, `assets/style.css`, `assets/data.js`: 공통 기능, 스타일, 문항 데이터
- `tools/build.py`, `tools/questions.json`: 재생성 도구 및 문항 원본
- `tools/visuals.json`, `assets/visuals.js`: 150개 직접 작성 SVG 원본 및 런타임 데이터. 생성기는 시각 문항 HTML에도 같은 도안을 삽입합니다. 색상·관찰 문제는 오락용이며 의학적 검사가 아닙니다.
- `assets/flags/`: 국기 퀴즈용 직접 작성 SVG 12개
- `sitemap.xml`, `robots.txt`: 검색엔진 관련 설정
- `DEV_STATUS.md`: 개발 현황과 검증 한계

## 최초 공개 작업 체크리스트
- [x] `Harugirok/quizbite` 공개 저장소 생성 (기존 mathbite 변경 없음).
- [ ] 이 ZIP의 압축을 풀고 내부 파일·폴더를 main 루트에 업로드. `.nojekyll` 포함.
- [ ] Settings → Pages → Deploy from a branch → main → /(root) → Save.
- [ ] Pages가 표시한 실제 HTTPS 주소와 canonical 31개 및 sitemap 주소 일치 확인.
- [ ] Google Search Console (https://search.google.com/search-console/) URL 접두어 속성 등록, 소유권 확인 HTML 파일을 사이트 루트에 업로드, sitemap.xml 제출.
- [ ] 네이버 서치어드바이저 (https://searchadvisor.naver.com/) 사이트 등록 및 소유 확인, 사이트맵 제출.
- [x] 수학한입 배포 설정 주소 확인 및 링크 활성화 (실제 접속 검증 별도).
- [ ] 공개 페이지 이동, 공유, 기록 저장 확인.

GitHub Pages는 무료 프로젝트 공개용으로 검토합니다. 상업적 서비스 운영 제한이 있으므로 광고 수익화 단계에서 호스팅 약관을 다시 검토하고 필요한 경우 다른 호스팅으로 이전합니다.
