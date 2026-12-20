"""BIP39 form regression tests on a combined ZIP. Run python -B check.py PATH.zip.
Offline headless Chromium, Python Playwright, embit. No real wallet material,
OS clipboard, remote documents, device access, downloads, traces or screenshots.
Outputs only test names, file hashes and counts.
"""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from zipfile import ZipFile

from embit import bip39
from playwright.sync_api import sync_playwright
from os import environ

ORIGIN = "https://words.invalid/"
EDITIONS = {"B2": "Classic", "B3": "Lite", "B4": "Pro"}
TOOLS = ("workbench", "expert")
# Standard English BIP39 and BIP84 public zero-entropy fixture.
PUBLIC = bip39.mnemonic_from_bytes(bytes(16))
BTC = ["bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu", "bc1qnjg0jd8228aq7egyzacy8cys3knf9xvrerkf9g"]
LEXICON_SHA = "2f5eed53a4727b4bf8880d8f3f199efc90e58503646d9ff8eff3a2ed3b24dbda"
reports = {}
errors = []
stage = "ZIP validation"
target = "archive"


def require(valid, note):
    if not valid:
        raise AssertionError(note)


def digest(raw):
    return sha256(raw).hexdigest()


def verify(z):
    entries = z.namelist()
    require(len(entries) == len(set(n.casefold() for n in entries)), "duplicate name")
    expected = "".join(digest(z.read(path))+"  "+path+"\n" for path in sorted(entries) if path != "SHA256SUMS")
    require(z.read("SHA256SUMS") == expected.encode(), "manifest")


def load(raw):
    lexicon = ("\n".join(bip39.WORDLIST)+"\n").encode()
    require(len(set(bip39.WORDLIST)) == 2048 and digest(lexicon) == LEXICON_SHA, "independent English word list")
    pages = {}
    with ZipFile(BytesIO(raw)) as outer:
        verify(outer)
        for ed, name in EDITIONS.items():
            with ZipFile(BytesIO(outer.read(f"{ed}/{name}.zip"))) as inner:
                verify(inner)
                for tool in TOOLS:
                    path = f"release/{tool}.html"
                    page = outer.read(ed+"/"+path)
                    require(page == inner.read(path), "different standalone edition")
                    require(lexicon.rstrip() in page, "English word list missing")
                    require(b"connect-src 'none'" in page and b"default-src 'none'" in page,
                            "offline policy missing")
                    pages[ed+"/"+path] = page
    return pages


def route(intercept):
    req = intercept.request
    path = urlsplit(req.url).path.lstrip("/")
    if req.url.startswith(ORIGIN) and req.resource_type == "document" and req.method == "GET" and path in pages:
        return intercept.fulfill(body=pages[path], content_type="text/html; charset=utf-8")
    errors.append("Unexpected request")
    intercept.abort()


def check(label, fn, *args):
    global stage
    stage = label
    fn(*args)
    require(not errors, "unexpected request or browser event")
    reports[target]["passed"].append(label)


def expect_gate(blocked):
    p.wait_for_function("disabled => document.querySelector('#derive')?.disabled === disabled", arg=blocked)
    if blocked:
        require(not p.locator(".address,#phrase,#reveal,#child-key,.restore-key").count(), "stale outputs")


def enter():
    p.goto(ORIGIN + target + "?theme=classic")
    p.click("#restore")
    p.wait_for_selector("#word-status")
    require(p.is_visible("#word-check") and p.get_attribute("#word-status", "role") == "status",
            "word status or accessible label missing")
    require(p.input_value("#inputMode") == "words", "changed default mode")
    require(p.get_attribute("#words", "autocomplete") == "off" and
            p.get_attribute("#words", "spellcheck") == "false", "browser suggestions enabled")
    p.check("#empty")
    p.fill("#words", "")
    expect_gate(True)


