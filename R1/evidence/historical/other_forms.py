"""Offline form checks. Uses public standard examples and syntactically invalid input only.
No interaction with physical devices, wallets or transactions. No OS clipboard.
"""
import json,sys
from pathlib import Path
import check as common
from embit import bip39
from playwright.sync_api import sync_playwright
public=common.PUBLIC
package=Path(sys.argv[1]).read_bytes()
common.pages=common.load(package)
passed=[]
def enter(part):
    p.goto(common.ORIGIN+target+'?theme=classic')
    p.click('#'+part)
    agree()
def agree():
    if p.locator('#agree').count():
        p.check('#agree')
        p.click('#enter')
def ok(label):
    assert not common.errors
    passed.append([target,label])
def masked(selector,button):
    assert p.get_attribute(selector,'type')=='password' and p.is_disabled(button)
    p.locator(selector).press_sequentially('aba')
    assert not p.locator('.word-choice').count() and p.is_disabled(button)
    p.fill(selector,'xx')
    assert p.get_attribute(selector,'aria-invalid')=='true'
    assert p.is_disabled(button) and 'xx' not in p.inner_text('#word-check')
    p.click('#word-edit')
    assert p.locator(selector).evaluate("e=>e.selectionStart===0&&e.selectionEnd===2")
    p.fill(selector,public)
def run():
    p.set_viewport_size({'width':320,'height':780})
    enter('restore')
    p.fill('#words','')
    p.locator('#words').press_sequentially('ab')
    assert p.locator('.word-choice').count()==5
    assert p.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    p.keyboard.press('Tab')
    assert p.evaluate("document.activeElement.matches('.word-choice')")
    p.keyboard.press('Enter')
    assert p.input_value('#words').strip()==bip39.WORDLIST[0]
    assert p.evaluate("document.activeElement.id==='words'")
    p.locator('#words').press_sequentially('zz')
    assert p.is_disabled('#derive') and p.is_visible('#word-edit')
    p.fill('#words',public)
    p.fill('#pass','Test: 123! Outside the dictionary')
    assert p.is_enabled('#derive') and not p.locator('#pass[aria-invalid=true]').count()
    ok('keyboard selection, narrow viewport, separate passphrase')
    p.set_viewport_size({'width':1140,'height':850})
    # Check every member using individual non-phrase inputs. No derivation.
    assert p.locator('#words').evaluate("""(el, words)=>{
      const panel = document.getElementById('word-check');
      for (const word of words) {
        el.value=word;
        el.dispatchEvent(new Event('input',{bubbles:true}));
        if(panel.dataset.state!=='idle' || !document.getElementById('derive').disabled) return false;
      }
      return true;
    }""",list(bip39.WORDLIST))
    ok('each of 2048 dictionary entries recognized individually')
    p.fill('#words','')
    p.locator('#words').press_sequentially('aba')
    p.click('#hide')
    assert not p.locator('.word-choice').count() and not p.is_visible('#word-check')
    ok('hide discards suggestions')
    enter('split')
    assert p.is_visible('#word-check')
    for n in (16,20,24,28,32):
        p.fill('#original',bip39.mnemonic_from_bytes(bytes(range(n))))
        assert p.is_enabled('#make')==(n in (16,32))
    assert not p.is_checked('#trust')
    p.fill('#original',public+'!')
    assert p.is_disabled('#make') and p.is_visible('#word-edit')
    p.click('#drill')
    assert not p.locator('#word-check').count()
    ok('Split backup lengths and share isolation')
    enter('explore')
    assert not p.locator('#word-check').count()
    p.click('#seedMode')
    agree()
    masked('#words','#derive')
    assert p.is_enabled('#derive')
    p.fill('#words','')
    assert p.is_disabled('#derive')
    p.click('#publicMode')
    assert not p.locator('#word-check').count()
    ok('Explore addresses masked words and public mode')
    if target.startswith('B3/'):
        assert not p.locator('#walletLab').count()
        return
    enter('walletLab')
    p.click('#method-words')
    masked('#secret','#open')
    assert p.is_disabled('#open')
    p.check('#consent')
    assert p.is_enabled('#open')
    p.fill('#secret',public.upper())
    assert p.is_disabled('#open') and 'lowercase' in p.inner_text('#word-status')
    p.fill('#secret',public)
    assert p.is_enabled('#open')
    p.uncheck('#consent')
    assert p.is_disabled('#open')
    p.check('#consent')
    p.locator('#secret').evaluate("""el=>{
        const data=new DataTransfer();
        data.setData('text/plain','x'.repeat(2049));
        el.dispatchEvent(new ClipboardEvent('paste',{bubbles:true,cancelable:true,clipboardData:data}));
    }""")
    assert p.is_disabled('#open') and not p.input_value('#secret')
    p.click('#restart')
    assert not p.locator('#word-check').count()
    ok('Wallet Lab masked words, consent and invalid paste')
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=common.environ.get("AUDIT_CHROMIUM"),headless=True)
    ctx=browser.new_context(offline=True,service_workers='block',accept_downloads=False,reduced_motion='reduce')
    ctx.route('**/*',common.route)
    ctx.add_init_script("""for(const k of ["clipboard","usb","hid","serial","mediaDevices","bluetooth"]) {
                Object.defineProperty(navigator,k,{value:undefined});
            }""")
    p=ctx.new_page()
    p.set_default_timeout(4500)
    for ev in ['pageerror','popup','websocket','download']:
        p.on(ev,lambda *_:common.errors.append('unexpected event'))
    p.on('console',lambda msg:common.errors.append('console') if msg.type=='error' else None)
    for target in common.pages:
        print(target,file=sys.stderr,flush=True)
        run()
    assert not common.errors
    ctx.close()
    browser.close()
print(json.dumps({'zip_sha256':common.digest(package),'checks':len(passed),'passed':passed},indent=2))
