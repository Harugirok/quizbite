"""Build a Workers static-asset candidate. No network or deployment; no tracked files changed."""
from pathlib import Path
import argparse, re, shutil, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

ROOT=Path(__file__).resolve().parent.parent
BASE='https://quizbite.harugirok-lab.workers.dev/'
INFO=('about','privacy','contact')
ASSETS=('app.js','data.js','visuals.js','style.css','favicon.svg')
NS='{http://www.sitemaps.org/schemas/sitemap/0.9}'
class Page(HTMLParser):
    def __init__(self,s):
        super().__init__();self.links=[];self.canonical=[];self.og=[];self.robots=[];self.feed(s)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('rel')=='canonical':self.canonical.append(a['href'])
        if a.get('property')=='og:url':self.og.append(a['content'])
        if a.get('name')=='robots':self.robots.append(a['content'])
        for k in ('href','src'):
            if k in a and not urlsplit(a[k]).scheme and not a[k].startswith('#'):self.links.append(a[k])
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',default='dist')
    p.add_argument('--public',action='store_true',help='Indexable build, only after approved policy and explicit release approval')
    p.add_argument('--policy-reviewed',action='store_true')
    a=p.parse_args()
    dest=(ROOT/a.output).resolve()
    if dest.exists() or dest.parent!=ROOT:p.error('Output must be a new direct child of repository')
    policy=(ROOT/'privacy/index.html').read_text(encoding='utf-8')
    if a.public and (not a.policy_reviewed or '검토용 초안' in policy or '운영자 확인 전 초안' in policy):
        p.error('Public release blocked: final privacy policy and explicit approval required')
    with tempfile.TemporaryDirectory() as temp:
        work=Path(temp)/'source';work.mkdir();(work/'tools').mkdir();(work/'assets').mkdir()
        for name in ('build.py','questions.json','visuals.json','test.py'):
            shutil.copy2(ROOT/'tools'/name,work/'tools'/name)
        for name in ASSETS:shutil.copy2(ROOT/'assets'/name,work/'assets'/name)
        shutil.copytree(ROOT/'assets/flags',work/'assets/flags')
        for slug in INFO:shutil.copytree(ROOT/slug,work/slug)
        subprocess.run([sys.executable,str(work/'tools/build.py'),'--base-url',BASE],check=True)
        subprocess.run([sys.executable,str(work/'tools/test.py'),'--static-only'],check=True)
        urls=[x.text for x in ET.parse(work/'sitemap.xml').iter(NS+'loc')]
        assert len(urls)==len(set(urls))==31
        package=Path(temp)/'dist';package.mkdir()
        # Only the exact owner-supplied verification file, not arbitrary source files.
        verification=ROOT/'google3825b8491fd9dce4.html'
        assert verification.read_text(encoding='utf-8').strip()=='google-site-verification: google3825b8491fd9dce4.html'
        shutil.copy2(verification,package/verification.name)
        for url in urls:
            assert url.startswith(BASE)
            slug=url[len(BASE):].strip('/')
            assert not slug or re.fullmatch(r'[a-z][a-z-]*',slug)
            s=(work/slug/'index.html').read_text(encoding='utf-8')
            # Do not reuse old-host analytics tokens or claim measurement before account checks.
            s,n=re.subn(r'<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->','',s,flags=re.S);assert n==1
            s,n=re.subn(r'<details class="metrics-settings"><summary>기본 방문 통계 안내 \(Cloudflare\)</summary>.*?</details>','<p>신규 호스트 방문 통계는 설정 검증 전까지 비활성화되어 있습니다.</p>',s,flags=re.S);assert n==1
            if not slug:s=s.replace('<head>','<head><meta name="naver-site-verification" content="2985dd429b5feb231497ced4e55ab0e7adc45136">',1)
            if not a.public:s=s.replace('<head>','<head><meta name="robots" content="noindex,follow">',1)
            pg=Page(s);assert pg.canonical==pg.og==[url]
            assert pg.robots==([] if a.public else ['noindex,follow'])
            f=package/slug/'index.html';f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s,encoding='utf-8')
        for slug in INFO:
            shutil.copytree(work/slug,package/slug)
        shutil.copytree(work/'assets',package/'assets')
        app=package/'assets/app.js';js=app.read_text(encoding='utf-8')
        marker="https=location.protocol==='https:'";assert js.count(marker)==1
        app.write_text(js.replace(marker,'https=false',1),encoding='utf-8')
        subprocess.run(['node','--check',str(app)],check=True)
        # Update the draft to reflect the new host; final policy must be reviewed separately.
        pf=package/'privacy/index.html'
        s=pf.read_text(encoding='utf-8')
        s=s.replace('현재 GitHub Pages에서 제공됩니다.','신규 사이트는 Cloudflare Workers에서 제공되며 기존 GitHub Pages 사이트는 별도로 유지됩니다.')
        s,n=re.subn(r'퀴즈 페이지의 Cloudflare Web Analytics는.*?브라우저 추적 차단으로 일부 수집을 제한할 수 있습니다\.','신규 호스트에서는 Cloudflare Web Analytics 태그를 비활성화합니다. 호스팅 계정의 자동 삽입 설정도 별도로 확인해야 합니다.',s,flags=re.S)
        s=re.sub(r'<h2>선택적 Google Analytics</h2>.*?(?=<h2>공유와 이메일 문의</h2>)','<h2>선택적 Google Analytics</h2><p>신규 호스트에서는 Google Analytics 수집을 비활성화합니다. 재활성화하기 전 동의 및 처리 방침을 검토합니다.</p>',s,flags=re.S)
        pf.write_text(s,encoding='utf-8')
        if a.public:
            shutil.copy2(work/'sitemap.xml',package/'sitemap.xml')
            shutil.copy2(work/'robots.txt',package/'robots.txt')
        else:
            (package/'robots.txt').write_text('User-agent: *\nAllow: /\n',encoding='utf-8')
            (package/'_headers').write_text('/*\n  X-Robots-Tag: noindex, follow\n',encoding='utf-8')
        # Validate relative navigation, assets, exact route inventory and absence of development files.
        for f in package.rglob('index.html'):
            s=f.read_text(encoding='utf-8');assert 'beacon.min.js' not in s
            for link in Page(s).links:
                target=(f.parent/unquote(urlsplit(link).path)).resolve()
                assert target.is_relative_to(package.resolve()) and target.exists(),(str(f),link)
        assert len(list(package.rglob('index.html')))==34
        assert not any((package/x).exists() for x in ('tools','DEV_STATUS.md','GROWTH_PLAN.md','ads.txt'))
        for name in ('data.js','visuals.js'):
            assert (package/'assets'/name).read_bytes()==(ROOT/'assets'/name).read_bytes(),name
        # Source questions and app gameplay remain unchanged; only analytics guard differs in package.
        assert app.read_text(encoding='utf-8').replace('https=false',marker,1)==js
        shutil.copytree(package,dest)
    print('PASS: Workers 34 pages, canonical/OG new root, links/assets, unchanged data, analytics off; public='+str(a.public))
if __name__=='__main__':main()
