"""Check the single-entry option under mobile and desktop layouts without exposing private data."""
from pathlib import Path
from zipfile import ZipFile
import sys
from playwright.sync_api import sync_playwright
with ZipFile(sys.argv[1]) as z: app=z.read('release/expert.html')
origin="https://offline.invalid/release/expert.html"
errors=[]
def intercept(r):
    if r.request.url==origin and r.request.resource_type=='document':
        return r.fulfill(body=app,content_type='text/html; charset=utf-8')
    errors.append('request')
    r.abort()
def size():
    assert p.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
def pic(label,obj):
    if len(sys.argv)>2:
        p.mouse.move(0,0)
        assert p.locator('#phrase,#child-key').count()==0
        obj.screenshot(path=str(Path(sys.argv[2])/(label+'.png')))
def begin(theme,width):
    p.goto(origin)
    p.set_viewport_size(dict(width=width,height=900))
    p.select_option('#theme',theme)
    p.click('#create')
    if p.locator('#agree').count():
        p.check('#agree')
        p.click('#enter')
    p.select_option('#method','physical')
    p.select_option('#length','128')
    p.check('#empty')
    p.check('#review')
    p.click('#begin')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
    ctx=b.new_context(offline=True,service_workers='block',accept_downloads=False,reduced_motion='reduce')
    ctx.route('**/*',intercept)
    p=ctx.new_page()
    p.set_default_timeout(6500)
    p.on('pageerror',lambda e:errors.append(e.name))
    for theme,width in [('dark',1280),('classic',320),('light',390),('contrast',820)]:
        begin(theme,width)
        print('checking',theme,width,flush=True)
        value=int.from_bytes(bytes(range(16)),'big')
        example=''
        for _ in range(55):
            value,k=divmod(value,6)
            example=str(k+1)+example
        p.fill('#first',example)
        p.click('#review-first')
        assert p.is_visible('#single-caution') and not p.is_visible('#generate')
        size()
        pic('Dice-'+theme,p.locator('#single-caution'))
        p.click('#generate-first')
        p.wait_for_selector('#single-result')
        assert p.locator('.roll-value,#first,#second,#phrase').count()==0
        assert p.is_visible('#reveal')
        size()
        pic('Result-'+theme,p.locator('#single-result'))
        p.click('#clear')
        assert p.locator('#single-result,#single-caution,#generate-first').count()==0
    assert not errors, errors
    ctx.close()
    b.close()
print('PASS four responsive layouts, review to single entry, warning and clear')
