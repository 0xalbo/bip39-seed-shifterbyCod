"""Offline B4 Expert dice conversion regressions. Run python -B flexible.py B4.zip.
Only disposable public examples and test-only deterministic draw bytes.
No device, live clipboard, network, transaction, browser trace or input logging.
"""
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import sys
import zipfile

from embit import bip39
from playwright.sync_api import sync_playwright
from os import environ


URL = "https://dice-choices.invalid/release/expert.html"
WIDTH = {128: 55, 160: 67, 192: 80, 224: 92, 256: 105}
LABELS = {"seed": "Seed Shifter", "literal": "SeedSigner", "ian": "Ian Coleman"}
RADIO = 'input[type="radio"][name="dice-rule"]'
stage = "archive integrity"
passes, failures = [], []


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load(filename):
    data = Path(filename).read_bytes()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(len({n.casefold() for n in z.namelist()}) == len(z.namelist()) == 84, "ZIP layout")
        require(z.testzip() is None, "ZIP integrity")
        manifest = "".join(digest(z.read(n)) + "  " + n + "\n"
                           for n in sorted(z.namelist()) if n != "SHA256SUMS")
        require(z.read("SHA256SUMS") == manifest.encode(), "manifest mismatch")
        page = z.read("release/expert.html")
    require(b"Experimental Build 4" in page and b"connect-src 'none'" in page, "page policy")
    return digest(data), page


def intercept(route):
    req = route.request
    if req.url == URL and req.resource_type == "document" and req.method == "GET":
        return route.fulfill(body=body, content_type="text/html; charset=utf-8")
    failures.append("unexpected request")
    route.abort()


def run(label, fn, *args):
    global stage
    stage = label
    fn(*args)
    require(not failures, "unexpected browser event")
    passes.append(label)


