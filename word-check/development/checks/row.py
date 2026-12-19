"""Verify nonzero offset, public details, invalidation, and row selection on the packaged B4 Expert."""
import sys
from pathlib import Path
from zipfile import ZipFile
from playwright.sync_api import sync_playwright
from embit import bip32,bip39,script
from hmac import compare_digest
import json
here=Path(__file__).resolve().parent
name=Path(sys.argv[1])
with ZipFile(name) as z:
    content=z.read('release/expert.html')
origin="https://offline.invalid/"
errors=[]
def intercept(r):
    if r.request.url==origin+'release/expert.html?theme=dark' and r.request.resource_type=='document':
        return r.fulfill(body=content,content_type='text/html; charset=utf-8')
    errors.append('request')
    r.abort()
def status():
    assert p.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    assert not p.locator('#child-key').count()
def shoot(label,locator):
    if len(sys.argv)>2:
        status()
        p.mouse.move(0,0)
        locator.screenshot(path=str(Path(sys.argv[2])/(label+'.png')))
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/usr/bin/chromium",headless=True)
    ctx=b.new_context(offline=True,service_workers='block',accept_downloads=False,reduced_motion='reduce',viewport={'width':1430,'height':980})
    ctx.route('**/*',intercept)
    p=ctx.new_page()
    p.set_default_timeout(7000)
    p.on('pageerror',lambda e:errors.append('exception'))
    p.goto(origin+'release/expert.html?theme=dark')
    p.click('#restore')
    example='abandon '*11+'about'
    p.fill('#words',example)
    p.check('#empty')
    p.select_option('#script','evm')
    p.select_option('#count','2')
    p.click('#derive')
    cards=p.locator('.address')
    cards.first.wait_for()
    assert p.locator('#derive + div .restore-key').count()==2
    shoot('Address',cards.first)
    cards.first.locator('summary').click()
    status()
    assert cards.first.locator('details code').is_visible()
    cards.first.locator('summary').click()
    cards.first.locator('.restore-key').click()
    assert p.is_disabled('#revealKey')
    shoot('Confirmation',p.locator('#qr-modal'))
    p.keyboard.press('Escape')
    p.set_viewport_size({'width':320,'height':810})
    p.select_option('#theme','classic')
    status()
    shoot('Address-mobile',cards.first)
    p.fill('#index','7')
    assert not cards.count()
    p.select_option('#script','84')
    p.uncheck('#empty')
    p.fill('#pass','TREZOR')
    p.click('#derive')
    target=cards.nth(1)
    target.wait_for()
    path="m/84'/0'/0'/0/8"
    node=bip32.HDKey.from_seed(bip39.mnemonic_to_seed(example,password="TREZOR")).derive(path)
    assert target.locator(':scope>code').inner_text()==path
    assert target.locator(':scope>strong').inner_text()==script.p2wpkh(node.get_public_key()).address()
    target.locator('.restore-key').click()
    status()
    p.check('#consentKey')
    p.click('#revealKey')
    key=p.locator('#child-key')
    key.wait_for()
    assert compare_digest(key.inner_text(),node.key.wif())
    assert p.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    p.evaluate("document.getElementById('words').dispatchEvent(new Event('input',{bubbles:true}))")
    status()
    assert not p.locator('dialog[open],.address,.restore-key').count()
    p.click('#derive')
    target.wait_for()
    target.locator(':scope>strong').evaluate('el=>el.textContent="invalid display"')
    target.locator('.restore-key').click()
    assert not p.locator('#qr-modal').count()
    assert 'changed' in p.locator('[role=alert]').last.inner_text()
    p.click('#clear')
    assert not p.locator('.restore-key,#child-key,#qr-modal').count()
    assert not errors
    ctx.close();b.close()
print('PASS public details, narrow layout, offset, nonempty passphrase, form invalidation, altered address and cleanup')
