"""Offline, public-vector-only checks for B4 Expert physical dice. Usage: python check.py B4.zip"""
import base64, hashlib, io, re, sys, zipfile
from pathlib import Path
from embit import bip39
from playwright.sync_api import sync_playwright

WIDTHS={128:55,160:67,192:80,224:92,256:105}
ORIGIN="https://b4-offline.invalid/release/expert.html"
case="read package"
passed=0

def require(ok,reason):
    if not ok:
        raise AssertionError(reason)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def read_package(filename):
    raw=Path(filename).read_bytes()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(len(z.namelist())==len({n.lower() for n in z.namelist()})==84 and z.testzip() is None,"ZIP layout")
        files={k:z.read(k) for k in z.namelist()}
    manifest=''.join(sha(v)+'  '+k+'\n' for k,v in sorted(files.items()) if k!='SHA256SUMS')
    require(files['SHA256SUMS']==manifest.encode(),"manifest")
    body=files['release/expert.html']
    text=body.decode()
    require("Experimental Build 4" in text and "connect-src 'none'" in text,"page identity")
    for tag in ["script","style"]:
        blocks=re.findall('<'+tag+'>(.*?)</'+tag+'>',text,re.S)
        require(blocks,"missing inline blocks")
        for code in blocks:
            pin=base64.b64encode(hashlib.sha256(code.encode()).digest()).decode()
            require("'sha256-"+pin+"'" in text,"content policy hash")
    for name in ["index.html","release/workbench.html","release/watch-only.html"]:
        require(b'generate-first' not in files[name],"feature outside Expert")
    print("Package",sha(raw),"Expert",sha(body),flush=True)
    return body

def faces(n,w):
    digits=[]
    for _ in range(w):
        n,r=divmod(n,6)
        digits.append(str(r+1))
    require(n==0,"invalid fixture")
    return "".join(reversed(digits))

def start(bits,method='physical',width=1280):
    p.set_viewport_size({'width':width,'height':830})
    p.goto(ORIGIN)
    p.wait_for_selector('#create')
    p.evaluate("""()=>{let x=0;window.draws=[];
      Object.defineProperty(crypto,'getRandomValues',{value:a=>{
      window.draws.push(a.length);for(let i=0;i<a.length;i++) a[i]=x++ & 255;return a;}})}""")
    for s in ['#create','#agree','#enter']:p.click(s)
    p.select_option('#length',str(bits))
    p.select_option('#method',method)
    for s in ['#empty','#review','#begin']:p.click(s)
    require(str(WIDTHS[bits]) in p.inner_text('h1'),'batch size')
    single(False)

def single(ready):
    for sel in ['#generate-first','#single-caution']:
        require(p.locator(sel).is_visible()==ready,'single-entry visibility')
    require(p.is_visible("#generate") != ready,"standard control visibility")
    if ready:
        require(p.locator('#generate-first').is_enabled(),'single-entry unavailable')
        require(p.inner_text('#single-caution').strip() and 'single-message' in p.get_attribute('#generate-first','aria-describedby'),'missing caution')
        require(p.input_value('#second')=='','nonempty second entry')
    require(not p.locator('#single-result,#phrase,#reveal').count(),'premature result')

def result(expected,solo,draws):
    require(p.locator('#single-result').is_visible()==solo,'result status')
    if solo:
        require(p.get_attribute('#single-result','role')=='alert' and 'not checked' in p.inner_text('#single-result'),'missing unchecked warning')
    require(not p.locator('#phrase,#first,#second').count(),'revealed too early or retained entries')
    require(p.evaluate('window.draws')==draws,'unexpected randomness')
    p.click('#reveal')
    require(p.inner_text('#phrase')==bip39.mnemonic_from_bytes(expected),'public vector mismatch')
    require(p.locator('#single-result').is_visible()==solo,'warning lost on reveal')
    p.click('#clear')
    require(not p.locator('#phrase,#single-result,#first,#second').count(),'clear failed')

def check(name,fn,*args):
    global case,passed
    case=name
    fn(*args)
    require(not errors,'unexpected browser activity')
    passed+=1
    print('PASS',name,flush=True)

