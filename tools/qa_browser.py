from playwright.sync_api import sync_playwright
from pathlib import Path
import json, os
BASE=os.environ.get('ARCHREAD_URL','http://localhost:8765/')
OUT=Path(os.environ.get('ARCHREAD_QA','/mnt/data/archread-qa'));OUT.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
    ctx=browser.new_context(viewport={'width':1440,'height':1050},device_scale_factor=1)
    # Make screenshot reproducible and explicitly test the system font fallback.
    ctx.route('https://cdn.jsdelivr.net/**',lambda route:route.abort())
    page=ctx.new_page(); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(BASE,wait_until='load');page.screenshot(path=str(OUT/'desktop.png'),animations='disabled')
    page.goto(BASE+'learn-1-1.html',wait_until='load');page.screenshot(path=str(OUT/'reading-desktop.png'),animations='disabled')
    page.locator('#save').click();assert page.locator('#save').get_attribute('aria-pressed')=='true'
    page.goto(BASE+'saved.html',wait_until='load');assert page.locator('#saved-list a').count()==1
    page.goto(BASE+'search.html',wait_until='load');page.locator('#search').fill('dieu kien');assert page.locator('#search-results a').count()>0
    page.goto(BASE+'glossary.html',wait_until='load');page.locator('#gloss-filter').fill('idempotency');assert page.locator('.glossary-entry:visible').count()==1
    page.goto(BASE+'apply-1-1.html',wait_until='load');form=page.locator('form.quiz').first;answer=form.get_attribute('data-answer').split(',');
    for a in answer:form.locator('input[value="'+a+'"]').check()
    form.locator('button[type="submit"]').click();assert form.locator('.quiz-status').inner_text()=='Correct.'
    # Validate every selectable question with the expected option(s), including multiple-response items.
    tested=0;multi=0
    for f in sorted(Path('/mnt/data/archread-project/site').glob('*.html')):
        if not f.name.startswith(('apply-','case-')):continue
        page.goto(BASE+f.name,wait_until='domcontentloaded')
        for q in page.locator('form.quiz').all():
            ans=q.get_attribute('data-answer').split(',');multi+=len(ans)>1
            for a in ans:q.locator('input[value="'+a+'"]').check()
            q.locator('button[type="submit"]').click();assert q.locator('.quiz-status').inner_text()=='Correct.',f.name;tested+=1
    assert tested==42,tested
    mobile=browser.new_context(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
    mobile.route('https://cdn.jsdelivr.net/**',lambda route:route.abort())
    m=mobile.new_page();m.on('pageerror',lambda e:errors.append(str(e)))
    m.goto(BASE,wait_until='load');m.screenshot(path=str(OUT/'mobile.png'),animations='disabled')
    m.goto(BASE+'learn-1-1.html',wait_until='load');m.screenshot(path=str(OUT/'reading-mobile.png'),animations='disabled',full_page=True)
    m.locator('#settingsbtn').click();m.locator('#aid').click();assert m.locator('.reading-aid details[open]').count()>0
    m.locator('#dark').click();assert m.locator('html').get_attribute('data-theme')=='dark'
    m.locator('#light').click();m.locator('#aid').click()
    m.locator('#offline').click();m.wait_for_function("document.querySelector('#offline-status').textContent.startsWith('Offline pages saved')",timeout=20000)
    m.wait_for_function('!!navigator.serviceWorker.controller',timeout=10000)
    cached=m.evaluate("async()=>{let ks=await caches.keys();let c=await caches.open(ks.find(x=>x.startsWith('archread-')));return (await c.keys()).length}")
    mobile.set_offline(True);m.goto(BASE+'learn-5-6.html',wait_until='domcontentloaded');assert m.locator('h1').is_visible();assert m.title().endswith('Archread')
    mobile.set_offline(False)
    # Check representative mobile routes for horizontal overflow.
    over=[]
    for f in ['index.html','domain-1.html','learn-1-1.html','learn-5-6.html','apply-1-1.html','case-1.html','atlas.html','glossary.html','review.html','sources.html','english.html','mental.html','practice.html','saved.html','search.html']:
        m.goto(BASE+f,wait_until='domcontentloaded');result=m.evaluate('({scroll:document.documentElement.scrollWidth,viewport:window.innerWidth})');
        if result['scroll']>result['viewport']+1:over.append((f,result))
    print(json.dumps({'tested_questions':tested,'multiple_response':multi,'offline_cached_files':cached,'mobile_overflow':over,'js_errors':errors,'screenshots':str(OUT)},ensure_ascii=False));assert not over and not errors
    browser.close()
