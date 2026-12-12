"""Create an isolated Cloudflare Pages PREVIEW package; never changes tracked files."""
from pathlib import Path
import argparse, re, shutil, subprocess, sys, tempfile
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
INFO = ('about','privacy','contact')
ASSETS = ('app.js','data.js','visuals.js','style.css','favicon.svg')
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--site-url', required=True, help='Explicit HTTPS root of target site; preview only')
    p.add_argument('--output', default='dist')
    a = p.parse_args()
    u = urlsplit(a.site_url)
    if u.scheme != 'https' or not u.hostname or u.username or u.password or u.path not in ('','/') or u.query or u.fragment:
        p.error('Use an explicit HTTPS host root without credentials, path, query or fragment')
    base = a.site_url.rstrip('/') + '/'
    dest = (ROOT / a.output).resolve()
    if dest.exists() or dest.parent != ROOT:
        p.error('Output must be a new direct child directory of the repository')
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        (work/'tools').mkdir()
        for name in ('build.py','questions.json','visuals.json','test.py'):
            shutil.copy2(ROOT/'tools'/name,work/'tools'/name)
        (work/'assets').mkdir()
        for name in ASSETS:
            shutil.copy2(ROOT/'assets'/name,work/'assets'/name)
        shutil.copytree(ROOT/'assets/flags',work/'assets/flags')
        for slug in INFO:
            shutil.copytree(ROOT/slug,work/slug)
        subprocess.run([sys.executable,str(work/'tools/build.py'),'--base-url',base],check=True)
        subprocess.run([sys.executable,str(work/'tools/test.py'),'--static-only'],check=True)
        urls = [x.text for x in ET.parse(work/'sitemap.xml').iter(NS+'loc')]
        assert len(urls)==31 and len(set(urls))==31
        package=work/'preview'
        package.mkdir()
        for url in urls:
            assert url.startswith(base)
            slug=url[len(base):].strip('/')
            assert not slug or re.fullmatch(r'[a-z][a-z-]*',slug)
            src=work/slug/'index.html'
            text=src.read_text(encoding='utf-8')
            assert text.count('href="'+url+'"')>=1
            text,n=re.subn(r'<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->','',text,flags=re.S)
            assert n==1
            text=text.replace('<head>','<head><meta name="robots" content="noindex,nofollow">',1)
            text=text.replace('기본 방문 통계 안내 (Cloudflare)','기본 방문 통계 안내 (Cloudflare · 미리보기에서는 비활성화)')
            target=package/slug/'index.html'
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(text,encoding='utf-8')
        for slug in INFO:
            shutil.copytree(work/slug,package/slug)
        shutil.copytree(work/'assets',package/'assets')
        app=package/'assets/app.js'
        js=app.read_text(encoding='utf-8')
        marker="https=location.protocol==='https:'"
        assert js.count(marker)==1
        app.write_text(js.replace(marker,'https=false',1),encoding='utf-8')
        # No ownership verification, ads.txt, source tools or indexable sitemap in preview.
        (package/'robots.txt').write_text('User-agent: *\nAllow: /\n',encoding='utf-8')
        (package/'_headers').write_text('/*\n  X-Robots-Tag: noindex, nofollow\n',encoding='utf-8')
        (package/'assets/app.js').read_text(encoding='utf-8')
        subprocess.run(['node','--check',str(app)],check=True)
        assert len(list(package.rglob('index.html')))==34
        assert all('beacon.min.js' not in f.read_text(encoding='utf-8') for f in package.rglob('*.html'))
        assert not any((package/x).exists() for x in ('tools','DEV_STATUS.md','GROWTH_PLAN.md','ads.txt','sitemap.xml'))
        shutil.copytree(package,dest)
    print('PASS: 34 preview pages; noindex, analytics disabled, public files only. No deployment performed.')
if __name__=='__main__':
    main()
