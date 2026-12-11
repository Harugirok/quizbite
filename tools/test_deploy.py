"""Test actual HTTP navigation, storage and share replay under a project subpath."""
from pathlib import Path
from tempfile import TemporaryDirectory
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from shutil import copytree
import os, urllib.parse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
with TemporaryDirectory() as temp:
    copytree(ROOT,Path(temp)/'quizbite',ignore=lambda p,n:[x for x in n if x in {'.git','__pycache__'}])
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self,*args): pass
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=temp))
    Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/quizbite/'
    try:
        with sync_playwright() as pw:
            exe=os.getenv('CHROMIUM_PATH') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else None)
            browser=pw.chromium.launch(executable_path=exe,args=['--no-sandbox','--no-proxy-server'])
            ctx=browser.new_context(viewport={'width':390,'height':844},permissions=['clipboard-read','clipboard-write'])
            page=ctx.new_page(); errors=[]; bad=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('response',lambda r:bad.append((r.status,r.url)) if r.status>=400 else None)
            page.goto(url,wait_until='networkidle',timeout=10000)
            assert page.locator('.tile').count()==30
            links=page.locator('.tile').evaluate_all('(els)=>els.map(e=>e.href)')
            for link in links:
                page.goto(url);page.locator(f'.tile[href="./{link.rstrip("/").split("/")[-1]}/"]').click();page.wait_for_url(link)
                assert page.locator('.examples details').count() in (12,24,25,30,35,40,42,46)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            for slug in ('odd-letter','odd-color','shape-patterns','silhouettes'):
                page.goto(url+slug+'/')
                page.locator('[data-mode=category10]').click()
                assert page.locator('.visual-quiz').count()==1
                assert page.locator('.visual-quiz').evaluate('(el)=>el.getBoundingClientRect().width>0')
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.goto(url+'flags/')
            page.locator('[data-mode=category10]').click()
            assert page.locator('.flag-image').evaluate('(img)=>img.complete && img.naturalWidth>0') or page.locator('.flag-image').evaluate('(img)=>img.decode().then(()=>img.naturalWidth>0)')
            original=page.evaluate('session.list.map(q=>[q.id,q.choices])')
            for _ in range(10):
                i=page.evaluate('session.list[session.index].choices.indexOf(session.list[session.index].answer)')
                page.locator('.choice').nth(i).click();page.locator('#next').click()
            assert page.evaluate('session.score')==10
            page.locator('#share').click();page.wait_for_function("document.querySelector('#shareNotice').textContent.length>0")
            if page.locator('#shareNotice input').count(): shared=page.locator('#shareNotice input').input_value()
            else: shared=page.evaluate('navigator.clipboard.readText()').split()[-1]
            assert urllib.parse.urlsplit(shared).path.endswith('/flags/')
            page.reload();page.locator('#historyBtn').click();assert page.evaluate('readHistory().length')==1
            page.goto(shared);assert page.evaluate('session.list.map(q=>[q.id,q.choices])')==original
            page.goto(url);page.locator('#historyBtn').click();assert page.evaluate('readHistory()[0].score')==10
            assert not errors,errors;assert not bad,bad
            browser.close()
            print('PASS: real HTTP browser navigation (30 categories), flag image, mobile layout, 10 answers, localStorage across reload/navigation, clipboard/fallback share replay; no HTTP or JS errors')
    finally: server.shutdown()
