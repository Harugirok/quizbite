"""Public build regression in a disposable repository only. Never deploy test fixtures."""
import json, pathlib, shutil, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
ROOT=pathlib.Path(__file__).resolve().parent.parent
SITE='https://quizbite.harugirok-lab.workers.dev/'
class Meta(HTMLParser):
    def __init__(self,s):super().__init__();self.a=[];self.feed(s)
    def handle_starttag(self,t,a):
        if t in ('meta','link'):self.a.append(dict(a))
# Actual search-only build uses the real notice and verification identifiers, not a fixture.
with tempfile.TemporaryDirectory() as tmp:
    root=pathlib.Path(tmp)/'repo';root.mkdir()
    for name in ('tools','assets','about','privacy','contact','workers'):
        shutil.copytree(ROOT/name,root/name)
    shutil.copy2(ROOT/'google3825b8491fd9dce4.html',root/'google3825b8491fd9dce4.html')
    cmd=[sys.executable,str(root/'tools/build_workers.py'),'--search-only']
    r=subprocess.run(cmd,capture_output=True,text=True)
    assert r.returncode!=0 and 'explicit operator acknowledgement' in r.stderr
    denied=subprocess.run(cmd+['--accept-pending-privacy-review','--enable-web-analytics'],capture_output=True,text=True)
    assert denied.returncode!=0 and 'Analytics requires full reviewed release' in denied.stderr
    subprocess.run(cmd+['--accept-pending-privacy-review'],check=True)
    dist=root/'dist'
    urls=[e.text for e in ET.parse(dist/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    assert len(urls)==len(set(urls))==31
    assert not (dist/'_headers').exists()
    assert (dist/'robots.txt').read_text(encoding='utf-8')=='User-agent: *\nAllow: /\nSitemap: '+SITE+'sitemap.xml\n'
    assert (dist/'google3825b8491fd9dce4.html').read_text(encoding='utf-8').strip()=='google-site-verification: google3825b8491fd9dce4.html'
    for url in urls:
        assert url.startswith(SITE)
        s=(dist/url[len(SITE):]/'index.html').read_text(encoding='utf-8')
        m=Meta(s).a
        assert [a['href'] for a in m if a.get('rel')=='canonical']==[url]
        assert not any(a.get('name')=='robots' and 'noindex' in a.get('content','') for a in m)
        assert 'beacon.min.js' not in s
        assert ('naver-site-verification' in s)==(url==SITE)
    assert (dist/'privacy/index.html').read_bytes()==(root/'workers/privacy.html').read_bytes()
    assert "https=false" in (dist/'assets/app.js').read_text(encoding='utf-8')
    assert not any((dist/x).exists() for x in ('workers','tools','ads.txt'))
    print('PASS: real search-only package, 31 indexable routes, acknowledged review, analytics off')
with tempfile.TemporaryDirectory() as tmp:
    root=pathlib.Path(tmp)/'repo';root.mkdir()
    for name in ('tools','assets','about','privacy','contact','workers'):
        shutil.copytree(ROOT/name,root/name)
    shutil.copy2(ROOT/'google3825b8491fd9dce4.html',root/'google3825b8491fd9dce4.html')
    cfg=root/'workers/release-review.json'
    review=json.loads(cfg.read_text(encoding='utf-8'))
    # This synthetic regression remains valid after actual operator approval.
    for key,val in review.items():
        if isinstance(val,bool):review[key]=True
    # Use the actual already verified ownership markers, never publish a fixture.
    assert review['naver_site_verification']
    assert not review['google_site_verification'] # Google uses an HTML file
    cfg.write_text(json.dumps(review),encoding='utf-8')
    # Synthetic approval and notice exist solely inside the temporary copy.
    policy=root/'workers/privacy.html'
    policy.write_text('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="robots" content="noindex,follow"><title>TEST FIXTURE</title></head><body><h1>TEST FIXTURE — NOT FOR PUBLICATION</h1><a href="../">Home</a></body></html>',encoding='utf-8')
    command=[sys.executable,str(root/'tools/build_workers.py'),'--public','--policy-reviewed']
    # Independently verify each approval flag fails closed, even with a non-draft fixture.
    for key,value in review.items():
        if isinstance(value,bool):
            cfg.write_text(json.dumps(dict(review,**{key:False})),encoding='utf-8')
            r=subprocess.run(command,capture_output=True,text=True)
            assert r.returncode!=0 and 'Public release blocked' in r.stderr,key
            assert not (root/'dist').exists(),key
    cfg.write_text(json.dumps(review),encoding='utf-8')
    r=subprocess.run(command[:-1],capture_output=True,text=True)
    assert r.returncode!=0 and 'Public release blocked' in r.stderr
    subprocess.run(command,check=True)
    dist=root/'dist'
    urls=[e.text for e in ET.parse(dist/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    assert len(urls)==len(set(urls))==31
    assert urls[0]==SITE
    assert (dist/'robots.txt').read_text(encoding='utf-8')=='User-agent: *\nAllow: /\nSitemap: '+SITE+'sitemap.xml\n'
    assert not (dist/'_headers').exists()
    assert (dist/'google3825b8491fd9dce4.html').read_text(encoding='utf-8').strip()=='google-site-verification: google3825b8491fd9dce4.html'
    for url in urls:
        assert url.startswith(SITE)
        f=dist/url[len(SITE):]/'index.html'
        s=f.read_text(encoding='utf-8')
        m=Meta(s).a
        assert [a['href'] for a in m if a.get('rel')=='canonical']==[url]
        assert [a['content'] for a in m if a.get('property')=='og:url']==[url]
        assert not any(a.get('name')=='robots' and 'noindex' in a.get('content','') for a in m)
        for key in ('google_site_verification','naver_site_verification'):
            tags=[a['content'] for a in m if a.get('name')==key.replace('_','-')]
            assert tags==([review[key]] if url==SITE and review[key] else []),(url,key)
        assert 'beacon.min.js' not in s
    assert 'TEST FIXTURE' in (dist/'privacy/index.html').read_text(encoding='utf-8')
    assert len(list(dist.rglob('index.html')))==34
    assert not any((dist/x).exists() for x in ('workers','tools','ads.txt'))
    assert "https=false" in (dist/'assets/app.js').read_text(encoding='utf-8')
print('PASS: synthetic public build only; 31 sitemap URLs, no global noindex, canonical/OG, exact existing ownership tags, analytics off; fixture discarded')

# Synthetic reviewed analytics build and ownership-only AdSense fixture. Never deployed.
with tempfile.TemporaryDirectory() as tmp:
    root=pathlib.Path(tmp)/'repo';root.mkdir()
    for name in ('tools','assets','about','privacy','contact','workers'):
        shutil.copytree(ROOT/name,root/name)
    shutil.copy2(ROOT/'google3825b8491fd9dce4.html',root/'google3825b8491fd9dce4.html')
    cfg=root/'workers/release-review.json';review=json.loads(cfg.read_text())
    for k,v in review.items():
        if isinstance(v,bool):review[k]=True
    cfg.write_text(json.dumps(review))
    g=root/'workers/growth-config.json';metrics=json.loads(g.read_text())
    metrics.update(cloudflare_web_analytics_token='a'*32,analytics_reviewed=True,adsense_verification_id='ca-pub-1234567890123456')
    g.write_text(json.dumps(metrics))
    policy=root/'workers/privacy.html'
    policy.write_text('<!doctype html><html><head><meta name="robots" content="noindex,follow"></head><body>TEST FIXTURE Cloudflare Web Analytics 수집을 사용합니다</body></html>',encoding='utf-8')
    cmd=[sys.executable,str(root/'tools/build_workers.py'),'--public','--policy-reviewed']
    subprocess.run(cmd+['--enable-web-analytics'],check=True)
    d=root/'dist'
    files=list(d.rglob('index.html'));assert len(files)==34
    for f in files:
        s=f.read_text(encoding='utf-8')
        assert s.count('beacon.min.js')==(0 if f.parent.name in ('about','privacy','contact') else 1)
        if 'beacon.min.js' in s:
            assert '<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js"' in s
            assert ('"token":"'+'a'*32+'"') in s
        assert 'pagead2.googlesyndication.com' not in s
        assert ('google-adsense-account' in s)==(f==d/'index.html')
    assert not (d/'ads.txt').exists()
    assert "https=false" in (d/'assets/app.js').read_text()
print('PASS: reviewed analytics fixture, ownership-only AdSense, no ad serving, GA off')
