"""Build a Workers static-asset candidate. No network or deployment; no tracked files changed."""
from pathlib import Path
import argparse, json, re, shutil, subprocess, sys, tempfile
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
    modes=p.add_mutually_exclusive_group()
    modes.add_argument('--public',action='store_true',help='Full reviewed release')
    modes.add_argument('--search-only',action='store_true',help='Index existing anonymous quiz only; no analytics or ads; policy review remains open')
    p.add_argument('--policy-reviewed',action='store_true')
    p.add_argument('--accept-pending-privacy-review',action='store_true',help='Operator acknowledges unresolved provider terms; not legal approval')
    p.add_argument('--enable-web-analytics',action='store_true',help='Reviewed Cloudflare Web Analytics manual tag only')
    a=p.parse_args()
    dest=(ROOT/a.output).resolve()
    if dest.exists() or dest.parent!=ROOT:p.error('Output must be a new direct child of repository')
    policy=(ROOT/'workers/privacy.html').read_text(encoding='utf-8')
    review=json.loads((ROOT/'workers/release-review.json').read_text(encoding='utf-8'))
    required=('policy_reviewed','hosting_terms_and_transfers_confirmed','email_and_retention_confirmed','children_and_rights_reviewed','dashboard_analytics_and_logs_confirmed')
    if a.public and (not a.policy_reviewed or not all(review.get(k) is True for k in required) or any(x in policy for x in ('검토용 초안','운영자 확인 전 초안','확정하지 않았습니다','운영자 확인 후 확정','확인해야 합니다'))):
        p.error('Public release blocked: final privacy policy and explicit approval required')
    if a.search_only and (not a.accept_pending_privacy_review or not review.get('email_and_retention_confirmed') is True):
        p.error('Search-only release requires explicit operator acknowledgement and agreed inquiry retention')
    if a.accept_pending_privacy_review and not a.search_only:p.error('Acknowledgement is only for search-only mode')
    metrics=json.loads((ROOT/'workers/growth-config.json').read_text(encoding='utf-8'))
    analytics_token=metrics['cloudflare_web_analytics_token']; ads=metrics['adsense_verification_id']
    if analytics_token and not re.fullmatch(r'[a-fA-F0-9]{32}',analytics_token):p.error('Invalid Web Analytics site token')
    if ads and not re.fullmatch(r'ca-pub-[0-9]{16}',ads):p.error('Invalid AdSense verification ID')
    if a.enable_web_analytics and (not a.public or metrics['analytics_reviewed'] is not True or not analytics_token or 'Cloudflare Web Analytics 수집을 사용합니다' not in policy):
        p.error('Analytics requires full reviewed release, site token and updated policy')
    indexable=a.public or a.search_only
    tags=[]
    for key in ('google_site_verification','naver_site_verification'):
        token=review[key]
        if not isinstance(token,str) or (token and not re.fullmatch(r'[A-Za-z0-9_-]{8,200}',token)):p.error('Invalid verification token: '+key)
        if token:tags.append('<meta name="'+key.replace('_','-')+'" content="'+token+'">')
    if ads:tags.append('<meta name="google-adsense-account" content="'+ads+'">')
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
            if a.enable_web_analytics:
                s=s.replace('신규 호스트 방문 통계는 설정 검증 전까지 비활성화되어 있습니다.','Cloudflare Web Analytics 수집을 사용합니다. 자세한 내용은 개인정보 처리 안내를 확인하세요.')
                snippet='<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{"token":"'+analytics_token+'"}\'></script>'
                assert s.count('</body>')==1
                s=s.replace('</body>',snippet+'</body>',1)
            if not slug:s=s.replace('<head>','<head>'+''.join(tags),1)
            if not indexable:s=s.replace('<head>','<head><meta name="robots" content="noindex,follow">',1)
            pg=Page(s);assert pg.canonical==pg.og==[url]
            assert pg.robots==([] if indexable else ['noindex,follow'])
            f=package/slug/'index.html';f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s,encoding='utf-8')
        for slug in INFO:
            shutil.copytree(work/slug,package/slug)
        shutil.copytree(work/'assets',package/'assets')
        app=package/'assets/app.js';js=app.read_text(encoding='utf-8')
        marker="https=location.protocol==='https:'";assert js.count(marker)==1
        app.write_text(js.replace(marker,'https=false',1),encoding='utf-8')
        subprocess.run(['node','--check',str(app)],check=True)
        # Worker-specific notice, never overwrite legacy GitHub Pages policy.
        (package/'privacy/index.html').write_text(policy,encoding='utf-8')
        if indexable:
            shutil.copy2(work/'sitemap.xml',package/'sitemap.xml')
            shutil.copy2(work/'robots.txt',package/'robots.txt')
        else:
            (package/'robots.txt').write_text('User-agent: *\nAllow: /\n',encoding='utf-8')
            (package/'_headers').write_text('/*\n  X-Robots-Tag: noindex, follow\n',encoding='utf-8')
        # Validate relative navigation, assets, exact route inventory and absence of development files.
        for f in package.rglob('index.html'):
            s=f.read_text(encoding='utf-8');assert s.count('beacon.min.js')==(1 if a.enable_web_analytics and str(f.parent.relative_to(package)) not in INFO else 0)
            assert 'pagead2.googlesyndication.com' not in s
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
    print('PASS: Workers 34 pages, canonical/OG new root, links/assets, unchanged data, GA/ads off; indexable='+str(indexable))
if __name__=='__main__':main()
