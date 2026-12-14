"""Lazarus Design OS geometry and screenshot probe. Does not certify visual QA."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
import json, os, subprocess, tempfile, base64
from urllib.parse import urlparse

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'mobile-proof'
OUT.mkdir(exist_ok=True)
PAGES=['index.html','beranda.html','tentang.html','kirim-naskah.html','kebijakan-redaksi.html','cari.html','404.html']
PAGES+= [str(p.relative_to(ROOT)) for p in sorted((ROOT/'bentuk').glob('*/index.html'))]
PAGES+= [str(p.relative_to(ROOT)) for p in sorted((ROOT/'artikel').glob('*/index.html')) if 'http-equiv="refresh"' not in p.read_text()]
WIDTHS=[(320,800),(390,844),(640,900),(768,1024),(1024,768),(1440,900),(844,390)]
STYLE='*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important}p{margin-bottom:2em!important}'
rows=[]
errors=[]
def measure(page):
    return page.evaluate("""() => {
      const w=document.documentElement.clientWidth;
      const overflow=document.documentElement.scrollWidth-w;
      const visible=e=>{const closed=e.closest('details:not([open])');if(closed&&!e.closest('summary'))return false;const b=e.getBoundingClientRect(),s=getComputedStyle(e);return b.width>0&&b.height>0&&s.visibility!=='hidden'&&s.display!=='none'};
      const clipping=[...document.querySelectorAll('main h1,main h2,main h3,main p,nav a,header a,header button,header summary,footer a,main button,main input')].filter(visible).filter(e=>{const b=e.getBoundingClientRect();return b.left < -2 || b.right > w+2 || ((getComputedStyle(e).overflowX==='hidden'||getComputedStyle(e).overflowX==='clip')&&e.scrollWidth>e.clientWidth+2)}).map(e=>({tag:e.tagName,text:e.textContent.trim().slice(0,90),left:Math.round(e.getBoundingClientRect().left),right:Math.round(e.getBoundingClientRect().right)}));
      const broken=[...document.images].filter(e=>e.complete&&!e.naturalWidth).map(e=>e.getAttribute('src'));
      return {overflow,clipping,broken,bodyFont:getComputedStyle(document.querySelector('.article-content')||document.body).fontSize,fonts:document.fonts.status};
    }""")
def record(page,route,w,h,state):
    m=measure(page)
    row={'page':route,'width':w,'height':h,'state':state,**m}
    rows.append(row)
    if m['overflow']>2 or m['clipping'] or m['broken']: errors.append(row)
    print(json.dumps(row,ensure_ascii=False),flush=True)
def shot(page,name):
    page.screenshot(path=str(OUT/name),animations='disabled',timeout=30000)
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'nalar_hakim'
    path.symlink_to(ROOT,target_is_directory=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=tmp))
    Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/nalar_hakim/'
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        print('Browser:',browser.version,'Commit:',subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),flush=True)
        for w,h in WIDTHS:
            context=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,has_touch=w<768,is_mobile=w<768,reduced_motion='reduce')
            page=context.new_page()
            for route in PAGES:
                page.goto(url+route,wait_until='load')
                page.evaluate('document.fonts.ready')
                page.locator('img').evaluate_all("(imgs)=>imgs.forEach(i=>i.loading='eager')")
                page.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))")
                name=route.replace('/index.html','').replace('/','-').replace('.html','')
                record(page,route,w,h,page.locator('html').get_attribute('data-theme'))
                if w in (320,390):
                    page.screenshot(path=str(OUT/f'{name}-{w}-full.png'),full_page=True,animations='disabled',timeout=30000)
                    sections=page.locator('header.landing-header,main > section,main > .home-intro,main > .hero-grid,main > .article-grid,main > .submission-layout,main > article > header,main > article > figure,main > article > .article-content > aside,main > article > .article-content > details,main > article > .article-content > section,main > article > footer,main > .related-section,body > footer')
                    for i in range(sections.count()):
                        section=sections.nth(i)
                        if section.is_visible():
                            section.screenshot(path=str(OUT/f'{name}-{w}-section-{i}.png'),animations='disabled',timeout=30000)
                    if page.locator('.header-actions details > summary').count():
                        page.locator('.header-actions details > summary').click()
                        record(page,route,w,h,'search-open')
                        page.locator('.header-actions details > summary').click()
                    donation=page.locator('details.donation > summary')
                    if donation.count():
                        donation.click()
                        record(page,route,w,h,'donation-open')
                        donation.click()
                    toggle=page.locator('[data-theme-toggle]')
                    if toggle.count() and toggle.first.is_visible():
                        toggle.first.click()
                        record(page,route,w,h,'dark')
                        toggle.first.click()
                    page.add_style_tag(content=STYLE)
                    record(page,route,w,h,'text-spacing')
                elif route in ('index.html','beranda.html'):
                    shot(page,f'{name}-{w}x{h}.png')
            context.close()
        route=next(p for p in PAGES if p.startswith('artikel/'))
        for w,h in [(320,800),(390,844),(844,390)]:
            ctx=browser.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True,reduced_motion='no-preference')
            p=ctx.new_page()
            p.goto(url+route)
            p.evaluate('document.fonts.ready')
            rail=p.locator('.nh-reading-rail')
            assert rail.count()==1
            def move(fraction):
                p.evaluate("""f=>{const a=document.querySelector('main.single-main article.article-layout'),b=a.querySelector('.article-content');const start=a.getBoundingClientRect().top+scrollY,end=b.getBoundingClientRect().bottom+scrollY;scrollTo(0,start+Math.max(0,end-start-innerHeight)*f)}""",fraction)
                p.wait_for_timeout(180)
                return float(rail.evaluate("(e)=>e.style.getPropertyValue('--nh-reading-progress')"))
            first=move(.25); mid=move(.65); back=move(.30); end=move(1)
            assert 0.18<first<.32 and .58<mid<.72 and .23<back<.37 and end>.98,(w,first,mid,back,end)
            assert rail.is_visible()
            assert rail.evaluate("e=>getComputedStyle(e).pointerEvents")=='none'
            record(p,route,w,h,'motion-end')
            move(.5)
            shot(p,f'reading-rail-{w}x{h}.png')
            p.emulate_media(reduced_motion='reduce')
            assert not rail.is_visible()
            p.emulate_media(reduced_motion='no-preference')
            move(.5)
            assert rail.is_visible()
            p.set_viewport_size({'width':1440,'height':900})
            p.wait_for_timeout(120)
            assert not rail.is_visible()
            p.set_viewport_size({'width':w,'height':h})
            p.wait_for_timeout(120)
            move(.5)
            assert rail.is_visible()
            print('MOTION PASS',w,h,first,mid,back,end,flush=True)
            ctx.close()
        ctx=browser.new_context(viewport={'width':320,'height':800},java_script_enabled=False)
        p=ctx.new_page()
        p.goto(url+route)
        assert p.locator('main article h1').is_visible()
        assert p.locator('#sumber-rujukan').count()==1
        assert p.locator('.nh-reading-rail').count()==0
        ctx.close()
        for w,h in [(320,800),(390,844),(844,390)]:
            ctx=browser.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True,reduced_motion='no-preference')
            p=ctx.new_page()
            p.goto(url+'index.html')
            p.evaluate('document.fonts.ready')
            assert p.locator('[data-butterfly-perch]').count()==1
            p.goto(url+'beranda.html')
            cover=p.locator('.lead-story .story-image')
            cover.scroll_into_view_if_needed()
            p.wait_for_function("document.querySelector('.lead-story .story-image').hasAttribute('data-nh-reveal')")
            img=cover.locator('img')
            assert img.evaluate("e=>getComputedStyle(e).animationName")=='nh-cover-settle'
            p.wait_for_timeout(800)
            assert img.evaluate("e=>getComputedStyle(e).transform") in ('none','matrix(1, 0, 0, 1, 0, 0)')
            record(p,'beranda.html',w,h,'cover-settled')
            p.emulate_media(reduced_motion='reduce')
            p.wait_for_function("getComputedStyle(document.querySelector('.lead-story .story-image img')).animationName==='none'")
            print('EDITORIAL COVER MOTION PASS',w,h,flush=True)
            ctx.close()
        for w in (320,390):
            ctx=browser.new_context(viewport={'width':w,'height':844},has_touch=True,is_mobile=True,reduced_motion='reduce')
            ctx.route('**/*.woff2*',lambda route:route.abort())
            p=ctx.new_page()
            p.goto(url+'beranda.html')
            record(p,'beranda.html',w,844,'font-fallback')
            summary=p.locator('.header-actions details > summary')
            summary.click()
            p.locator('.header-actions input[name=q]').fill('harta')
            p.locator('.header-actions .search-submit').click()
            p.wait_for_url('**/cari.html?q=harta')
            assert p.locator('#search-results').inner_text().strip()
            print('SEARCH PASS',w,flush=True)
            ctx.close()
        # Editorial layout contract: compact navigation, true cover-first order,
        # serif titles, no CSS ornaments, keyboard-accessible controls.
        for w,h in [(320,568),(390,667),(390,844),(1440,900)]:
            ctx=browser.new_context(viewport={'width':w,'height':h},has_touch=w<768,is_mobile=w<768,reduced_motion='reduce')
            p=ctx.new_page()
            for path in ['index.html','beranda.html',route]:
                p.goto(url+path)
                p.evaluate('document.fonts.ready')
                p.locator('img').evaluate_all("(imgs)=>imgs.forEach(i=>i.loading='eager')")
                p.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))")
                record(p,path,w,h,'editorial-layout')
                if path=='index.html':
                    assert p.locator('.landing-hero-actions a').count()==1
                    assert p.locator('.landing-brand').count()==0
                    assert p.locator('.nh-catalog-group').count()==3
                    assert p.locator('.nh-catalog-title').count()>=3
                    assert p.locator('.landing-submission-steps').count()==0
                    for entry in p.locator('.nh-catalog-title').all():
                        assert entry.get_attribute('href').startswith('artikel/')
                        assert entry.bounding_box()['width']>0
                    assert p.locator('.nh-colophon a[href^="mailto:"]').count()==1
                    assert p.locator('.nh-feature-title a').count()==1
                    assert p.locator('#bentuk').bounding_box()['y'] < p.locator('#sikap').bounding_box()['y']
                    assert p.locator('[data-butterfly-perch]').count()==1
                    assert p.locator('.scale-scene,.nh-manuscript-scene').count()==0
                    assert p.locator('.landing-hero-statement > span').count()==2
                    assert p.locator('.landing-hero-statement > em').inner_text()=='selesai.'
                    assert p.locator('.landing-hero-stage[data-nature-scene]').count()==1
                    assert p.locator('.nh-opening-image').count()==1
                    assert p.locator('.nh-opening-image').evaluate('e=>e.complete&&e.naturalWidth>0')
                    assert p.locator('.nh-opening-art').evaluate('e=>getComputedStyle(e).pointerEvents')=='none'
                    assert p.locator('.nh-opening-image').evaluate('e=>getComputedStyle(e).animationName')=='none'
                    # Finishing layers must not intercept links or introduce motion in reduced mode.
                    assert p.locator('.landing-hero-stage').evaluate("e=>['::before','::after'].every(s=>getComputedStyle(e,s).pointerEvents==='none')")
                    assert p.locator('.nh-index-cover').first.evaluate("e=>getComputedStyle(e).transitionDuration")=='0s'
                    assert p.locator('.nh-index-cover').first.evaluate("e=>getComputedStyle(e).transform")=='none'

                    assert p.locator('.nh-index-cover').count()>=3
                    assert p.locator('.nh-index-cover').evaluate_all('xs=>xs.every(e=>e.complete&&e.naturalWidth>0)')
                    assert p.locator('[data-theme-toggle]').count()==0
                    assert p.locator('.landing-primary').evaluate("e=>e.getAttribute('href')")=='beranda.html'
                    # Open editorial controls: no filled rectangle and no displaced CTA.
                    primary=p.locator('.landing-primary')
                    assert primary.evaluate("e=>getComputedStyle(e).backgroundColor")=='rgba(0, 0, 0, 0)'
                    assert primary.evaluate("e=>getComputedStyle(e).boxShadow")=='none'
                    assert primary.bounding_box()['height']>=44
                    assert abs(primary.bounding_box()['x']-p.locator('.landing-hero-caption').bounding_box()['x'])<=2
                    primary.click(trial=True)
                    assert p.locator('.nh-quote-art').evaluate("e=>getComputedStyle(e).borderTopWidth")=='0px'
                    assert p.locator('#sikap').evaluate("e=>getComputedStyle(e).color")=='rgb(235, 228, 223)'
                    assert p.locator('#sikap h2').evaluate("e=>getComputedStyle(e).color")=='rgb(236, 121, 107)'

                    if w==390 and h==844:
                        assert p.locator('.landing-primary').bounding_box()['y']+p.locator('.landing-primary').bounding_box()['height']<=h
                    continue
                header=p.locator('.site-header')
                if w<768:
                    assert header.bounding_box()['height']<=168,(w,header.bounding_box())
                    assert p.locator('.nh-nav-short').first.is_visible()
                    assert not p.locator('.nh-nav-full').first.is_visible()
                else:
                    assert p.locator('.nh-nav-full').first.is_visible()
                    assert not p.locator('.nh-nav-short').first.is_visible()
                assert p.locator('.publication-nav a').count()==5
                assert p.locator('.publication-nav a[aria-label="Telaah Fenomena"]').count()==1
                assert p.locator('.publication-nav a[aria-label="Bedah Putusan atau Norma"]').count()==1
                if path=='beranda.html':
                    if w<768:
                        assert p.locator('.lead-story .story-image').bounding_box()['y'] < p.locator('.lead-story .story-body').bounding_box()['y']
                        assert 'Source Serif 4' in p.locator('.lead-story h2').evaluate("e=>getComputedStyle(e).fontFamily")
                    assert p.locator('.home-position .read-link').evaluate("e=>getComputedStyle(e,'::after').content") in ('none','normal')
                else:
                    if w<768:
                        assert 'Source Serif 4' in p.locator('.article-header h1').evaluate("e=>getComputedStyle(e).fontFamily")
                    assert p.locator('.article-header').evaluate("e=>getComputedStyle(e,'::before').content") in ('none','normal')
                    content=p.locator('.article-content')
                    assert content.bounding_box()['width']<=692
                    assert content.evaluate("e=>parseFloat(getComputedStyle(e).lineHeight)/parseFloat(getComputedStyle(e).fontSize)")>=1.7
                    assert content.evaluate("e=>parseFloat(getComputedStyle(e).fontSize)")>=18
                    assert p.locator('.article-cover img').evaluate("e=>e.complete&&e.naturalWidth>0&&e.getBoundingClientRect().height>40")
                    assert p.locator('.argument-frame').evaluate("e=>getComputedStyle(e).backgroundColor")=='rgba(0, 0, 0, 0)'
                    toc=p.locator('.article-toc')
                    if toc.get_attribute('open') is None:
                        toc.locator('summary').click()
                    jump=toc.locator('a').first
                    destination=jump.get_attribute('href')
                    jump.click()
                    assert p.locator(destination).count()==1
                    marker=p.locator('.article-content sup a[href^="#rujukan-"]').first
                    ref=marker.get_attribute('href')
                    assert p.locator(ref).count()==1
                    marker.click()
                    note=p.locator('.nh-inline-source')
                    assert note.is_visible()
                    assert marker.get_attribute('aria-expanded')=='true'
                    assert note.locator('.nh-inline-source-title').inner_text().strip()==p.locator(ref+' > a').first.inner_text().strip()
                    assert note.locator('.nh-inline-source-full').get_attribute('href')==ref
                    assert p.locator('.nh-inline-source').count()==1
                    assert p.locator(ref).count()==1
                    note.locator('button').press('Escape')
                    assert not note.is_visible()
                    assert marker.evaluate('e=>document.activeElement===e')
                    marker.click()
                    note.locator('.nh-inline-source-full').click()
                    assert p.evaluate('location.hash')==ref
                    assert not note.is_visible()
                    back=p.locator(ref+' .reference-return').first
                    if back.count():
                        back.click()
                    p.evaluate('window.scrollTo(0,0)')

                if w<768:
                    for link in p.locator('.publication-nav a').all():
                        link.focus()
                        assert link.evaluate("e=>document.activeElement===e")
                        assert link.bounding_box()['height']>=44
                    p.locator('.header-actions details > summary').focus()
                    p.keyboard.press('Enter')
                    assert p.locator('.header-actions details').get_attribute('open') is not None
                    p.keyboard.press('Enter')
                    assert p.locator('.header-actions details').get_attribute('open') is None
                assert p.locator('html').get_attribute('data-surface')==('journal' if path==route else 'public')
                assert p.locator('[data-theme-toggle]').count()==0
                # Measure actual palette contrast for text, muted text and action text.
                ratios=p.evaluate("""()=>{const s=getComputedStyle(document.documentElement),lum=c=>{let a=c.trim().replace(/^#/,'');if(a.length===3)a=[...a].map(x=>x+x).join('');if(!/^[0-9a-f]{6}$/i.test(a))return null;return [0,2,4].map(i=>parseInt(a.slice(i,i+2),16)/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((v,x,i)=>v+x*[.2126,.7152,.0722][i],0)};const bg=lum(s.getPropertyValue('--bg'));return ['--text','--muted','--accent'].map(n=>{const a=lum(s.getPropertyValue(n));return a===null||bg===null?null:(Math.max(a,bg)+.05)/(Math.min(a,bg)+.05)})}""")
                assert all(x is not None and x>=4.5 for x in ratios),ratios
                print('EDITORIAL LAYOUT PASS',path,w,h,ratios,flush=True)
            ctx.close()
        # The gallery must use actual published images, not repeated fallback ornaments.
        for w,h in WIDTHS:
            ctx=browser.new_context(viewport={'width':w,'height':h},has_touch=w<768,is_mobile=w<768,reduced_motion='reduce')
            p=ctx.new_page()
            for path,selector,count in [('index.html','.nh-quote-image',1),('beranda.html','.nh-rail-art',2)]:
                p.goto(url+path)
                p.evaluate('document.fonts.ready')
                p.locator(selector).evaluate_all("(xs)=>xs.forEach(x=>x.loading='eager')")
                assert p.locator(selector).count()==count
                p.wait_for_function("(s)=>[...document.querySelectorAll(s)].every(x=>x.complete&&x.naturalWidth>0)",arg=selector)
                assert p.locator(selector).evaluate_all("xs=>xs.every(x=>x.getAttribute('src').includes('preview/covers/')&&x.alt==='')")
                for theme in ('dark',):
                    assert p.locator('html').get_attribute('data-theme') == theme
                    p.locator(selector).first.scroll_into_view_if_needed()
                    record(p,path,w,h,'gallery-'+theme)
                    shot(p,'gallery-'+path+'-'+str(w)+'-'+theme+'.png')
                if path=='beranda.html':
                    assert p.locator('.nh-mobile-quote').is_visible()
                    assert p.locator('.rail-note').count()==0
            ctx.close()
        # Regressions: fixed outer body dimensions through real scroll and forced fallback.
        # Wing transforms are deliberately excluded: flapping is part of the original art.
        for w,h in ((320,800),(390,844),(1440,900),(844,390)):
            ctx=browser.new_context(viewport={'width':w,'height':h},has_touch=w<1024,is_mobile=w<1024,reduced_motion='no-preference')
            p=ctx.new_page()
            p.goto(url+'index.html')
            p.evaluate("localStorage.setItem('nalar-hakim-theme','light')")
            p.reload()
            butterfly=p.locator('.nature-butterfly')
            butterfly.wait_for(state='attached')
            first=butterfly.evaluate("e=>e.style.transform")
            p.wait_for_timeout(350)
            assert first!=butterfly.evaluate("e=>e.style.transform")
            p.wait_for_function("document.querySelector('.nature-butterfly')?.dataset.flight==='rest'",timeout=15000)
            assert butterfly.get_attribute('data-perch-kind') in ('manuscript','letter','margin')
            assert p.locator('.nature-pause').count()==0
            def dimensions(selector):
                return p.locator(selector).evaluate_all("xs=>xs.map(x=>[getComputedStyle(x).width,getComputedStyle(x).height,x.style.getPropertyValue('--visitor-size')])")
            def fixed_size_probe(selector):
                before=dimensions(selector)
                assert before
                for ratio in (0,.17,.39,.58,.8,1,.58,.17,0):
                    p.evaluate("(f)=>window.scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*f)",ratio)
                    p.wait_for_timeout(110)
                    assert dimensions(selector)==before, (w,selector,ratio,before,dimensions(selector))
                # Force the exact historic bug path, where all heading and SVG perches are unavailable.
                probe_style=p.add_style_tag(content="#landing-title,#landing-manifest-title,#landing-channels-title,#landing-invitation-title,.landing-footer-brand,[data-butterfly-perch]{display:none!important}")
                p.evaluate("window.dispatchEvent(new Event('resize'))")
                p.wait_for_function("(s)=>[...document.querySelectorAll(s)].every(x=>x.dataset.perchKind==='margin')",arg=selector)
                assert dimensions(selector)==before, (w,selector,'fallback',before,dimensions(selector))
                probe_style.evaluate("e=>e.remove()")
                p.evaluate("window.dispatchEvent(new Event('resize'))")
                p.wait_for_timeout(150)
                assert dimensions(selector)==before
                print('COMPANION SIZE PASS',w,h,selector,before,flush=True)
            fixed_size_probe('.nature-butterfly')
            assert p.locator('[data-theme-toggle]').count()==0
            assert p.locator('.nature-firefly').count()==0
            p.emulate_media(reduced_motion='reduce')
            p.wait_for_function("!document.querySelector('.nature-companions')")
            p.emulate_media(reduced_motion='no-preference')
            p.wait_for_function("document.querySelectorAll('.nature-butterfly').length===1")
            p.goto(url+route)
            p.wait_for_function("document.querySelectorAll('.nature-butterfly').length===1")
            assert p.locator('html').get_attribute('data-theme')=='light'
            assert p.locator('.nature-firefly').count()==0
            before=dimensions('.nature-butterfly')
            for ratio in (0,.2,.6,1,.3,0):
                p.evaluate('(f)=>window.scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*f)',ratio)
                p.wait_for_timeout(110)
                assert dimensions('.nature-butterfly')==before
            p.emulate_media(reduced_motion='reduce')
            p.wait_for_function("!document.querySelector('.nature-companions')")
            p.goto(url+'beranda.html')
            assert p.locator('.nature-companions').count()==0
            ctx.close()
        # 200% text-size stress test (explicit computed font scaling, not browser zoom).
        for w in (320,390):
            ctx=browser.new_context(viewport={'width':w,'height':844},has_touch=True,is_mobile=True,reduced_motion='reduce')
            p=ctx.new_page()
            for path in PAGES:
                p.goto(url+path)
                p.evaluate('document.fonts.ready')
                p.evaluate("""()=>{const nodes=[...document.querySelectorAll('main h1,main h2,main h3,main p,nav a,header a,header button,header summary,footer a,main button,main input,main li,main dt,main dd')];const sizes=nodes.map(e=>parseFloat(getComputedStyle(e).fontSize));nodes.forEach((e,i)=>{e.style.setProperty('font-size',sizes[i]*2+'px','important');e.style.setProperty('overflow-wrap','anywhere','important')})}""")
                record(p,path,w,844,'text-200')
                if path in ('index.html','beranda.html',route):
                    shot(p,'text-200-'+path.replace('/','-')+'-'+str(w)+'.png')
            ctx.close()
        # Landing-only design evidence in fixed Black Coral, at all seven target widths.
        for w,h in WIDTHS:
            ctx=browser.new_context(viewport={'width':w,'height':h},has_touch=w<768,is_mobile=w<768,reduced_motion='reduce')
            p=ctx.new_page()
            p.goto(url+'index.html')
            p.evaluate('document.fonts.ready')
            for theme in ('dark',):
                assert p.locator('html').get_attribute('data-theme') == theme
                p.evaluate('window.scrollTo(0,0)')
                record(p,'index.html',w,h,'manuscript-'+theme)
                shot(p,'manuscript-'+str(w)+'x'+str(h)+'-'+theme+'.png')
                if w in (320,390,1440):
                    data=base64.b64encode(p.screenshot(type='jpeg',quality=62,animations='disabled')).decode()
                    label='manuscript-'+str(w)+'-'+theme
                    for i in range(0,len(data),8000): print('VISUAL '+label+' '+str(i//8000)+' '+data[i:i+8000],flush=True)
            if w in (320,390,1440):
                for section_name,selector in [('feature','.quote-portal'),('catalog','#bentuk'),('stance','#sikap'),('colophon','#kirim'),('closing','.landing-footer')]:
                    p.locator(selector).evaluate("e=>e.scrollIntoView({block:'start',behavior:'instant'})")
                    p.locator('img').evaluate_all("(imgs)=>imgs.forEach(i=>i.loading='eager')")
                    p.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))")
                    data=base64.b64encode(p.screenshot(type='jpeg',quality=48,animations='disabled')).decode()
                    label='finish-'+section_name+'-'+str(w)
                    for i in range(0,len(data),8000): print('VISUAL '+label+' '+str(i//8000)+' '+data[i:i+8000],flush=True)
                p.evaluate('window.scrollTo(0,0)')
            # Fallback serif must retain the same usable page, even with the webfont unavailable.
            style=p.add_style_tag(content=".nh-landing{--reading-font:Georgia,serif!important}")
            record(p,'index.html',w,h,'manuscript-fallback')
            style.evaluate("e=>e.remove()")
            ctx.close()
        # Both historical citation formats must work, including no-JS fallback.
        for article_route in [x for x in PAGES if x.startswith('artikel/')]:
            ctx=browser.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,reduced_motion='reduce')
            p=ctx.new_page()
            p.goto(url+article_route)
            mark=p.locator('.article-content sup a[href^="#rujukan-"]').first
            target=mark.get_attribute('href')
            mark.click()
            assert p.locator('.nh-inline-source').is_visible()
            assert p.locator('.nh-inline-source-title').get_attribute('href')==p.locator(target+' > a').first.evaluate('e=>e.href')
            p.locator('.nh-inline-source button').click()
            assert not p.locator('.nh-inline-source').is_visible()
            heading=p.locator('.article-content > h2[id^="bagian-"]').first
            heading.evaluate("e=>e.scrollIntoView({block:'start',behavior:'instant'})")
            p.wait_for_function("document.querySelector('.article-toc a[aria-current=location]')?.getAttribute('href') === '#'+document.querySelector('.article-content > h2[id^=bagian-]').id")
            record(p,article_route,390,844,'living-journal')
            ctx.close()
            ctx=browser.new_context(viewport={'width':320,'height':800},java_script_enabled=False)
            p=ctx.new_page()
            p.goto(url+article_route)
            mark=p.locator('.article-content sup a[href^="#rujukan-"]').first
            target=mark.get_attribute('href')
            mark.click()
            assert p.evaluate('location.hash')==target
            assert p.locator(target).count()==1 and p.locator('.nh-inline-source').count()==0
            ctx.close()
        # Reading-only evidence at the exact revision, including the lower manuscript.
        for w,h in [(320,800),(390,844),(1440,900)]:
            ctx=browser.new_context(viewport={'width':w,'height':h},has_touch=w<768,is_mobile=w<768,reduced_motion='reduce')
            p=ctx.new_page()
            p.goto(url+route)
            p.evaluate('document.fonts.ready')
            p.locator('img').evaluate_all("(imgs)=>imgs.forEach(i=>i.loading='eager')")
            p.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))")
            for label,selector in [('opening','.article-header'),('thesis','.argument-frame'),('prose','.article-content > p'),('references','.article-references')]:
                p.locator(selector).first.evaluate("e=>e.scrollIntoView({block:'start',behavior:'instant'})")
                data=base64.b64encode(p.screenshot(type='jpeg',quality=54,animations='disabled')).decode()
                for i in range(0,len(data),8000): print('VISUAL journal-'+label+'-'+str(w)+' '+str(i//8000)+' '+data[i:i+8000],flush=True)
            ctx.close()
        # Compact rendered evidence in the job log for visual inspection, in addition to PNG artifacts.
        ctx=browser.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,reduced_motion='reduce')
        p=ctx.new_page()
        for label,path in [('landing','index.html'),('reading-room','beranda.html'),('article',route)]:
            p.goto(url+path)
            p.evaluate('document.fonts.ready')
            p.locator('img').evaluate_all("(imgs)=>imgs.forEach(i=>i.loading='eager')")
            p.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))")
            data=base64.b64encode(p.screenshot(type='jpeg',quality=55,animations='disabled')).decode()
            for i in range(0,len(data),8000): print('VISUAL '+label+' '+str(i//8000)+' '+data[i:i+8000],flush=True)
        ctx.close()
        browser.close()
    server.shutdown()
(OUT/'geometry.json').write_text(json.dumps({'rows':rows,'flags':errors,'manualVisualReview':'required'},ensure_ascii=False,indent=2))
print('SUMMARY',len(rows),'states;',len(errors),'geometry flags; visual review required',flush=True)
if errors: raise SystemExit(1)
