"""Regenerate static pages after editing questions.json or changing the deployment URL."""
from pathlib import Path
import json, argparse, html, urllib.parse
from xml.sax.saxutils import escape as xml_escape
ROOT=Path(__file__).resolve().parent.parent
p=argparse.ArgumentParser(); p.add_argument('--base-url',default='https://harugirok.github.io/quizbite/'); p.add_argument('--mathbite-url',default='https://mathbite.pages.dev/'); args=p.parse_args(); base=args.base_url.rstrip('/')+'/'
u=urllib.parse.urlparse(base)
if u.scheme!='https' or not u.netloc or u.query or u.fragment: p.error('Use the final HTTPS site root, without a query or fragment.')
data=json.loads((ROOT/'tools/questions.json').read_text()); cats=data['categories']; raw=data['raw']; e=lambda s:html.escape(str(s),quote=True)
meta={
'general':('general-knowledge','일반 상식 퀴즈','체스, 주사위, 음악, 달력 등 일상에서 만나는 다양한 상식 문제에 도전해 보세요.'),
'science':('science','과학 상식 퀴즈','우주, 인체, 화학, 빛과 소리의 원리를 알아보는 과학 퀴즈입니다.'),
'history':('history','한국사·세계사 퀴즈','한국사와 세계사의 주요 사건, 인물, 문화유산을 재미있게 복습해 보세요.'),
'geo':('geography','세계 지리 퀴즈','나라별 수도, 대양, 사막과 지형에 관한 세계 지리 상식을 확인해 보세요.'),
'language':('spelling','우리말·맞춤법 퀴즈','일상에서 헷갈리기 쉬운 우리말 표현과 맞춤법을 가볍게 점검해 보세요.'),
'food':('food','음식 상식 퀴즈','식재료와 요리, 음식에 얽힌 흥미로운 지식에 도전해 보세요.'),
'culture':('culture','문화·예술 퀴즈','음악과 미술 등 다양한 문화·예술 분야의 상식을 확인해 보세요.'),
'logic':('mystery','논리·추리 퀴즈','주어진 조건을 차근차근 분석하고 논리적인 결론을 찾는 두뇌 문제입니다.'),
'math':('brain-math','두뇌 수학 퀴즈','수와 계산, 규칙을 이용해 가볍게 머리를 쓰는 수학 퀴즈입니다.'),
 'tech':('technology','디지털 상식 퀴즈','컴퓨터와 인터넷 등 디지털 생활에 필요한 기초 지식을 확인해 보세요.')}
