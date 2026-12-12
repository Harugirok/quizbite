"""Regression checks; optional browser test requires playwright and Chromium."""
from pathlib import Path
import json, re, xml.etree.ElementTree as ET, subprocess, argparse, threading, functools, urllib.request
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
ROOT=Path(__file__).resolve().parent.parent
D=json.loads((ROOT/'tools/questions.json').read_text()); raw=D['raw']; cats=D['categories']
slugs=['general-knowledge','science','history','geography','spelling','food','culture','mystery','brain-math','technology','nonsense','initials','detective','flags','surprising-facts','animals','space','human-body','capitals','daily-life','idioms','proverbs','food-initials','hard-trivia','culprit','patterns','odd-letter','odd-color','shape-patterns','silhouettes']
paths=['']+slugs
class Page(HTMLParser):
 def __init__(self,html):
  super().__init__();self.links=[];self.details=0;self.canon=[];self.feed(html)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='details' and a.get('class')!='metrics-settings':self.details+=1
  if a.get('rel')=='canonical':self.canon.append(a['href'])
  for key in ['href','src']:
   if key in a and not urlsplit(a[key]).scheme and not a[key].startswith('#'): self.links.append(a[key])
expected_counts={'general':46,'science':46,'history':42,'geo':42,'language':42,'food':42,'culture':42,'logic':42,'math':42,'tech':42,'nonsense':12,'initials':24,'cases':24,'flags':12,'surprise':30,'animals':35,'space':35,'body':30,'capitals':40,'life':30,'idioms':25,'proverbs':25,'foodinitials':25,'hard':25,'culprit':25,'patterns':25,'oddletter':40,'oddcolor':40,'shape':40,'silhouette':30}
assert len(cats)==30 and {k:len(v) for k,v in raw.items()}==expected_counts
old=json.loads((ROOT.parent/'quizbite-v0.3/tools/questions.json').read_text()) if (ROOT.parent/'quizbite-v0.3/tools/questions.json').exists() else None
if old: assert all(raw[k][:len(v)]==v for k,v in old['raw'].items())
# Independently verify initials match exactly one option
initial_letters="ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
def initials(word):return "".join(initial_letters[(ord(c)-0xac00)//588] for c in word if 0xac00<=ord(c)<=0xd7a3)
for q in raw['initials']:
 clue=q[0].split('] ')[1].split(' —')[0];assert [a for a in q[1:5] if initials(a)==clue]==[q[1]],q
for q in raw['foodinitials']:
 clue=q[0].split(' —')[0].split(' ')[-1];assert [a for a in q[1:5] if initials(a)==clue]==[q[1]],q
for i,q in enumerate(raw['patterns']):
 s=list(map(float,q[0].split(' —')[0].split(', ')))
 a=(s[-1]+s[1]-s[0] if i<5 else s[-1]*s[1]/s[0] if i<10 else s[-1]+2*(s[-1]-s[-2])-(s[-2]-s[-3]) if i<15 else s[-1]+s[-2] if i<20 else s[4]+1)
 assert a==float(q[1]),q
visuals=json.loads((ROOT/'tools/visuals.json').read_text())
visual_categories=('oddletter','oddcolor','shape','silhouette')
assert set(visuals)=={f'{k}-{i}' for k in visual_categories for i in range(1,len(raw[k])+1)}
assert len(visuals)==150 and len({v['svg'] for v in visuals.values()})==150
for v in visuals.values():
 root=ET.fromstring(v['svg']);assert root.tag=='{http://www.w3.org/2000/svg}svg' and root.get('role')=='img'
 assert all(x.tag.split('}')[-1] in ('svg','rect','text','g','circle','ellipse','path','polygon') for x in root.iter())
assert len(D['flag_alt'])==12
for i in range(1,13):ET.parse(ROOT/f'assets/flags/{i}.svg')
allq=[q for v in raw.values() for q in v];assert len({q[0] for q in allq})==1000
assert all(len(q)==6 and all(t.strip() for t in q) and len(set(q[1:5]))==4 for q in allq)
canon=[]
for slug in paths:
 f=ROOT/slug/'index.html';html=f.read_text();assert html.count("<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{\"token\": \"9ae664900ba949f7a9d7c534afe550fa\"}'></script><!-- End Cloudflare Web Analytics -->")==1,(slug,'Cloudflare snippet');assert html.count('기본 방문 통계 안내 (Cloudflare)')==1,(slug,'privacy notice');p=Page(html);assert p.details==(len(raw[cats[slugs.index(slug)][0]]) if slug else 0);assert len(p.canon)==1;canon+=p.canon
 for link in p.links:
  target=(f.parent/unquote(urlsplit(link).path)).resolve();assert target.exists(),(slug,link)
# Draft service pages: links from home, no tags or quiz scripts, no indexing before review.
home=(ROOT/'index.html').read_text()
for slug in ['about','privacy','contact']:
 f=ROOT/slug/'index.html'; content=f.read_text()
 assert f'href="./{slug}/"' in home
 assert '<meta name="robots" content="noindex,follow">' in content
 assert '<script' not in content.lower()
 assert '<h1>' in content and 'href="../"' in content
 for link in Page(content).links:
  assert (f.parent/unquote(urlsplit(link).path)).resolve().exists(),(slug,link)
assert len(set(canon))==31
assert [e.text for e in ET.parse(ROOT/'sitemap.xml').getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]==canon
for file in ['app.js','data.js','visuals.js']:subprocess.run(['node','--check',str(ROOT/'assets'/file)],check=True)
# independently recomputed numerical keys
from fractions import Fraction as F
from math import gcd,lcm,comb,factorial,isqrt
expected=[f'{int(8000/F(4,5)):,}원',str(6*7),'90도',str(F(1,2)**2),str(sum(range(1,11))),str(int(15/F(1,4))),f'{int(20000*F(9,10)**2):,}원',f'{int((1-F(6,5)*F(4,5))*100)}% 감소',f'{60//2}km',f'{int(2/(F(1,30)+F(1,60)))}km/h','2.5L',str(sum([3,7,11,15])//4),str(sorted([2,4,9,10,20])[2]),f'{20//3}개',str(F(3,6)),str(1-F(1,2)**3),f'{isqrt(12**2+5**2)}cm','9π cm²',f'{2*3*4}cm³',str(45*3//5),str(F('0.125')),str(F(3,4)-F(2,3)),f'{abs(6*30+30//2-30*6)}도',str(36//3-7),str(27*3),str(lcm(12,18)),str(gcd(48,60)),str(factorial(5)),str(comb(4,2)),f'{100*5*2//100}만원']
expected += [f'{32000*3//4:,}원',str(F(6,36)),f'{int(100*F(11,10)*F(9,10))}만원',str((8+12+19)//3),f'{(28//4)**2}cm²',str(48*3//8),str(sum(range(1,16))),f'{(43+5)//6}개',f'{2*(9+4)}cm',str(F(1,2)**4),str(F('3.75')),f'{comb(4,2)}번']
assert [q[1] for q in raw['math']]==expected
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{server.server_port}/'
for slug in paths+['about','privacy','contact']:
 with urllib.request.urlopen(url+(slug+'/' if slug else '')) as r: assert r.status==200
for i in range(1,13):
 with urllib.request.urlopen(url+f'assets/flags/{i}.svg') as r: assert r.status==200 and r.headers.get_content_type()=='image/svg+xml'
print('PASS: 1000 records, 42 math keys, 31 HTML pages/sitemap/link checks/HTTP, JS syntax')
if argparse.ArgumentParser().parse_known_args()[1]==['--static-only']:server.shutdown();raise SystemExit
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(**({'executable_path':'/usr/bin/chromium'} if Path('/usr/bin/chromium').exists() else {}),args=['--no-sandbox']); errors=[]
 def load(slug='',old=False,prev=False):
  page=b.new_page(viewport={'width':390,'height':844});page.on('pageerror',lambda e:errors.append(str(e)))
  root=ROOT.parent/'quizbite-v0.3' if prev else (ROOT if not old else ROOT.parent/'quizbite-v0.2')
  html=(root/slug/'index.html').read_text();html=html.replace("<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{\"token\": \"9ae664900ba949f7a9d7c534afe550fa\"}'></script><!-- End Cloudflare Web Analytics -->",''); html=re.sub(r'<script defer src="[^"]+"></script>','',html);html=re.sub(r'<link rel="stylesheet"[^>]+>','',html)
  page.set_content(html);page.add_style_tag(path=str(root/'assets/style.css'))
  page.evaluate("Object.defineProperty(window,'localStorage',{value:(()=>{const m=new Map();return {getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}})()})")
  for file in ['data.js','visuals.js','app.js']:page.add_script_tag(path=str(root/'assets'/file)) if (root/'assets'/file).exists() else None
  return page
 # Share button regression: visible label and sufficient contrast on home and category, at mobile/desktop widths.
 for slug in ('','science'):
  page=load(slug)
  for width in (390,1280):
   page.set_viewport_size({'width':width,'height':844})
   share=page.get_by_role('button',name='친구에게 퀴즈 공유')
   assert share.count()==1 and share.is_visible()
   contrast=share.evaluate(r"""el=>{
    const s=getComputedStyle(el);
    const lum=c=>{const v=c.match(/\d+(?:\.\d+)?/g).slice(0,3).map(Number).map(x=>{x/=255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]};
    const a=lum(s.color),b=lum(s.backgroundColor);
    return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)
   }""")
   assert contrast>=4.5,(slug,width,contrast)
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.close()
 page=load();assert page.locator('.tile').count()==30;assert page.locator('.mathbite-card').count()==1;page.close()
 for slug,(k,*_) in zip(slugs,cats):
  n=len(raw[k]);page=load(slug);assert page.locator('.examples details').count()==n
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.locator('[data-mode=category10]').click();assert page.evaluate('session.list.length')==10
  page.evaluate('session.finished=true');page.evaluate('restoreLanding()');page.locator('[data-mode=category]').click()
  assert page.evaluate('session.list.length')==n
  if k=='flags': assert page.locator('.flag-image').count()==1 and page.locator('.flag-image').get_attribute('alt')
  if k in visual_categories: assert page.locator('.visual-quiz').count()==1 and page.locator('.visual-quiz').get_attribute('aria-label')
  page.evaluate("""()=>{for(let i=0;i<session.list.length;i++){document.querySelectorAll('.choice')[session.list[session.index].choices.indexOf(session.list[session.index].answer)].click();document.getElementById('next').click()}}""")
  assert page.evaluate('session.score')==n;assert page.locator('.result-score').inner_text().replace(' ','')==f'{n}/{n}'
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert page.evaluate('readHistory().length')==1
  page.close()
 page=load();page.evaluate("start('random','','old-seed','1')");old=page.evaluate('session.list.map(q=>[q.id,q.choices])')
 if (ROOT.parent/'quizbite-v0.2/assets/app.js').exists():
  legacy=load(old=True);legacy.evaluate("start('random','','old-seed')");assert legacy.evaluate('session.list.map(q=>[q.id,q.choices])')==old;legacy.close()
 page.evaluate("start('random','','new-seed','2')");new=page.evaluate('session.list.map(q=>[q.id,q.choices])');assert len(new)==10
 if (ROOT.parent/'quizbite-v0.3/assets/app.js').exists():
  prev=load(prev=True);prev.evaluate("start('random','','new-seed','2')");assert prev.evaluate('session.list.map(q=>[q.id,q.choices])')==new;prev.close()
 page.evaluate("start('category','flags','flags-seed','3')");assert page.evaluate('session.list.length')==12
 page.evaluate("start('category','general','legacy-seed','3')");assert page.evaluate('session.list.length')==30
 page.evaluate("start('category','general','current-seed','4')");assert page.evaluate('session.list.length')==46
 page.evaluate("start('random','','new-seed','2')");assert page.evaluate('session.list.map(q=>[q.id,q.choices])')==new
 page.evaluate("""()=>{start('daily');const a=JSON.stringify(session.list.map(q=>q.id));start('daily');if(a!==JSON.stringify(session.list.map(q=>q.id)))throw Error('daily mismatch');start('endless');answer(session.list[0].choices.findIndex(v=>v!==session.list[0].answer));document.getElementById('next').click();if(!session.finished||session.score!==0)throw Error('endless mismatch');start('time');session.deadline=Date.now()-1;updateTimer();if(!session.finished)throw Error('timer mismatch')}""")
 assert not errors,errors;page.close();page=load();b.close()
server.shutdown();print('PASS: Chromium injected assets, 1000/1000 correct-path clicks, 30 quick modes, mock storage, seeded replay, daily/endless/timer, mobile overflow; no page errors')