def normal(bits):
    start(bits,width=320 if bits==256 else 1280)
    expected=bytes(range(bits//8))
    rolls=faces(int.from_bytes(expected,'big'),WIDTHS[bits])
    p.fill('#first',rolls[:-1]); single(False)
    p.fill('#first',' \t'.join([rolls[:10],rolls[10:]]));single(True)
    require(not p.is_visible('#dice-caution'),'false pattern warning')
    require(p.evaluate('document.documentElement.scrollWidth<=innerWidth'),'horizontal overflow')
    p.click('#generate-first')
    result(expected,True,[])

def guard():
    start(128)
    full=faces(int.from_bytes(bytes(range(16)),'big'),55)
    for broken in [full+'2',full[:-1]+'7',full[:-1]+'0',full[:-1]+'２',full[:6]+','+full[6:],' '*2048+full]:
        p.fill('#first',full);single(True)
        p.fill('#first',broken);single(False)
        require(p.is_disabled('#generate'),'malformed input enabled generation')
    p.fill('#first',full)
    for second in [' ', '2','x',full+'1']:
        p.fill('#second',second);single(False)
        require(p.is_disabled('#generate'),'invalid confirmation enabled generation')
        p.fill('#second','');single(True)
    p.fill('#second',full[:-1]+('1' if full[-1]!='1' else '2'))
    single(False);p.click('#generate')
    require('Entries differ' in p.get_by_role('alert').inner_text(),'mismatch not rejected')
    single(False)
    p.fill('#second',full);single(False)
    p.click('#generate')
    result(bytes(range(16)),False,[])

def pattern():
    start(256)
    p.fill('#first','1'*105);single(True)
    require(p.is_visible('#dice-caution') and 'weak' in p.inner_text('#single-caution').lower(),'pattern warning absent')
    p.click('#generate-first')
    require('Unusual dice pattern' in p.inner_text('main') and 'weak' in p.inner_text('#single-result').lower(),'pattern warning not retained')
    result(bytes(32),True,[])

def boundary(bits,offset):
    start(bits)
    width=WIDTHS[bits]
    limit=(6**width//(1<<bits))*(1<<bits)
    p.fill('#first',faces(limit+offset,width));single(True)
    p.click('#generate-first')
    if offset==-1:
        result(bytes([255])*(bits//8),True,[])
    else:
        require('Batch rejected' in p.inner_text('h1'),'rejection boundary')
        require(not p.locator('#reveal,#phrase,#first,#second,#single-result').count(),'rejected data retained')
        require(p.evaluate('window.draws')==[],'unexpected randomness')

def other_modes(method):
    start(128,method)
    if method=='hybrid':
        ex=bytes(range(16,32))
        full=faces(int.from_bytes(ex,'big'),55)
        p.fill('#first',full);single(False)
        require(p.is_disabled('#generate'),'hybrid accepted one entry')
        p.fill('#second',full);single(False)
        expected=bytes(i^b for i,b in enumerate(ex))
        draws=[16]
    else:
        p.click('#batch');single(False)
        expected=(int(''.join(str(i%6) for i in range(55)),6)%(1<<128)).to_bytes(16,'big')
        draws=[16]*4
    p.click('#generate')
    result(expected,False,draws)

def route(r):
    if r.request.url==ORIGIN and r.request.resource_type=='document' and r.request.method=='GET':
        return r.fulfill(body=body,content_type='text/html; charset=utf-8')
    errors.append('request')
    r.abort()

if __name__=='__main__':
    try:
        body=read_package(sys.argv[1])
        errors=[]
        with sync_playwright() as pw:
            browser=pw.chromium.launch(headless=True,executable_path='/usr/bin/chromium')
            context=browser.new_context(offline=True,service_workers='block',accept_downloads=False,reduced_motion='reduce')
            context.route('**/*',route)
            context.add_init_script("""for (const key of ['clipboard','usb','hid','serial','mediaDevices','bluetooth'])Object.defineProperty(navigator,key,{value:undefined});""")
            p=context.new_page()
            p.set_default_timeout(7000)
            for event in ('pageerror','popup','websocket'):
                p.on(event,lambda _:errors.append('unexpected browser activity'))
            for bits,w in WIDTHS.items():
                check(str(w)+' faces',normal,bits)
            check('invalid faces, second entry, mismatch and confirmed pair',guard)
            check('pattern warnings',pattern)
            for bits in [128,256]:
                for offset in [-1,0]:
                    check(str(bits)+'-bit boundary '+str(offset),boundary,bits,offset)
            for method in ['hybrid','digital']:
                check(method+' unchanged',other_modes,method)
            context.close();browser.close()
        print('PASS',passed,'checks, no external requests')
    except Exception as e:
        print('FAIL',case,str(e) if isinstance(e,AssertionError) else type(e).__name__,flush=True)
        sys.exit(1)
