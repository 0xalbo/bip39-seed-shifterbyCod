"""Offline B4 Expert dice replay checks. Usage: python -B test.py B4.zip
Uses public fixtures only. Report labels and pass/fail, never entered values or outputs.
Requires embit, Playwright and Chromium. All pages come from the checked ZIP in memory.
"""
from hashlib import sha256
from hmac import compare_digest
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZipFile
import io, json, shutil, sys
from embit import bip39
from playwright.sync_api import sync_playwright

ORIGIN = "https://replay.invalid/"
BITS = (128, 160, 192, 224, 256)
# Public deterministic fixtures. The first digest starts with a zero byte.
LEADING = "66" + "123456" * 7 + "512111"
FIFTY = "615243" * 8 + "65"
FIFTY_FIVE = "524361" * 9 + "5"
HUNDRED = "654312" * 16 + "1662"
stage, passes, events = "start", [], []

def demand(ok, description):
    if not ok:
        raise AssertionError(description)

def run(label, case, *args):
    global stage
    stage = label
    case(*args)
    demand(not events, "unexpected browser activity")
    passes.append(label)

def digest(data):
    return sha256(data).hexdigest()

def fixture(text, bits):
    clean = text.translate(str.maketrans("", "", " \t\n\r"))
    demand(len(clean) > 0 and set(clean) <= set('123456') and bits in BITS, "invalid test data")
    # Decimal characters, with face 6 treated as 0. Leading characters remain.
    mapped = bytes(48 + int(ch) % 6 for ch in clean)
    raw = sha256(mapped).digest()[:bits // 8]
    return bip39.mnemonic_from_bytes(raw)

def preflight():
    demand(len(LEADING) == 50 and sha256(LEADING.replace("6","0").encode("ascii")).digest()[0] == 0,
           "fixture must preserve leading zero byte")
    demand(len(FIFTY) == 50 and len(FIFTY_FIVE) == 55 and len(HUNDRED) == 100, "fixture count")
    # Public test from iancoleman/bip39 tests/spec/tests.js lines 4037-4056,
    # de71c22328b24e0848bbe1bd12ac8974ca83b5b8. The normalized characters
    # are identical for the fixed-length test and the explicit dice selection.
    demand(fixture("1111",160) == "avocado valid quantum cross link predict excuse edit street able flame large galaxy ginger nuclear",
           "upstream leading-zero fixture")
    demand(fixture(LEADING,128) != bip39.mnemonic_from_bytes(sha256(LEADING.encode()).digest()[:16]),
           "literal face method must differ on this fixture")

def load(path):
    content = Path(path).read_bytes()
    with ZipFile(io.BytesIO(content)) as z:
        entries = z.namelist()
        demand(len(entries) == len(set(entries)) and z.testzip() is None, "bad ZIP")
        check = "".join(digest(z.read(n))+"  "+n+"\n" for n in sorted(entries) if n!="SHA256SUMS")
        demand(z.read("SHA256SUMS")==check.encode(), "SHA256SUMS mismatch")
        docs = {n:z.read(n) for n in entries if n.endswith(".html")}
        demand(all(b"dice-faces" not in v for n,v in docs.items() if n!="release/expert.html"),
               "unexpected feature outside B4 Expert")
        expert = docs["release/expert.html"]
        demand(b"Experimental Build 4" in expert and b"connect-src 'none'" in expert, "unexpected application")
    return digest(content), expert

def intercept(route):
    req = route.request
    parsed = urlsplit(req.url)
    if (req.url.startswith(ORIGIN) and parsed.path == "/release/expert.html" and
        req.resource_type == "document" and req.method == "GET" and parsed.query == ""):
        return route.fulfill(body=expert,content_type="text/html; charset=utf-8")
    events.append("unexpected request")
    route.abort()

def setup(bits, op="restore", source="ian", width=1220):
    p.set_viewport_size({"width":width, "height":850})
    p.goto(ORIGIN+"release/expert.html")
    p.click("#"+op)
    if p.locator("#agree").count():
        p.check("#agree")
        p.click("#enter")
    if op=="restore":
        demand(p.input_value("#inputMode")=="words", "restore default")
        p.select_option("#inputMode","dice")
        p.select_option("#dice-source",source)
        p.select_option("#dice-length",str(bits))
    else:
        p.select_option("#method","ian")
        p.select_option("#length",str(bits))
    p.check("#empty")
    demand(p.is_visible("#dice-faces"), "dice input hidden")
    demand(not p.locator("#phrase,#reveal,.address").count(),"unexpected initial result")

def result(expected):
    p.wait_for_selector("#reveal")
    demand(not p.locator("#phrase").count(),"words displayed without request")
    p.click("#reveal")
    demand(compare_digest(p.inner_text("#phrase"), expected), "reference comparison")

def clear():
    p.click("#clear")
    demand(not p.locator("#dice-faces,#phrase,.address,#reveal").count(),"clear left results")
    demand(not p.context.cookies() and p.evaluate("!localStorage.length && !sessionStorage.length"),
           "unexpected stored data")

def vector(text, bits, op="restore", width=1220):
    setup(bits, op, width=width)
    p.fill("#dice-faces",text)
    demand(p.is_visible("#dice-count"),"missing count")
    n = sum(ch in "123456" for ch in text)
    demand(p.inner_text("#dice-count").startswith(str(n)+" "), "roll count mismatch")
    expect_weak = sum(1 if ch in "45" else 2 for ch in text if ch in "123456") < bits
    demand(("weak" in p.inner_text("#dice-warning").lower()) == expect_weak,
           "raw entropy warning mismatch")
    demand(p.evaluate("document.documentElement.scrollWidth<=innerWidth"), "horizontal overflow")
    if op=="create":
        p.check("#review")
        p.click("#begin")
    else:
        p.click("#derive")
    result(fixture(text,bits))
    demand(p.is_visible("#dice-result") and "Ian Coleman" in p.inner_text("#dice-result"), "missing source in result")
    demand(("weak" in p.inner_text("#dice-result").lower()) == expect_weak, "warning lost on result")
    demand(p.evaluate("document.documentElement.scrollWidth<=innerWidth"), "result overflow")
    clear()

def native():
    setup(128,source="seed")
    p.fill("#dice-faces",FIFTY)
    if p.is_enabled("#derive"):
        p.click("#derive")
    demand(not p.locator(".address,#reveal").count(),"incomplete physical batch")
    p.fill("#dice-faces",FIFTY_FIVE)
    d=int("".join(str(int(ch)-1) for ch in FIFTY_FIVE),6)
    demand(d < (6**55 >> 128) << 128, "native fixture out of range")
    expected=bip39.mnemonic_from_bytes((d % (1<<128)).to_bytes(16,"big"))
    demand(expected != fixture(FIFTY_FIVE,128),"native reference distinction")
    p.click("#derive")
    result(expected)
    p.select_option("#dice-source","ian")
    demand(not p.locator(".address,#phrase,#reveal").count(),"stale conversion on source change")
    p.fill("#dice-faces",FIFTY_FIVE)
    p.click("#derive")
    result(fixture(FIFTY_FIVE,128))
    clear()

def rejected():
    setup(128,source="seed")
    v=(6**55 // (1<<128))*(1<<128)
    text=""
    for _ in range(55):
        v,remainder=divmod(v,6)
        text=str(remainder+1)+text
    p.fill("#dice-faces",text)
    p.click("#derive")
    p.wait_for_selector("[role=alert]")
    demand(not p.locator(".address,#reveal,#phrase").count(),"invalid native batch accepted")
    clear()

def invalid(op):
    setup(128,op)
    action = "#begin" if op=="create" else "#derive"
    for bad in ("", "  ", "11203", "1237", "1.226", "1,6", "1-2", "2\u00a01", "2\u200b1", "６", "1"*2049):
        # Supply complete input to ensure even a browser maxlength cannot
        # silently truncate this test case to an in-range prefix.
        p.locator("#dice-faces").evaluate("(el,v)=>{el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}))}",bad)
        if op=="create" and p.is_enabled("#review"):
            p.check("#review")
        if p.is_enabled(action):
            p.click(action)
        demand(not p.locator("#phrase,#reveal,.address").count(), "invalid input accepted")
        demand(p.is_visible("#dice-faces"), "rejected input left form")
    clear()

def state():
    setup(128, width=390)
    p.fill("#dice-faces", FIFTY)
    p.select_option("#theme","classic")
    demand(p.input_value("#dice-faces")==FIFTY and p.is_checked("#empty"), "theme lost input")
    p.click("#derive")
    result(fixture(FIFTY,128))
    p.select_option("#dice-length","256")
    demand(not p.locator(".address,#phrase,#reveal").count(),"stale result after length change")
    p.fill("#dice-faces",FIFTY)
    demand(p.is_visible("#dice-warning"),"weak input warning absent")
    p.click("#derive")
    result(fixture(FIFTY,256))
    p.fill("#dice-faces",HUNDRED)
    demand(not p.locator(".address,#phrase,#reveal").count(),"stale result on dice edit")
    p.click("#derive")
    result(fixture(HUNDRED,256))
    p.select_option("#inputMode","words")
    demand(not p.locator(".address,#phrase,#reveal").count() and not p.is_visible("#dice-faces"),"mode change kept result")
    demand(p.input_value("#words")=="","mode change leaked to words input")
    p.select_option("#inputMode","dice")
    demand(not p.input_value("#dice-faces"),"mode change retained rolls")
    clear()

def equivalent():
    # Both routes must derive the same public addresses for a known test
    # example, including a non-empty passphrase and nonzero starting index.
    setup(128)
    p.select_option("#script","evm")
    p.fill("#index","3")
    p.uncheck("#empty")
    p.fill("#pass","TREZOR")
    p.fill("#dice-faces",FIFTY)
    p.click("#derive")
    p.wait_for_selector(".address > strong")
    captured=p.locator(".address > strong").all_inner_texts()
    demand(len(captured)==2,"two public rows expected")
    p.select_option("#inputMode","words")
    p.fill("#words",fixture(FIFTY,128))
    p.click("#derive")
    p.wait_for_selector(".address > strong")
    demand(captured==p.locator(".address > strong").all_inner_texts(),"addresses differ from direct words")
    clear()

def privacy():
    setup(128,source="")
    p.fill("#dice-faces", FIFTY)
    if p.is_enabled("#derive"):
        p.click("#derive")
    demand(not p.locator("#reveal,.address").count(),"no explicit source")
    p.select_option("#dice-source","ian")
    p.fill("#dice-faces",FIFTY)
    field=p.locator("#dice-faces")
    demand(field.get_attribute("type")=="password", "starts masked")
    for event in ["blur","beforeprint"]:
        p.click("#dice-show")
        demand(field.get_attribute("type")=="text","show rolls")
        p.evaluate("n=>window.dispatchEvent(new Event(n))",event)
        demand(field.get_attribute("type")=="password","mask on focus loss or print")
    p.click("#dice-show")
    p.click("#hide")
    demand(field.get_attribute("type")=="password", "still revealed behind shield")
    p.get_by_role("button",name="Resume",exact=True).click()
    demand(field.get_attribute("type")=="password", "resumed exposed")
    p.click("#dice-show")
    p.click("#derive")
    p.wait_for_selector("#reveal")
    demand(field.get_attribute("type")=="password", "derivation should mask rolls")
    clear()

def guarded():
    setup(128)
    p.fill("#dice-faces", FIFTY)
    p.select_option("#source","trusted")
    p.click("#derive")
    p.wait_for_selector(".address > strong")
    rows=p.locator(".address > strong").all_inner_texts()
    demand(len(rows)==2, "expected two rows")
    for value,state in [(rows[1],"mismatch"), ("","pending"), (rows[0],"partial")]:
        p.fill("#reference",value)
        p.click("#derive")
        p.wait_for_selector("[data-reference-state]")
        demand(p.get_attribute("[data-reference-state]","data-reference-state")==state,"reference guard")
        if state!="partial":
            demand(not p.locator("#phrase,#reveal,.restore-key").count(),"reference guard bypassed")
    result(fixture(FIFTY,128))
    clear()

if __name__=="__main__":
    try:
        package_sha,expert=load(sys.argv[1])
        run("reference fixture",preflight)
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=shutil.which("chromium"),headless=True)
            ctx=browser.new_context(offline=True,service_workers="block",accept_downloads=False,reduced_motion="reduce")
            ctx.route("**/*",intercept)
            ctx.add_init_script("for(const name of ['clipboard','usb','hid','serial','mediaDevices','bluetooth'])Object.defineProperty(navigator,name,{value:undefined})")
            p=ctx.new_page()
            p.set_default_timeout(8000)
            for ev in ("pageerror","popup","download","websocket"):
                p.on(ev,lambda *_:events.append("unexpected event"))
            p.on("console",lambda e:events.append("console error") if e.type=="error" else None)
            for op in ("restore","create"):
                for i,txt in enumerate((FIFTY,"1111","12345"*11," \t"+LEADING[0:3]+" \t"+LEADING[3:]+" ",HUNDRED)):
                    run(op+" "+str(BITS[i])+" bits",vector,txt,BITS[i],op,320 if i==0 else 1220)
                run(op+" invalid input",invalid,op)
            run("55 rolls including sixes",vector,FIFTY_FIVE,128)
            run("one roll",vector,"6",128)
            run("maximum input",vector,"123456"*341+"66",128)
            run("24 words from 50 rolls",vector,FIFTY,256)
            run("actual mapped hash with a leading zero byte",vector,LEADING,128)
            run("native source distinction",native)
            run("theme, transitions and clear",state)
            run("native rejection boundary",rejected)
            run("equivalent EVM addresses and test passphrase",equivalent)
            run("reference mismatch latch",guarded)
            run("explicit source and mask controls",privacy)
            ctx.close()
            browser.close()
        print(json.dumps({"zip_sha256":package_sha,"expert_sha256":digest(expert),"checks":len(passes),"passed":passes},indent=2))
    except Exception as exc:
        frame=exc.__traceback__
        while frame and frame.tb_next and frame.tb_next.tb_frame.f_code.co_filename==__file__:
            frame=frame.tb_next
        print("FAIL",stage,str(exc) if isinstance(exc,AssertionError) else type(exc).__name__,
              "line",frame.tb_lineno if frame else 0,"completed",len(passes),file=sys.stderr)
        sys.exit(1)