meta.update({'nonsense':('nonsense','넌센스 퀴즈','재미있는 말장난과 엉뚱한 답에 도전해 보세요.'),'initials':('initials','초성 퀴즈','음식, 동물, 물건의 초성과 힌트로 단어를 맞혀 보세요.'),'cases':('detective','사건 추리 퀴즈','짧은 사건의 증거와 알리바이를 살펴보고 범인을 찾아보세요.'),'flags':('flags','세계 국기 맞히기 퀴즈','국기의 색과 모양을 보고 어느 나라인지 맞혀 보세요.')})
meta.update({'surprise':('surprising-facts','반전 상식 퀴즈','평범한 물건과 음식, 자연 속에 숨은 의외의 과학적 사실에 도전하세요.'),'animals':('animals','동물 상식 퀴즈','동물의 생태와 몸의 구조, 생활 방식에 관한 재미있는 문제입니다.'),'space':('space','우주 상식 퀴즈','행성, 달, 별, 은하와 우주 탐사에 관한 상식을 확인해 보세요.'),'body':('human-body','인체 상식 퀴즈','우리 몸의 뼈, 감각기관, 소화와 순환에 관한 기초 상식을 즐겨보세요.'),'capitals':('capitals','세계 수도 맞히기 퀴즈','유럽, 아시아, 아메리카의 나라별 수도를 맞혀 보세요.'),'life':('daily-life','생활 상식 퀴즈','가전제품, 생활 속 과학, 소비와 디지털 생활에 관한 문제를 풀어보세요.')})
meta.update({'idioms':('idioms','사자성어 퀴즈','일상과 대화에서 쓰이는 사자성어의 뜻을 맞혀 보세요.'),'proverbs':('proverbs','속담 퀴즈','친숙한 우리말 속담에 담긴 의미를 알아보는 퀴즈입니다.'),'foodinitials':('food-initials','음식 초성 퀴즈','음식 이름의 초성과 설명을 보고 메뉴를 맞혀 보세요.'),'hard':('hard-trivia','고난도 상식 퀴즈','과학, 역사, 문화, 경제 등 한 단계 더 어려운 상식에 도전하세요.'),'culprit':('culprit','범인 찾기 퀴즈','가상의 사건 기록과 용의자 진술을 분석하고 가능한 결론을 찾아보세요.'),'patterns':('patterns','규칙 찾기 퀴즈','숫자 배열의 규칙을 찾아 다음 수를 맞혀 보세요.')})
meta.update({'oddletter':('odd-letter','다른 글자 찾기 퀴즈','네 구역의 글자 배열에서 하나만 다른 글자나 숫자를 찾아보세요.'),'oddcolor':('odd-color','다른 색상 찾기 퀴즈','네 색상 칸 중 다른 한 칸을 찾아보세요. 화면 설정에 따라 차이가 달라 보일 수 있으며 의학적 색각 검사가 아닙니다.'),'shape':('shape-patterns','도형 패턴 맞히기 퀴즈','반복되는 도형 배열을 보고 빈칸에 들어갈 모양을 맞혀 보세요.'),'silhouette':('silhouettes','물건 실루엣 맞히기 퀴즈','직접 제작한 물건의 윤곽 그림을 보고 이름을 맞혀 보세요.')})
mathurl=urllib.parse.urlparse(args.mathbite_url)
if args.mathbite_url and (mathurl.scheme!='https' or not mathurl.netloc): p.error('Use a valid HTTPS Math Bite URL.')
math_footer=f'<a href="{html.escape(args.mathbite_url,quote=True)}">수학한입 (별도 사이트)</a>' if args.mathbite_url else '<span>수학한입 · 연결 준비 중</span>'
math_card_tag='a' if args.mathbite_url else 'div'
math_card_attr=f' href="{html.escape(args.mathbite_url,quote=True)}"' if args.mathbite_url else ''
math_card_status='별도 사이트' if args.mathbite_url else '연결 준비 중'
flag_alt=data.get('flag_alt',{})
visuals=json.loads((ROOT/'tools/visuals.json').read_text())
assert set(visuals)=={f'{k}-{i}' for k in ('oddletter','oddcolor','shape','silhouette') for i in range(1,len(raw[k])+1)}
(ROOT/'assets/visuals.js').write_text('const visuals='+json.dumps(visuals,ensure_ascii=False,separators=(',',':'))+';\n')
assert set(meta)==set(raw)=={c[0] for c in cats}
assert all(len(q)==6 and len(set(q[1:5]))==4 for rows in raw.values() for q in rows)
total=sum(map(len,raw.values()))
(ROOT/'assets/data.js').write_text('const categories='+json.dumps(cats,ensure_ascii=False,separators=(',',':'))+';\nconst raw='+json.dumps(raw,ensure_ascii=False,separators=(',',':'))+';\nconst flagAlt='+json.dumps(flag_alt,ensure_ascii=False,separators=(',',':'))+';\n')
def links(prefix,exclude=''):
 return ''.join(f'<a href="{prefix}{meta[k][0]}/">{e(meta[k][1])}</a>' for k,*_ in cats if k!=exclude)
