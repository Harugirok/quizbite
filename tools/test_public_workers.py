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
with tempfile.TemporaryDirectory() as tmp:
    root=pathlib.Path(tmp)/'repo';root.mkdir()
    for name in ('tools','assets','about','privacy','contact','workers'):
        shutil.copytree(ROOT/name,root/name)
    shutil.copy2(ROOT/'google3825b8491fd9dce4.html',root/'google3825b8491fd9dce4.html')
    cfg=root/'workers/release-review.json'
    review=json.loads(cfg.read_text(encoding='utf-8'))
    assert review['policy_reviewed'] is False, 'Remove synthetic review test when final review is approved'
    for key,val in review.items():
        if isinstance(val,bool):review[key]=True
    review['google_site_verification']='TEST_ONLY_GOOGLE_123456'
    review['naver_site_verification']='TEST_ONLY_NAVER_123456'
    cfg.write_text(json.dumps(review),encoding='utf-8')
    # Synthetic approval and notice exist solely inside the temporary copy.
    policy=root/'workers/privacy.html'
    policy.write_text('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="robots" content="noindex,follow"><title>TEST FIXTURE</title></head><body><h1>TEST FIXTURE — NOT FOR PUBLICATION</h1><a href="../">Home</a></body></html>',encoding='utf-8')
    subprocess.run([sys.executable,str(root/'tools/build_workers.py'),'--public','--policy-reviewed'],check=True)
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
            assert tags==([review[key]] if url==SITE else []),(url,key)
        assert 'beacon.min.js' not in s
    assert 'TEST FIXTURE' in (dist/'privacy/index.html').read_text(encoding='utf-8')
    assert len(list(dist.rglob('index.html')))==34
    assert not any((dist/x).exists() for x in ('workers','tools','ads.txt'))
    assert "https=false" in (dist/'assets/app.js').read_text(encoding='utf-8')
print('PASS: synthetic public build only; 31 sitemap URLs, no global noindex, canonical/OG, exact test ownership tags, analytics off; fixture discarded')