def length_check():
    for n in (16,20,24,28,32):
        public = bip39.mnemonic_from_bytes(bytes(range(n)))
        p.fill("#words", public)
        expect_gate(False)
    for n in (1, 11, 13, 14, 16, 22, 23, 25):
        p.fill("#words", " ".join([bip39.WORDLIST[0]]*n))
        expect_gate(True)


def prefix():
    p.fill("#words", "")
    p.locator("#words").press_sequentially("aba")
    expect_gate(True)
    p.wait_for_selector(".word-choice")
    require(p.get_attribute("#words", "aria-invalid")!="true", "active prefix marked invalid")
    require(p.input_value("#words")=="aba", "prefix silently rewritten")
    choices=p.locator(".word-choice:visible")
    require(all(x.strip() in bip39.WORDLIST and x.strip().startswith("aba") for x in choices.all_inner_texts()),
            "suggestions outside English dictionary")
    choice = choices.first
    expected = choice.inner_text().strip()
    choice.click()
    require(p.input_value("#words").strip()==expected, "selected completion not applied")
    expect_gate(True)
    p.fill("#words", "aba ")
    expect_gate(True)
    require(p.get_attribute("#words","aria-invalid")=="true", "completed partial token accepted")


def paste(text):
    # Synthetic paste and normal insertion fallback, never navigator.clipboard.
    p.locator("#words").evaluate("""(el, text) => {
        el.focus();
        el.setSelectionRange(0,el.value.length);
        const data = new DataTransfer();
        data.setData("text/plain",text);
        const paste = new ClipboardEvent("paste", {bubbles:true,cancelable:true,clipboardData:data});
        if (el.dispatchEvent(paste)) {
            el.setRangeText(text,0,el.value.length,"end");
            el.dispatchEvent(new InputEvent("input",{bubbles:true,inputType:"insertFromPaste",data:text}));
        }
    }""",text)


def mistakes():
    tokens = PUBLIC.split()
    typo = tokens[3]+"x"
    tokens[3] = typo
    tokens[8] = typo
    text = "  "+" \t\n".join(tokens)
    paste(text)
    expect_gate(True)
    require(p.input_value("#words")==text, "pasted text changed automatically")
    require(p.get_attribute("#words","aria-invalid")=="true", "unknown word accepted")
    for position in (4,9):
        p.wait_for_selector("#word-edit")
        require(re.search(r"\b"+str(position)+r"\b",p.inner_text("#word-edit")),"incorrect first incorrect index")
        require(typo not in p.inner_text("#word-status"),"typo echoed by live region")
        p.click("#word-edit")
        require(p.locator("#words").evaluate(
            "(el,word)=>document.activeElement===el && el.value.slice(el.selectionStart,el.selectionEnd)===word",
            typo), "edit action did not select offending token")
        p.keyboard.insert_text(bip39.WORDLIST[0])
        expect_gate(position==4)
    require(p.input_value("#words").split()==PUBLIC.split(), "altered surrounding text")
    require(not p.is_visible("#word-edit"),"stale edit control")


def checksum():
    p.fill("#words", " ".join([bip39.WORDLIST[0]]*12))
    expect_gate(True)
    require("checksum" in p.inner_text("#word-status").lower(), "valid-word checksum failure not distinguished")
    require(not p.is_visible("#word-edit"), "checksum failure marked as single wrong word")
    p.fill("#words", PUBLIC+"!")
    expect_gate(True)
    require(p.get_attribute("#words","aria-invalid")=="true", "punctuation accepted")


def compare_public():
    p.click("#derive")
    p.wait_for_selector(".address > strong")
    require(p.locator(".address > strong").all_inner_texts()==BTC,"unexpected BIP84 public result")


