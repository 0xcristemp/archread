"""Render and test page content in Chromium without navigating to a network origin.
Requires Playwright + Chromium. This does not test hosting, storage persistence or service workers."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,re,os
ROOT=Path(__file__).resolve().parents[1]/'site'
OUT=Path(os.environ.get('ARCHREAD_QA','/mnt/data/archread-qa'));OUT.mkdir(exist_ok=True)
CSS=re.sub(r'@font-face\s*\{[^}]+\}','',(ROOT/'assets/reader.css').read_text())
JS=(ROOT/'assets/reader.js').read_text()
INDEX=(ROOT/'assets/search-index.js').read_text()
def load(name):
 s=(ROOT/name).read_text()
 s=re.sub(r'<link[^>]*rel="(?:stylesheet|manifest|icon)"[^>]*>','',s)
 s=re.sub(r'<script[^>]*src="assets/(?:reader|search-index)\.js"[^>]*></script>','',s)
 s=s.replace('</head>','<style>'+CSS+'</style></head>')
 return s.replace('</body>','<script>'+INDEX+'</script><script>'+JS+'</script></body>')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
 ctx=b.new_context(viewport={'width':1440,'height':1000},device_scale_factor=1)
 errors=[];pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)))
 def render(page,name):page.set_content(load(name),wait_until='domcontentloaded',timeout=10000)
 render(pg,'index.html');pg.screenshot(path=str(OUT/'desktop.png'),animations='disabled')
 render(pg,'learn-1-1.html');pg.screenshot(path=str(OUT/'reading-desktop.png'),animations='disabled')
 tested=0;multi=0
 for f in sorted(ROOT.glob('*.html')):
  if not f.name.startswith(('apply-','case-')):continue
  render(pg,f.name)
  for form in pg.locator('form.quiz').all():
   ans=form.get_attribute('data-answer').split(',');multi+=len(ans)>1
   for a in ans:form.locator('input[value="'+a+'"]').check()
   form.locator('button[type="submit"]').click();assert form.locator('.quiz-status').inner_text()=='Correct.',f.name;tested+=1
 assert tested==42
 render(pg,'search.html');pg.locator('#search').fill('dieu kien');assert pg.locator('#search-results a').count()>0
 render(pg,'glossary.html');pg.locator('#gloss-filter').fill('idempotency');assert pg.locator('.glossary-entry:visible').count()==1
 mobile=b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True)
 m=mobile.new_page();m.on('pageerror',lambda e:errors.append(str(e)))
 render(m,'index.html');m.screenshot(path=str(OUT/'mobile.png'),animations='disabled')
 render(m,'learn-1-1.html');m.screenshot(path=str(OUT/'reading-mobile.png'),animations='disabled')
 m.locator('#settingsbtn').click();m.locator('#aid').click();assert m.locator('.reading-aid details[open]').count()>0
 m.locator('#dark').click();assert m.locator('html').get_attribute('data-theme')=='dark'
 m.locator('#light').click();m.locator('#aid').click();m.locator('#settingsbtn').click()
 render(m,'apply-1-1.html');m.screenshot(path=str(OUT/'practice-mobile.png'),animations='disabled')
 over=[]
 for f in ['index.html','domain-1.html','learn-1-1.html','learn-5-6.html','apply-1-1.html','case-1.html','atlas.html','glossary.html','review.html','sources.html','english.html','mental.html','practice.html','saved.html','search.html']:
  render(m,f);r=m.evaluate('({scroll:document.documentElement.scrollWidth,viewport:window.innerWidth})');
  if r['scroll']>r['viewport']+1:over.append((f,r))
 print(json.dumps({'tested_questions':tested,'multiple_response':multi,'mobile_overflow':over,'js_errors':errors,'screenshots':str(OUT)},ensure_ascii=False));assert not over and not errors
 b.close()
