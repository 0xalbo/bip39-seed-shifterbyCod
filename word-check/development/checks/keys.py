"""Offline B4 Expert per-address inspector tests. Only the public BIP39 zero example.
Usage: python -B check.py path/to/B4.zip
Requires embit, Playwright, Chromium, and Python with OpenSSL KECCAK-256.
No keys, addresses, screenshots, browser traces, downloads or live wallet data are logged.
"""
from pathlib import Path
from zipfile import ZipFile
from urllib.parse import urlsplit
from hashlib import sha256, new
from hmac import compare_digest
import json, re, sys, time, shutil
from embit import bip32, bip39, script
from playwright.sync_api import sync_playwright

SOURCE = Path(sys.argv[1])
ORIGIN = "https://example.invalid/"
WORDS = "abandon " * 11 + "about"
BTC = "m/84'/0'/0'/0/"
ETH = "m/44'/60'/0'/0/"
ITEMS = []
STAGE = "archive validation"
ERR = []

def check(flag, step):
    if not flag:
        raise AssertionError(step)
    ITEMS.append(step)

def hash256(data):
    return sha256(data).hexdigest()

def address_and_key(path):
    # Known public example only. Compare derived values in memory, never in assertion output.
    node = bip32.HDKey.from_seed(bip39.mnemonic_to_seed(WORDS)).derive(path)
    public = node.get_public_key()
    if path.startswith(BTC):
        return script.p2wpkh(public).address(), node.key.wif()
    public.compressed = False
    uncompressed = public.sec()
    lower = new("keccak-256", uncompressed[1:]).hexdigest()[-40:]
    casing = new("keccak-256", lower.encode("ascii")).hexdigest()
    address = "0x" + "".join(c.upper() if int(n,16)>=8 else c for c,n in zip(lower,casing))
    return address, "0x" + node.key.secret.hex()

def load():
    with ZipFile(SOURCE) as archive:
        names = set(archive.namelist())
        manifest = {}
        for line in archive.read('SHA256SUMS').decode().splitlines():
            digest,name = line.split("  ",1)
            manifest[name] = digest
        check(len(names)==len(archive.namelist()) and names==set(manifest)|{"SHA256SUMS"}
              and all(hash256(archive.read(k))==v for k,v in manifest.items()),"archive manifest")
        return {n:archive.read(n) for n in ("release/expert.html","release/workbench.html","release/watch-only.html")}

