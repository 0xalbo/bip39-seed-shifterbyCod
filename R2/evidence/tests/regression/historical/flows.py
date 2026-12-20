"""Offline restoration and creation checks with public data and the actual ZIPs."""
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from os import environ
from zipfile import ZipFile
from embit import bip39
import sys, json
root = Path(__file__).resolve().parent
packages = Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'packages'
origin = 'https://offline.invalid/'
words = 'abandon '*11 + 'about'
btc = ['bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu','bc1qnjg0jd8228aq7egyzacy8cys3knf9xvrerkf9g']
evm = '0x9858EfFD232B4033E47d90003D41EC34EcaEda94'
results = []
pages = {}
errors = []
def intercept(route):
    req=route.request
    key=urlsplit(req.url).path.lstrip('/')
    if req.url.startswith(origin) and key in pages and req.method=='GET' and req.resource_type=='document':
        return route.fulfill(body=pages[key],content_type='text/html; charset=utf-8')
    errors.append('unexpected request')
    route.abort()
def change(theme):
    p.select_option('#theme',theme)
    assert p.evaluate('document.documentElement.dataset.theme')==theme
    assert p.input_value('#theme')==theme
def open_tool(tool, theme):
    p.goto(origin+'release/'+tool+'.html?theme='+theme)
    assert p.input_value('#theme')==theme
def recover(ed, tool, chain):
    open_tool(tool,'classic')
    p.click('#restore')
    assert p.input_value('#inputMode')=='words'
    assert p.locator('#inputMode option').evaluate_all('opts=>opts.map(option=>option.value)')==['words','hex','binary']+(['dice'] if ed=='B4' and tool=='expert' else [])
    p.fill('#words',words)
    p.check('#empty')
    if chain=='eth':p.select_option('#script','evm')
    change('dark')
    assert p.input_value('#words')==words and p.is_checked('#empty')
    p.click('#derive')
    p.wait_for_selector('.address > strong')
    matches=p.locator('.address > strong').all_inner_texts()
    if chain=='btc':assert matches==btc
    else: assert matches[0].lower()==evm.lower()
    change('light')
    assert p.locator('.address > strong').all_inner_texts()==matches
    assert not p.locator('#phrase').count()
    p.click('#reveal')
    assert p.inner_text('#phrase')==words
    p.click('#clear')
    assert p.locator('#phrase').count()==0
    results.append([ed,tool,'restore',chain])
def create(ed,tool,bits,n):
    open_tool(tool,'dark')
    p.click('#create')
    if p.locator('#agree').count():
        p.check('#agree')
        p.click('#enter')
    p.select_option('#length',str(bits))
    p.select_option('#method','physical')
    p.check('#empty')
    p.check('#review')
    p.click('#begin')
    assert (p.is_visible('#roll-count') and not p.locator('#rule-count').count()) if ed=='B4' and tool=='expert' else str(n) in p.inner_text('h1')
    # Standard BIP39 incremental-byte test inputs, converted to fixed-length base six.
    expected = bytes(range(bits//8))
    value=int.from_bytes(expected,'big')
    rolls=''
    for _ in range(n):
        value,unit=divmod(value,6)
        rolls=str(unit+1)+rolls
    assert not value
    p.fill('#first',rolls[:50])
    assert p.is_disabled('#generate') and not p.locator('#phrase').count()
    change('classic')
    assert p.input_value('#first')==rolls[:50] and not p.input_value('#second')
    p.fill('#first',rolls)
    assert p.is_disabled('#generate')
    p.fill('#second',rolls)
    assert p.is_enabled('#generate')
    change('contrast')
    assert p.is_enabled('#generate') and p.input_value('#second')==rolls
    p.click('#generate')
    assert not p.locator('#phrase').count()
    p.click('#reveal')
    assert p.inner_text('#phrase')==bip39.mnemonic_from_bytes(expected)
    p.click('#clear')
    assert not p.locator('#phrase').count()
    results.append([ed,tool,'physical dice',bits,n])
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=environ.get("AUDIT_CHROMIUM"),headless=True)
    for ed,name in [('B3','Lite'),('B2','Classic'),('B4','Pro')]:
        with ZipFile(packages/ed/(name+'.zip')) as z:
            pages={f:z.read(f) for f in z.namelist() if f.endswith('.html')}
        ctx=b.new_context(offline=True,service_workers='block',accept_downloads=False,reduced_motion='reduce')
        ctx.route('**/*',intercept)
        p=ctx.new_page()
        p.set_default_timeout(20000)
        p.on('pageerror',lambda e:errors.append('page error'))
        p.on('console',lambda e:errors.append('console error') if e.type=='error' else None)
        p.on('popup',lambda _:errors.append('popup'))
        p.on('websocket',lambda _:errors.append('socket'))
        for tool in ['expert','workbench']:
            for chain in ['btc','eth']:
                print(ed,tool,chain,flush=True,file=sys.stderr)
                recover(ed,tool,chain)
            for bits,n in [(128,55),(256,105)]:
                print(ed,tool,n,flush=True,file=sys.stderr)
                create(ed,tool,bits,n)
        assert not ctx.cookies() and p.evaluate('!localStorage.length && !sessionStorage.length')
        ctx.close()
    b.close()
assert not errors,errors
assert len(results)==24
print(json.dumps(results,indent=2))
