"""Render only disposable, masked, practice data and never reveal a phrase."""
import sys
from pathlib import Path
from zipfile import ZipFile
from playwright.sync_api import sync_playwright
with ZipFile(sys.argv[1]) as z: app=z.read('release/expert.html')
origin="https://offline.invalid/release/expert.html"
errors=[]
def intercept(r):
    if r.request.url==origin and r.request.resource_type=='document':
        return r.fulfill(body=app,content_type='text/html; charset=utf-8')
    errors.append('request')
    r.abort()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
    ctx=b.new_context(offline=True,service_workers='block',accept_downloads=False,reduced_motion='reduce')
    ctx.route('**/*',intercept)
    p=ctx.new_page()
    p.set_default_timeout(5200)
    p.on('pageerror',lambda e:errors.append(e.name))
    n=0
    for op in ['restore','create']:
        p.goto(origin)
        p.click('#'+op)
        if p.locator('#agree').count():
            p.check('#agree')
            p.click('#enter')
        if op=='restore':
            p.select_option('#inputMode','dice')
            p.select_option('#dice-source','ian')
            p.select_option('#dice-length','128')
        else:
            p.select_option('#method','ian')
            p.select_option('#length','128')
        p.fill('#dice-faces','123456'*8+'13')
        p.mouse.move(0,0)
        for theme in ['dark','classic','light','contrast']:
            p.select_option('#theme',theme)
            for width in [320,375,390,620,825,920,974,1024,1100,1280,1440]:
                p.set_viewport_size(dict(width=width,height=900))
                assert p.input_value('#dice-faces') and p.locator('#dice-faces').get_attribute('type')=='password'
                assert p.is_visible('#dice-warning')
                assert p.evaluate("document.documentElement.scrollWidth<=window.innerWidth"),(width,op,theme)
                assert p.evaluate("()=>[...document.querySelectorAll('.dice-replay button,.dice-replay input,.dice-replay select')].every(e=>e.clientWidth>20 && e.getBoundingClientRect().right<=window.innerWidth)"),(width,op,theme)
                if len(sys.argv)>2 and theme in ('dark','classic') and width in (320,1280):
                    p.locator('.card:has(#dice-faces)').screenshot(path=str(Path(sys.argv[2])/f'{op}-{width}-{theme}.png'))
                n+=1
    assert not errors
    ctx.close()
    b.close()
    print(n,'layouts passed')