def fixture(rolls, bits, rule):
    require(re.fullmatch("[1-6]+", rolls) and bits in WIDTH and rule in LABELS, "invalid fixture")
    if rule == "seed":
        number = int("".join(str(int(ch)-1) for ch in rolls), 6)
        require(number < ((6**len(rolls)) >> bits) << bits, "native fixture outside interval")
        entropy = (number % (1 << bits)).to_bytes(bits // 8, "big")
    else:
        # Fixed-length Dice maps 6 to 0. Literal mode hashes the digit text unchanged.
        digits = rolls.replace("6", "0") if rule == "ian" else rolls
        entropy = hashlib.sha256(digits.encode("ascii")).digest()[:bits // 8]
    return bip39.mnemonic_from_bytes(entropy)


def enter(op="create", width=1250):
    p.set_viewport_size({"width": width, "height": 825})
    p.goto(URL)
    p.wait_for_selector("#"+op)
    # Only the isolated test page receives deterministic bytes. Compare with
    # the actual displayed rolls independently, without writing them to logs.
    p.evaluate("""() => {
        let byte = 0;
        window.drawSizes = [];
        Object.defineProperty(crypto, "getRandomValues", {configurable:true, value(buffer) {
            window.drawSizes.push(buffer.length);
            for (let j = 0; j < buffer.length; j++) buffer[j] = byte++ & 255;
            return buffer;
        }});
    }""")
    p.click("#"+op)
    if p.locator("#agree").count():
        p.check("#agree")
        p.click("#enter")
    p.check("#empty")


def choose(rule):
    selector = RADIO+'[value="'+rule+'"]'
    if not p.is_checked(selector):
        p.check(selector)
    require(p.is_checked(selector), "rule not checked")


def controls(bits, expected):
    values = p.locator(RADIO).evaluate_all("els=>els.map(e=>e.value)")
    require({"seed", "ian"} <= set(values), "missing choice")
    if bits in (128, 256):
        require(sorted(values) == sorted(LABELS), "rule set")
        for value in LABELS:
            field = p.locator(RADIO+'[value="'+value+'"]')
            require(field.is_enabled() and field.is_visible(), "rule not selectable")
    else:
        literal = p.locator(RADIO+'[value="literal"]')
        require(not literal.count() or literal.is_disabled() or not literal.is_visible(),
                "unsupported literal length available")
    require(p.locator(RADIO+":checked").count() == 1 and
            p.locator(RADIO+":checked").input_value() == expected, "wrong active rule")
    require(p.evaluate("document.documentElement.scrollWidth <= innerWidth"), "horizontal overflow")


def clear():
    p.click("#clear")
    require(not p.locator("#first,#second,#phrase,#reveal,#rule-result,#dice-faces,#dice-result,"
                          ".address,code.rolls,#rule-count,"+RADIO).count(), "clear retained data")
    require(not context.cookies() and p.evaluate("!localStorage.length && !sessionStorage.length"),
            "stored data")


def result(rolls, bits, rule, solo=False, restore=False, digital=False):
    p.wait_for_selector("#reveal")
    require(not p.locator("#phrase").count(), "words exposed before reveal")
    if not restore:
        require(not p.locator("#first,#second,code.rolls,#rule-count,"+RADIO).count(),
                "stale batch fields")
        require(p.is_visible("#rule-result") and
                LABELS[rule].lower() in p.inner_text("#rule-result").lower(), "method not identified")
        source = "Digital dice" if digital else "Physical dice"
        require(source in p.inner_text("#rule-result"), "source not identified")
        require(str(len(rolls))+" rolls" in p.inner_text("#rule-result"), "wrong count in result")
        require(p.is_visible("#single-result") == solo, "unexpected single-entry status")
    p.click("#reveal")
    require(p.inner_text("#phrase") == fixture(rolls, bits, rule), "conversion mismatch")
    require(p.evaluate("document.documentElement.scrollWidth <= innerWidth"), "result overflow")


def no_selector():
    require(not p.locator(RADIO+":visible,#rule-count:visible,#dice-rules:visible").count(),
            "dice controls on unrelated method")



TARGET = {128:50, 160:62, 192:75, 224:87, 256:100}

def sample(count):
    return ("1234564326513" * (count//13+1))[:count]

def start(bits, method, kind="physical", width=1230):
    enter(width=width)
    p.select_option("#length", str(bits))
    p.select_option("#method", kind)
    choose(method)
    controls(bits, method)
    require(not p.locator("#rule-count").count(), "preset on setup")
    p.check("#review")
    p.click("#begin")
    controls(bits, method)
    require(not p.locator("#rule-count").count() and p.is_disabled("#generate"), "preset on entry or empty accepted")
    require(not p.is_visible("#weak-seed") and not p.is_visible("#generate-mixed"), "empty warning")

def warning(value, bits, special=False):
    short = value < TARGET[bits]
    require(p.is_visible("#weak-seed") == short, "warning threshold")
    if short:
        require("CAUTION — WEAK SEED" in p.inner_text("#weak-seed"), "banner")
        require("at least "+str(TARGET[bits]-value)+" roll" in p.inner_text("#weak-seed"), "shortfall")
    require(p.is_visible("#generate-mixed") == (short and not special), "wrong finish")
    require(p.inner_text("#roll-count").startswith(str(value)+" roll"), "wrong running count")

def add(count):
    p.fill("#add-count",str(count))
    p.click("#batch")

def visible_rolls():
    return "".join(p.locator("code.rolls:visible").first.inner_text().split())

def boundary(bits, kind):
    start(bits, "ian", kind, 320 if bits==128 else 1230)
    target = TARGET[bits]
    if kind == "physical":
        for count in (1, target-1, target, target+1, target-1, target+14):
            p.fill("#first", sample(count))
            warning(count,bits)
        require(p.evaluate("drawSizes.length===0"), "typing drew random bytes")
        p.click("#generate-first")
        result(sample(target+14),bits,"ian",solo=True)
        require(not p.is_visible("#weak-result"), "stale warning")
    else:
        p.click("#roll-once")
        warning(1,bits)
        add(target-2)
        warning(target-1,bits)
        old=visible_rolls()
        p.click("#copy-digital")
        require(str(target-1)+" rolls" in p.inner_text("#dice-review-panel"), "copy count")
        p.click("#roll-once")
        require(not p.is_visible("#confirm-roll-copy"), "stale copy")
        warning(target,bits)
        add(17)
        warning(target+17,bits)
        digits=visible_rolls()
        require(len(digits)==target+17 and digits.startswith(old), "append")
        draws=p.evaluate("drawSizes.slice()")
        choose("seed")
        choose("ian")
        require(visible_rolls()==digits and p.evaluate("drawSizes.slice()")==draws,"rule redrew")
        p.click("#generate")
        result(digits,bits,"ian",digital=True)
        require(not p.is_visible("#weak-result"), "stale warning")
    clear()

def physical(bits, rule, count):
    start(bits, "seed" if rule!="seed" else "ian")
    digits=sample(count)
    p.fill("#first",digits)
    p.click("#review-first")
    require(str(count)+" rolls" in p.inner_text("#dice-review-panel"), "review count")
    choose(rule)
    require(p.input_value("#first")==digits and p.get_attribute("#first","type")=="password" and
            not p.is_visible("#dice-review-panel"),"remask")
    p.fill("#second",digits[:-1])
    require(p.is_disabled("#generate") and not p.is_visible("#generate-first"),"partial second")
    p.fill("#second","6"+digits[1:])
    require(p.is_disabled("#generate") and "differ" in p.inner_text("#roll-count"),"mismatch")
    p.fill("#second",digits)
    require(p.is_enabled("#generate"),"complete")
    p.click("#generate")
    result(digits,bits,rule)
    require(p.is_visible("#weak-result")== (count<TARGET[bits]),"result warning")
    clear()

def digital(bits,rule,count):
    start(bits, rule, "digital")
    add(count)
    warning(count,bits,count==99 and bits==256 and rule=="literal")
    digits=visible_rolls()
    require(len(digits)==count,"drawing length")
    p.click("#generate")
    result(digits,bits,rule,digital=True)
    require(p.is_visible("#weak-result")==(count<TARGET[bits]), "result warning")
    clear()

def mixed(bits, kind, rule):
    start(bits,rule,kind)
    if kind=="physical":
        p.fill("#first","6")
        p.fill("#second","5")
        require(not p.is_visible("#generate-mixed") and p.is_disabled("#generate"),"mismatch accepted")
        p.fill("#second","6")
        digits="6"
    else:
        p.click("#roll-once")
        digits=visible_rolls()
    warning(1,bits)
    before=p.evaluate("drawSizes.slice()")
    require("device randomness" in p.inner_text("#generate-mixed"),"unlabelled mixed button")
    p.click("#generate-mixed")
    require(p.is_visible("#weak-result") and "cannot reproduce" in p.inner_text("#weak-result"),"missing warning")
    require("fresh device randomness" in p.inner_text("#rule-result"),"source")
    require(p.evaluate("drawSizes.slice()")==before+[bits//8], "fresh draw width")
    require(not p.is_visible("#phrase"),"auto revealed")
    p.click("#reveal")
    offset=sum(before)
    expected=bytes((offset+i)^x for i,x in enumerate(hashlib.sha256(digits.encode()).digest()[:bits//8]))
    require(p.inner_text("#phrase")==bip39.mnemonic_from_bytes(expected),"mixed result")
    clear()

def long_input():
    start(128,"ian")
    record=sample(2209)
    p.eval_on_selector("#first", """(el,faces)=>{const t=new DataTransfer();
        t.setData("text/plain",faces);
        el.dispatchEvent(new ClipboardEvent("paste",{clipboardData:t,bubbles:true,cancelable:true}))}""",
        record[:50]+"\r\n"+record[50:60]+"\t"+record[60:])
    warning(len(record),128)
    p.click("#review-first")
    p.click("#copy-rolls")
    p.click("#confirm-roll-copy")
    require(p.input_value(".roll-manual")==record,"manual copy")
    p.click("#cancel-roll-copy")
    p.fill("#first",record+"7")
    require(p.is_disabled("#generate") and not p.is_visible("#generate-first"),"invalid trailing face")
    for val in [b"7",b"1"*1048577,record.encode()]:
        p.set_input_files("#file",{"name":"sample.txt","mimeType":"text/plain","buffer":val})
        if len(val)!=len(record):
            require(not p.is_visible("#generate-first"),"invalid import")
    p.wait_for_selector("#generate-first")
    require(p.input_value("#first")==record,"file truncation")
    p.click("#generate-first")
    result(record,128,"ian",solo=True)
    clear()

def large_digital():
    start(128,"ian","digital")
    # Supply distinct public test blocks to the isolated page in place of the short counter.
    p.evaluate("""() => { let x=413; Object.defineProperty(crypto,"getRandomValues",{value(buf){for(let j=0;j<buf.length;j++){x^=x<<13;x^=x>>>17;x^=x<<5;buf[j]=x&255;} return buf;}}); }""")
    add(10001)
    require("0 rolls" in p.inner_text("#roll-count") and p.is_disabled("#generate"),"invalid increment")
    add(10000)
    warning(10000,128)
    earlier=visible_rolls()
    p.click("#roll-once")
    warning(10001,128)
    digits=visible_rolls()
    require(digits.startswith(earlier) and len(digits)==10001,"accumulated digital rolls")
    p.click("#generate")
    result(digits,128,"ian",digital=True)
    clear()

def rng_error(kind):
    start(128,"ian",kind)
    p.evaluate("""() => {Object.defineProperty(crypto,"getRandomValues",{value(){throw Error("test");}})}""")
    if kind=="digital":
        add(12)
        require(p.is_disabled("#batch"),"draw failure")
    else:
        p.fill("#first","1")
        p.click("#generate-mixed")
    require(not p.is_visible("#generate-mixed") and p.is_disabled("#generate") and
            not p.locator("#reveal,#phrase").count(),"fallback on source failure")
    clear()

def replay(rule,count):
    enter("restore")
    p.select_option("#inputMode","dice")
    p.select_option("#dice-length","128")
    p.select_option("#dice-source",rule)
    digits=sample(count)
    p.fill("#dice-faces",digits)
    p.click("#derive")
    result(digits,128,rule,restore=True)
    clear()

def exclusions():
    enter()
    p.select_option("#length","128")
    for key in ("device","hybrid"):
        p.select_option("#method",key)
        no_selector()
    p.check("#review")
    p.click("#begin")
    no_selector()
    require("55" in p.inner_text("h1"),"hybrid count")
    p.fill("#first",sample(55))
    require(not p.is_visible("#generate-first") and not p.is_visible("#generate-mixed") and
            p.is_disabled("#generate"), "hybrid shortcut")
    clear()


def direct_single_short():
    start(128, "literal")
    p.fill("#first","123")
    warning(3,128)
    require(not p.is_visible("#generate-first"),"stale solo")
    p.click("#generate-mixed")
    require(p.is_visible("#single-result") and p.is_visible("#weak-result") and
            not p.locator("#phrase").count(), "short result")
    clear()

def change99(kind):
    start(256,"literal",kind)
    if kind=="physical":
        p.fill("#first",sample(99))
        p.fill("#second",sample(99))
    else:
        add(99)
    warning(99,256,True)
    require(p.is_enabled("#generate"),"legacy unavailable")
    choose("ian")
    warning(99,256)
    require(p.is_disabled("#generate") and p.is_visible("#generate-mixed"),"old finish stale")
    choose("literal")
    warning(99,256,True)
    require(p.is_enabled("#generate"),"did not recover legacy")
    if kind=="physical":
        require(p.input_value("#second")==sample(99),"lost confirmed entry")
    clear()

def rejection():
    start(128,"seed")
    p.fill("#first","6"*50)
    p.click("#generate-first")
    require("rejected" in p.inner_text("h1") and not p.locator("#reveal,#phrase").count(), "uniform interval rejection")
    clear()

def original_ian(kind,count):
    start(128,"ian", kind)
    if kind=="physical":
        rolls=sample(count)
        p.fill("#first",rolls)
        require(p.is_disabled("#generate"), "hidden control enabled")
        p.click("#generate-first")
    else:
        add(count)
        rolls=visible_rolls()
        p.click("#generate")
    result(rolls,128,"ian",solo=kind=="physical",digital=kind=="digital")
    require("raw bit count" in p.inner_text("#rule-result"),"missing raw count note")
    clear()


if __name__ == "__main__":
    try:
        package_sha, body = load(sys.argv[1])
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=environ.get("AUDIT_CHROMIUM"), headless=True)
            context = browser.new_context(offline=True, service_workers="block",
                                          accept_downloads=False, reduced_motion="reduce")
            context.route("**/*", intercept)
            context.add_init_script("""for (const key of ["clipboard","usb","hid","serial","mediaDevices","bluetooth"])
                Object.defineProperty(navigator,key,{value:undefined})""")
            p = context.new_page()
            p.set_default_timeout(20000)
            for event in ("pageerror", "popup", "websocket", "download"):
                p.on(event, lambda *_:failures.append("browser event"))
            p.on("console", lambda e:failures.append("console error") if e.type == "error" else None)
            run("single short explicit warning", direct_single_short)
            run("variable native rejection", rejection)
            for kind in ("physical", "digital"):
                run(kind+" 99 switch",change99,kind)
                for count in (50,55):
                    run(f"{kind} Ian {count} legacy",original_ian,kind,count)
            for bits in WIDTH:
                for kind in ("physical","digital"):
                    run(f"{kind} {bits} warning, append and generation",boundary,bits,kind)
                for fn in (physical,digital):
                    run(f"{fn.__name__} {bits} original native",fn,bits,"seed",WIDTH[bits])
                    run(f"{fn.__name__} {bits} extra native",fn,bits,"seed",WIDTH[bits]+3)
                    if bits in (128,256):
                        for count in ([50,55,76] if bits==128 else [99,100,105,142]):
                            run(f"{fn.__name__} {bits} literal {count}",fn,bits,"literal",count)
                for kind in ("physical","digital"):
                    run(f"{kind} {bits} explicit mixed result",mixed,bits,kind,"ian" if bits<=192 else "seed")
            for kind in ("physical","digital"):
                run(kind+" source failure",rng_error,kind)
            run("Physical native over 2048 digits",physical,128,"seed",2160)
            run("Long paste, file import, validation and manual copy",long_input)
            run("Digital append beyond 10000",large_digital)
            for key in LABELS:
                run(key+" replay variable length", replay, key, 57)
                run(key+" replay long input", replay, key, 2148)
            run("hybrid and device isolation",exclusions)
            context.close()
            browser.close()
        print(json.dumps({"zip_sha256":package_sha, "expert_sha256":digest(body),
                          "checks":len(passes), "passed":passes}, indent=2))
    except Exception as exc:
        frame = exc.__traceback__
        while frame and frame.tb_next and frame.tb_next.tb_frame.f_code.co_filename == __file__:
            frame = frame.tb_next
        print("FAIL", stage, str(exc) if isinstance(exc, AssertionError) else type(exc).__name__,
              "line", frame.tb_lineno if frame else 0, "completed", len(passes), file=sys.stderr)
        sys.exit(1)