def exercise(p):
    global STAGE
    display = p.locator("#child-key")
    actions = p.locator(".restore-key")
    rows = p.locator(".address")
    modal = p.locator("#qr-modal[open]")
    summary = p.locator("[data-reference-state]")
    def visit(tool='expert'):
        p.goto(ORIGIN+"release/"+tool+".html?theme=classic")
        p.wait_for_selector('#theme')
    def restore(target='evm',count='10',tool='expert'):
        visit(tool)
        p.click("#restore")
        p.fill("#words", WORDS)
        p.check("#empty")
        p.select_option("#script",target)
        p.select_option("#count",count)
    def derive():
        p.click("#derive")
        rows.first.wait_for(state="visible")
    def no_private(label):
        check(not actions.count() and not display.count() and
              not p.get_by_role("button",name=re.compile("private key",re.I)).count(),label)
    def show(index,base,tag):
        global STAGE
        STAGE = tag
        path=base+str(index)
        expected, value = address_and_key(path)
        row=rows.nth(index)
        check(row.locator(":scope > code").first.inner_text()==path and
              row.locator(":scope > strong").first.inner_text()==expected,tag+" address and path")
        action=row.locator(".restore-key")
        check(action.count()==1 and action.is_visible() and
              path in (action.get_attribute("aria-label") or ""),tag+" accessible path")
        action.focus()
        p.keyboard.press("Enter")
        modal.wait_for()
        check(not display.count() and not p.is_checked("#consentKey")
              and p.is_disabled("#revealKey"),tag+" consent required")
        codes=modal.locator("code").all_text_contents()
        check(path in codes and expected in codes and len(codes)==2,tag+" confirmation matches row")
        p.check("#consentKey")
        p.click("#revealKey")
        display.wait_for()
        check(display.count()==1 and compare_digest(display.inner_text(), value),tag+" exact one child")
        check(not modal.locator("a,canvas,img,textarea,input").count()
              and not modal.get_by_role('button',name=re.compile('copy|export|save|QR',re.I)).count(),tag+" no copy or export")
        check(p.evaluate("document.documentElement.scrollWidth<=window.innerWidth && document.querySelector('#qr-modal').scrollWidth<=document.querySelector('#qr-modal').clientWidth+1"),tag+" dialog fits viewport")
        return display.element_handle()
    def removed(handle,tag):
        modal.wait_for(state="detached")
        check(not display.count() and handle.evaluate("e=>!e.isConnected&&!e.textContent"),tag+" erased DOM content")
        handle.dispose()

    STAGE = "reference method"
    check(address_and_key(ETH+"0")[0]=="0x9858EfFD232B4033E47d90003D41EC34EcaEda94","EVM test vector")
    check(address_and_key(BTC+"0")[0]=="bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu","BIP84 test vector")
    STAGE = "EVM ten addresses"
    restore()
    derive()
    check(rows.count()==10 and actions.count()==10 and not display.count(),"ten per-row actions, none revealed")
    check(len(set(actions.evaluate_all("a => a.map(b=>b.getAttribute('aria-label'))")))==10,"ten unique labels")
    h=show(4,ETH,"EVM fifth")
    modal.get_by_role("button",name="Hide key",exact=True).click()
    removed(h,"Hide key")
    h=show(1,ETH,"EVM second")
    p.keyboard.press("Escape")
    removed(h,"Escape")
    h=show(9,ETH,"EVM tenth")
    modal.get_by_role("button",name="Close",exact=True).click()
    removed(h,"Close")
    for event,index in [("blur",3),("beforeprint",8)]:
        h=show(index,ETH,"EVM "+event)
        p.evaluate("name => window.dispatchEvent(new Event(name))",event)
        removed(h,event)
    STAGE = "stale actions"
    previous=actions.first.element_handle()
    p.fill("#account","1")
    check(not rows.count() and not actions.count(),"input edits clear results")
    previous.evaluate("el=>el.click()")
    check(not modal.count() and not display.count(),"detached button inert")
    previous.dispose()
    STAGE = "reference failures"
    restore(count='2')
    p.select_option("#source","trusted")
    first=address_and_key(ETH+"0")[0]
    second=address_and_key(ETH+"1")[0]
    p.fill("#reference",first)
    p.fill("#reference2",first)
    derive()
    check(summary.get_attribute("data-reference-state")=="mismatch","mismatch guard")
    no_private("mismatch blocks inspector")
    p.fill("#reference2","")
    derive()
    check(summary.get_attribute("data-reference-state")=="pending","pending after failed pair")
    no_private("pending blocks inspector")
    p.fill("#reference2",second)
    derive()
    check(summary.get_attribute("data-reference-state")=="matched" and actions.count()==2,"exact match restores actions")
    p.fill("#reference",first.lower())
    derive()
    no_private("noncanonical EVM reference blocks inspector")
    p.fill("#reference",first.replace("EfFD","efFD"))
    derive()
    check(summary.get_attribute("data-reference-state")=="checksum","bad checksum guard")
    no_private("bad checksum blocks inspector")
    STAGE = "custom path"
    restore(count='2')
    p.locator("details:has(#custom)>summary").click()
    p.fill("#custom",ETH+"0")
    derive()
    no_private("custom path excluded")
    STAGE="xpub"
    for tool in ["watch-only","expert"]:
        visit(tool)
        if tool=='expert':
            p.click("#explore")
        p.get_by_role("button",name="Load public BIP84 example").click()
        derive()
        no_private(tool+" public xpub excluded")
    STAGE="Workbench"
    restore(count='2',tool="workbench")
    derive()
    no_private("Workbench excluded")
    STAGE="BTC narrow screen"
    p.set_viewport_size({"width":360,"height":810})
    restore(target="84",count="2")
    derive()
    h=show(1,BTC,"BTC second")
    modal.get_by_role("button",name="Hide now",exact=True).click()
    removed(h,"Hide now")
    check(p.get_by_role("dialog",name="Screen hidden").is_visible(),"session shield shown")
    p.set_viewport_size({"width":1280,"height":850})
    STAGE="automatic timeout"
    restore(count="2")
    derive()
    h=show(0,ETH,"EVM timeout")
    STAGE="20-second timeout"
    t=time.monotonic()
    modal.wait_for(state="detached",timeout=23500)
    elapsed=time.monotonic()-t
    check(18<=elapsed<=23.5,"20-second reveal window")
    removed(h,"Automatic timeout")
    check(not p.context.cookies() and p.evaluate("!localStorage.length && !sessionStorage.length"),"no browser storage")
    check(not ERR,"no page errors, remote requests, sockets, downloads or popups")

def main():
    global STAGE
    pages=load()
    def route(r):
        req=r.request
        path=urlsplit(req.url).path.lstrip("/")
        if req.method=="GET" and req.resource_type=="document" and req.url.startswith(ORIGIN) and path in pages:
            return r.fulfill(content_type="text/html; charset=utf-8",body=pages[path])
        ERR.append("unexpected request")
        r.abort()
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which("chromium"),headless=True)
        ctx=b.new_context(offline=True,service_workers="block",accept_downloads=False,reduced_motion="reduce")
        ctx.route("**/*",route)
        ctx.set_default_timeout(6000)
        p=ctx.new_page()
        for ev in ["pageerror","websocket","popup","download"]:
            p.on(ev,lambda *args:ERR.append("unexpected event"))
        p.on("console",lambda ev:ERR.append("console error") if ev.type=="error" else None)
        try:
            exercise(p)
        finally:
            ctx.close()
            b.close()
    print(json.dumps({"zip_sha256":hash256(SOURCE.read_bytes()),"checks":len(ITEMS),"passed":ITEMS},indent=2))
if __name__=='__main__':
    try:
        main()
    except Exception as e:
        desc=e.args[0] if isinstance(e,AssertionError) and e.args else e.__class__.__name__
        tb=e.__traceback__
        while tb and tb.tb_next and tb.tb_next.tb_frame.f_code.co_filename == __file__: tb=tb.tb_next
        print("FAIL", STAGE,desc,"line",tb.tb_lineno if tb else 0,"passed",len(ITEMS),file=sys.stderr)
        raise SystemExit(1) from None