cf_snippet="<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{\"token\": \"9ae664900ba949f7a9d7c534afe550fa\"}'></script><!-- End Cloudflare Web Analytics -->"
cf_notice="<details class=\"metrics-settings\"><summary>기본 방문 통계 안내 (Cloudflare)</summary><p>서비스 개선을 위해 Cloudflare Web Analytics로 페이지 조회, 방문 횟수, 유입 경로 및 접속 환경·성능 통계를 측정합니다. 이 기능은 방문자 식별용 쿠키를 사용하지 않으며 Google Analytics 동의 설정과 별도로 작동합니다. Cloudflare가 접속 정보를 국외에서 처리할 수 있습니다. 브라우저의 추적 차단 기능으로 수집을 제한할 수 있습니다.</p><p><a href=\"https://www.cloudflare.com/privacypolicy/\" rel=\"noopener noreferrer\" target=\"_blank\">Cloudflare 개인정보처리방침</a> · <a href=\"mailto:harugirok.review@gmail.com\">문의</a></p></details>"
def page(k,content):
 prefix='../' if k else './'; path=meta[k][0]+'/' if k else ''; url=base+path
 service_nav="<nav class=\"related\" aria-label=\"서비스 안내\"><a href=\"./about/\">서비스 소개</a><a href=\"./privacy/\">개인정보처리방침</a><a href=\"./contact/\">문의 및 오류 제보</a></nav>" if not k else ''
 heading=meta[k][1] if k else '무료 퀴즈 모음'; title=f'{heading} | 퀴즈한입' if k else f'무료 상식 퀴즈·넌센스·관찰력 테스트 {total:,}문제 | 퀴즈한입'
 desc=(meta[k][2]+f' 무료 {len(raw[k])}문제와 정답 해설을 제공합니다.' if k else f'회원가입 없이 무료로 즐기는 상식 퀴즈, 넌센스, 초성, 수도 맞히기, 관찰력 테스트 등 {len(cats)}개 분야 {total:,}문제. 매일 10문제와 정답 해설, 친구 도전 공유를 즐겨보세요.')
 doc=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{e(desc)}"><meta name="theme-color" content="#f8f7f3"><title>{e(title)}</title><link rel="canonical" href="{e(url)}"><meta property="og:type" content="website"><meta property="og:site_name" content="퀴즈한입"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(url)}"><meta property="og:locale" content="ko_KR"><meta name="twitter:card" content="summary"><link rel="stylesheet" href="{prefix}assets/style.css"><link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml"><script defer src="{prefix}assets/data.js"></script><script defer src="{prefix}assets/visuals.js"></script><script defer src="{prefix}assets/app.js"></script></head><body data-cat="{k}" data-home="{prefix}"><header><div class="bar"><a class="brand" id="homeBtn" href="{prefix}"><span class="logo">Q.</span>퀴즈한입</a><nav class="nav" aria-label="메뉴"><a id="allBtn" href="{prefix}#categories">전체 퀴즈</a><button id="historyBtn">나의 기록</button></nav></div></header><main id="app" tabindex="-1">{content}</main><footer>QUIZ BITE · 하루 한입, 지적 즐거움<br>가입 없이 무료로 · 기록은 이 브라우저에만 저장됩니다.<br>{math_footer}{cf_notice}{service_nav}</footer>{cf_snippet}</body></html>'''
 target=ROOT/path/'index.html'; target.parent.mkdir(exist_ok=True); target.write_text(doc+'\n')
