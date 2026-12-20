"""Test the existing Expert deep link and replay without external network or any real clipboard."""
import hashlib,sys,shutil,os,json
from hmac import compare_digest
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZipFile
from playwright.sync_api import sync_playwright

with ZipFile(sys.argv[1]) as z: content=z.read('B4/release/expert.html')
origin='https://example.invalid/B4/release/expert.html'
# Public demonstration only. The expected fingerprint covers exactly 12
# lowercase English words separated by one space, without a trailing newline.
demo="123456"*8+"13"
expected="6c23e842db295920ce0ae6f4fc161be2c6c7cfb828b782e5d0c1e0dfca78d015"
errors=[]
def route(r):
    if r.request.url.split('?')[0]==origin and r.request.resource_type=='document':
        return r.fulfill(body=content,content_type='text/html; charset=utf-8')
    errors.append('unapproved route')
    r.abort()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('AUDIT_CHROMIUM'),headless=True)
    ctx=b.new_context(offline=True,service_workers='block',accept_downloads=False,reduced_motion='reduce')
    ctx.route('**/*',route)
    p=ctx.new_page()
    p.set_default_timeout(20000)
    p.on('pageerror',lambda e:errors.append('script error'))
    p.goto(origin+'?theme=dark#restore')
    p.select_option('#inputMode','dice')
    p.select_option('#dice-source','ian')
    assert p.input_value('#dice-length')=='128'
    p.fill('#dice-faces',demo)
    p.check('#empty')
    p.click('#derive')
    p.wait_for_selector('.address')
    assert not p.locator('#phrase').count()
    p.click('#reveal')
    assert compare_digest(hashlib.sha256(p.inner_text('#phrase').encode()).hexdigest(),expected)
    assert p.url==origin+'?theme=dark#restore'
    p.click('#clear')
    assert p.locator('#phrase,#dice-faces,#dice-warning').count()==0
    assert not errors
    ctx.close()
    b.close()
print(json.dumps(dict(checks=1,passed=['Deep link, 50-face public example, 12-word fingerprint, unchanged URL and clear'],expert_sha256=hashlib.sha256(content).hexdigest())))
