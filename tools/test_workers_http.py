"""Smoke-test actual Wrangler-served candidate, with no external network in browser."""
import argparse, json, time, urllib.request, urllib.error
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, parse_qs
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent.parent
SITE='https://quizbite.harugirok-lab.workers.dev/'
p=argparse.ArgumentParser();p.add_argument('--url',default='http://127.0.0.1:8787/');args=p.parse_args()
base=args.url.rstrip('/')+'/'
assert urlsplit(base).hostname in ('127.0.0.1','localhost'), 'Local Wrangler only; never run mutation tests against live site'
def request(path):
    try:
        with urllib.request.urlopen(base+path,timeout=5) as r:return r.status,r.headers,r.read()
    except urllib.error.HTTPError as e:return e.code,e.headers,e.read()
for i in range(60):
    try:
        assert request('')[0]==200
        break
    except (OSError, AssertionError):time.sleep(1)
else:raise RuntimeError('Local Wrangler unavailable')
class Meta(HTMLParser):
    def __init__(self,s):super().__init__();self.canonical=[];self.og=[];self.robots=[];self.feed(s)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('rel')=='canonical':self.canonical.append(a['href'])
        if a.get('property')=='og:url':self.og.append(a['content'])
        if a.get('name')=='robots':self.robots.append(a['content'])
slugs=sorted(str(x.parent.relative_to(ROOT/'dist')).replace('\\','/') for x in (ROOT/'dist').rglob('index.html'))
assert len(slugs)==34
for slug in slugs:
    path='' if slug=='.' else slug+'/'
    code,h,b=request(path)
    assert code==200,(path,code)
    assert 'noindex' in h.get('X-Robots-Tag','').lower(),path
    assert 'text/html' in h.get('Content-Type',''),path
    m=Meta(b.decode('utf-8'))
    assert any('noindex' in x for x in m.robots),path
    if slug not in ('about','privacy','contact'):
        assert m.canonical==m.og==[SITE+path],path
    assert b'beacon.min.js' not in b
code,h,body=request('google3825b8491fd9dce4.html')
assert code==200 and body.decode('utf-8').strip()=='google-site-verification: google3825b8491fd9dce4.html'
assert b'<meta name="naver-site-verification" content="2985dd429b5feb231497ced4e55ab0e7adc45136">' in request('')[2]
for path in ('tools/questions.json','DEV_STATUS.md','GROWTH_PLAN.md','wrangler.jsonc','sitemap.xml','ads.txt','not-a-real-page','_headers'):
    assert request(path)[0]==404,path
for path in ('assets/app.js','assets/data.js','assets/visuals.js','assets/style.css','assets/favicon.svg','assets/flags/1.svg','robots.txt'):
    assert request(path)[0]==200,path
assert request('science')[0]==200 # urllib follows canonical trailing-slash redirect
print('PASS: actual local Wrangler: 34 HTTP pages, noindex header, new canonical/OG, assets, private paths 404',flush=True)

with sync_playwright() as pw:
    browser=pw.chromium.launch(args=['--no-sandbox'])
    for width in (390,1280):
        context=browser.new_context(viewport={'width':width,'height':844})
        errors=[];external=[]
        def route(r):
            if r.request.url.startswith(base):r.continue_()
            else:external.append(r.request.url);r.abort()
        context.route('**/*',route)
        context.add_init_script("""Object.defineProperty(navigator,'share',{configurable:true,value:undefined});Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{window.__copied=t}}})""")
        page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(base,wait_until='load')
        share=page.get_by_role('button',name='친구에게 퀴즈 공유')
        share.click()
        copied=page.evaluate('window.__copied')
        assert urlsplit(copied).netloc==urlsplit(base).netloc
        assert parse_qs(urlsplit(copied).query)['utm_campaign']==['page_share']
        assert page.locator('.tile').count()==30
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.locator('[data-mode=daily]').click()
        assert page.evaluate('session.list.length')==10
        page.evaluate("""()=>{for(let i=0;i<10;i++){document.querySelectorAll('.choice')[session.list[session.index].choices.indexOf(session.list[session.index].answer)].click();document.getElementById('next').click()}}""")
        assert page.evaluate('session.score')==10
        assert page.evaluate('readHistory().length')==1
        page.locator('#share').click()
        page.wait_for_function("window.__copied.includes('seed=')")
        challenge=page.evaluate('window.__copied').split(' ')[-1]
        q=parse_qs(urlsplit(challenge).query);assert q['mode']==['daily'] and q['v']==['7']
        assert urlsplit(challenge).netloc==urlsplit(base).netloc
        ids=page.evaluate('session.list.map(q=>[q.id,q.choices])')
        page.goto(challenge,wait_until='load')
        assert page.evaluate('session.list.map(q=>[q.id,q.choices])')==ids
        page.goto(base+'science/',wait_until='load')
        assert page.locator('.examples details').count()==46
        page.locator('[data-mode=category10]').click()
        assert page.evaluate('session.list.length')==10
        assert not errors,errors
        assert not external,external
        context.close()
    browser.close()
print('PASS: real local HTTP browser: mobile/desktop, copy/share, daily 10/10, saved history, seeded replay, category quick quiz, no external requests',flush=True)