def recovery():
    text=" \t\n".join(PUBLIC.upper().split())
    paste(text)
    if target.startswith("B2/"):
        expect_gate(True)
        require(re.search(r"lower[ -]?case", p.inner_text("#word-status"), re.I),
                "B2 did not explain lowercase requirement")
        require(p.input_value("#words")==text, "B2 changed uppercase input silently")
        text = text.lower()
        paste(text)
    expect_gate(False)
    p.select_option("#theme","dark")
    require(p.input_value("#words")==text,"theme switch changed input")
    compare_public()
    require(not p.locator("#phrase").count(),"automatic reveal")
    p.fill("#words",PUBLIC+"x")
    expect_gate(True)
    require(not p.locator(".address,#reveal,.restore-key").count(),"edit did not invalidate previous result")
    p.fill("#words",PUBLIC)
    expect_gate(False)


def modes():
    for mode, record in (("hex","00"*16), ("binary","0"*128)):
        p.select_option("#inputMode",mode)
        require(not p.is_visible("#word-check"),"word helper shown in non-word mode")
        require(not p.input_value("#words"), "phrase carried into different format")
        p.fill("#words",record)
        expect_gate(False)
        if mode=="hex":
            compare_public()
        p.select_option("#inputMode","words")
        require(p.is_visible("#word-check"),"helper missing after mode change")
        require(not p.input_value("#words"),"old record restored unexpectedly")
        expect_gate(True)
    if target=="B4/release/expert.html":
        p.select_option("#inputMode","dice")
        require(not p.is_visible("#word-check") and p.is_visible("#dice-source"),"word interface over dice")
        p.select_option("#inputMode","words")
        expect_gate(True)


def clearing():
    p.fill("#words",PUBLIC)
    expect_gate(False)
    p.click("#clear")
    require(not p.locator("#words,#word-check,#word-status,.word-choice").count(),"clear retained word controls")
    require(not p.context.cookies() and p.evaluate("!localStorage.length && !sessionStorage.length"),"persistent browser state")
    require(urlsplit(p.url).query=="theme=dark" and not urlsplit(p.url).fragment,"unexpected clear route")


if __name__=="__main__":
    try:
        raw=Path(sys.argv[1]).read_bytes()
        pages=load(raw)
        if len(sys.argv)>2 and sys.argv[2]=="--preflight":
            print("ZIP, manifests, application files, and English dictionary passed preflight")
            sys.exit(0)
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path=environ.get("AUDIT_CHROMIUM"),headless=True)
            ctx=b.new_context(offline=True,service_workers="block",accept_downloads=False,reduced_motion="reduce")
            ctx.route("**/*",route)
            ctx.add_init_script("""for(const k of ["clipboard","usb","hid","serial","mediaDevices","bluetooth"]) {
                Object.defineProperty(navigator,k,{value:undefined});
            }""")
            p=ctx.new_page()
            p.set_default_timeout(20000)
            for event in ("pageerror","popup","websocket","download"):
                p.on(event,lambda *_:errors.append("browser event"))
            p.on("console",lambda msg:errors.append("browser console error") if msg.type=="error" else None)
            for target,page in pages.items():
                reports[target]={"sha256":digest(page),"passed":[]}
                p.set_viewport_size({"width":320 if target.endswith("workbench.html") else 1280,"height":860})
                for label,fn in (("defaults",enter),("lengths",length_check),("prefix",prefix),("paste and correction",mistakes),
                                 ("checksum",checksum),("edition case rules, whitespace, and invalidation",recovery),
                                 ("format isolation",modes),("clear and routing",clearing)):
                    check(label,fn)
            ctx.close()
            b.close()
        print(json.dumps({"zip_sha256":digest(raw),"word_list_sha256":LEXICON_SHA,
                          "checks":sum(len(info["passed"]) for info in reports.values()),"pages":reports},indent=2))
    except Exception as problem:
        frame=problem.__traceback__
        while frame and frame.tb_next and frame.tb_next.tb_frame.f_code.co_filename==__file__:
            frame=frame.tb_next
        reason=str(problem) if isinstance(problem,AssertionError) else type(problem).__name__
        print("FAIL",target,stage,reason,"line",frame.tb_lineno if frame else 0,file=sys.stderr)
        sys.exit(1)