tiles=''.join(f'<a class="tile" href="./{meta[k][0]}/"><span class="symbol" style="color:{c}">{e(s)}</span><strong>{e(n)} 퀴즈</strong><small>{len(raw[k])}문제</small></a>' for k,s,n,c in cats)
modes=''.join(f'<button class="mode" data-mode="{m}"><span class="symbol">{s}</span><strong>{n}</strong><span class="muted">{d}</span></button>' for m,s,n,d in [('random','⤨','랜덤 퀴즈','다양한 분야 10문제'),('endless','∞','무한 도전',f'틀릴 때까지, 최대 {total:,}문제'),('time','◷','타임어택','60초 동안 최대한 많이')])
page('',f'''<section class="hero"><div><div class="eyebrow">DAILY QUIZ · <span id="dailyDate"></span></div><h1>무료 퀴즈 {total:,}문제,<br>재미있는 한입.</h1><p>매일 새로운 조합의 퀴즈 10문제. 오늘의 점수는?</p><button class="primary" data-mode="daily">오늘의 퀴즈 시작 →</button></div><div class="hero-art" aria-hidden="true">Q.</div></section><section aria-label="추천 퀴즈"><div class="section-head"><h2>처음이라면 추천하는 퀴즈</h2></div><div class="featured-quizzes"><a href="./surprising-facts/">반전 상식</a><a href="./odd-letter/">다른 글자 찾기</a><a href="./culprit/">범인 찾기</a><a href="./capitals/">세계 수도 맞히기</a><a href="./nonsense/">넌센스 퀴즈</a></div></section><div class="section-head"><h2>무료 퀴즈 모음</h2><span class="muted">{total:,}문제</span></div><section class="grid" id="categories" aria-label="퀴즈 카테고리">{tiles}</section><div class="section-head"><h2>한입 시리즈</h2></div><{math_card_tag} class="mathbite-card"{math_card_attr}><span class="mathbite-symbol" aria-hidden="true">π</span><span><strong>수학한입</strong><small>기초부터 고난도 수학 · 전용 풀이 공간 · {math_card_status}</small></span><span aria-hidden="true">{'↗' if args.mathbite_url else '·'}</span></{math_card_tag}><div class="section-head"><h2>다른 방식으로 도전</h2></div><section class="modes">{modes}</section><noscript><p class="notice">게임을 하려면 JavaScript를 켜 주세요. 카테고리의 문제와 해설은 끄더라도 볼 수 있습니다.</p></noscript>''')
def flag_image(k,i):
 if f'{k}-{i}' in visuals:return visuals[f'{k}-{i}']['svg']
 if k!='flags':return ''
 return f'<img class="flag-image" src="../assets/flags/{i}.svg" alt="{e(flag_alt[f"flags-{i}"])}" width="240" loading="lazy">'
for k,s,n,c in cats:
 slug,heading,desc=meta[k]; examples=''.join(f'<details><summary>{i}. {e(q[0])}</summary>{flag_image(k,i)}<p>정답: <strong>{e(q[1])}</strong></p><p>{e(q[5])}</p></details>' for i,q in enumerate(raw[k],1))
 page(k,f'''<nav class="crumb" aria-label="현재 위치"><a href="../">퀴즈한입</a> / {e(heading)}</nav><section class="landing"><div class="eyebrow" style="color:{c}">{e(s)} · CATEGORY QUIZ</div><h1>{e(heading)}</h1><p>{e(desc)}</p><p class="muted">{len(raw[k])}문제 · 무료 · 정답과 해설 제공</p><div class="actions"><button class="primary" data-mode="category10" data-cat="{k}">10문제 가볍게 도전 →</button><button class="ghost" data-mode="category" data-cat="{k}">전체 {len(raw[k])}문제 도전</button></div><noscript><p class="notice">게임을 하려면 JavaScript를 켜 주세요. 아래에서 문제와 해설을 확인할 수 있습니다.</p></noscript></section><section class="examples"><h2>{e(heading)} 문제 모음</h2><p class="muted">문제를 눌러 정답과 해설을 확인하세요. 점수에 도전하려면 위의 퀴즈 시작 버튼을 선택하세요.</p>{examples}</section><section><h2>다른 퀴즈도 즐겨보세요</h2><nav class="related" aria-label="다른 퀴즈">{links('../',k)}</nav></section>''')
urls=[base]+[base+meta[k][0]+'/' for k,*_ in cats]
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{xml_escape(url)}</loc></url>\n' for url in urls)+'</urlset>\n')
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+base+'sitemap.xml\n')
(ROOT/'.nojekyll').touch()
(ROOT/'assets/favicon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="#5145cd"/><text x="32" y="44" text-anchor="middle" font-family="Arial,sans-serif" font-size="38" font-weight="bold" fill="white">Q.</text></svg>')
print(f'Generated {len(urls)} pages, {total} questions. Base: {base}')
