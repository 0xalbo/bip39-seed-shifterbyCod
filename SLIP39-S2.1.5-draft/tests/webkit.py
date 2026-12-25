# Main steps in WebKitGTK (MiniBrowser), driven by WebKitWebDriver and xvfb-run. Public example words only.
# PKG=<output folder> python3 tests/webkit.py B3 expert [port]
import json,sys,time,urllib.request,subprocess,glob,os,signal
ED,PG=sys.argv[1],sys.argv[2]; PORT=int(sys.argv[3]) if len(sys.argv)>3 else 4444
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fixtures','progressive.jpg')
url='file://'+glob.glob(os.path.join(os.path.abspath(os.environ['PKG']),f'Seed-Shifter-{ED}-*/release/{PG}.html'))[0]
drv=subprocess.Popen(['xvfb-run','-a','WebKitWebDriver',f'--port={PORT}'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def call(m,p,b=None):
    r=urllib.request.Request(f'http://127.0.0.1:{PORT}{p}',method=m,data=None if b is None else json.dumps(b).encode(),headers={'Content-Type':'application/json'})
    try: return json.load(op.open(r,timeout=40))['value']
    except urllib.error.HTTPError as e: raise RuntimeError(json.load(e)['value'].get('message','')[:200]+' @ '+p+' '+json.dumps(b)[:80])
R=[]
def t(n,ok,i=''): R.append(bool(ok)); print(('PASS ' if ok else 'FAIL ')+f'{ED} {PG} '+n, '' if ok else str(i)[:200],flush=True)
try:
    for k in range(40):
        try: call('GET','/status'); break
        except Exception: time.sleep(.25)
    s=call('POST','/session',{'capabilities':{'alwaysMatch':{'webkitgtk:browserOptions':{'binary':'/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser','args':['--automation']}}}}); sid='/session/'+s['sessionId']; print(s['capabilities'].get('browserName'),s['capabilities'].get('browserVersion'))
    js=lambda c,*a: call('POST',sid+'/execute/sync',{'script':c,'args':list(a)})
    def el(q,vis=True):
        for _ in range(60):
            r=call('POST',sid+'/elements',{'using':'css selector','value':q})
            for e in r:
                if not vis or js('return !!arguments[0].offsetParent||!!arguments[0].closest("dialog[open]")',e): return list(e.values())[0]
            time.sleep(.1)
        raise RuntimeError('missing '+q)
    def click(q):
        e=el(q); js('arguments[0].scrollIntoView({block:"center"})',{'element-6066-11e4-a52e-4f735466cecf':e}); call('POST',f'{sid}/element/{e}/click',{})
    def typ(q,x): e=el(q); call('POST',f'{sid}/element/{e}/value',{'text':x})
    has=lambda q: js('return [...document.querySelectorAll(arguments[0])].some(x=>x.offsetParent||x.closest("dialog[open]"))',q)
    txt=lambda q='main': js('return document.querySelector(arguments[0])?.innerText||""',q)
    def wait(f,n=100):
        for _ in range(n):
            if f(): return True
            time.sleep(.1)
        return False
    def text_button(x): js('const b=[...document.querySelectorAll("button,summary")].find(b=>b.innerText.trim().startsWith(arguments[0])&&(b.offsetParent||b.closest("dialog[open]")));b.scrollIntoView({block:"center"});b.click()',x)
    PH='abandon '*11+'about'; A0='bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu'
    call('POST',sid+'/url',{'url':url}); t('opens',wait(lambda:has('#create')))
    js('window.__e=[];addEventListener("error",e=>__e.push(e.message));addEventListener("securitypolicyviolation",e=>__e.push("csp "+e.blockedURI))')
    click('#session');click('#agree');click('#enter'); t('private session',wait(lambda:has('#create')))
    click('#restore');typ('#words',PH);click('#empty');click('#derive');wait(lambda:has('.address strong'),200)
    t('restore gives the right address',txt('.address strong')==A0,txt('.address strong')); t('exports held without an address',has('#no-reference') and not has('#reveal'))
    click('#no-reference');t('opens after the tick',has('#reveal'));click('#reveal');t('words shown',has('#phrase'));click('#no-reference');t('tick removed: words gone',not js('return !!document.querySelector("#phrase")'))
    # QR photo
    js('document.querySelector("#words").value="";document.querySelector("#words").dispatchEvent(new Event("input",{bubbles:true}))'); text_button('Read QR code'); el('#qr-modal select')
    js('const s=document.querySelector("#qr-modal select");s.value="standard";s.dispatchEvent(new Event("change",{bubbles:true}))')
    import base64
    js('const d=Uint8Array.from(atob(arguments[0]),c=>c.charCodeAt(0));const x=new DataTransfer();x.items.add(new File([d],"p.jpg",{type:"image/jpeg"}));const i=document.querySelector("#qr-modal input[type=file]");i.files=x.files;i.dispatchEvent(new Event("change",{bubbles:true}))',base64.b64encode(open(T,'rb').read()).decode())
    ok=wait(lambda:'Replace input' in txt('#qr-modal') or 'manual entry' in txt('#qr-modal [role=status]'),180); m=txt('#qr-modal')
    t('QR photo read','Replace input' in m,m)
    if 'Replace input' in m: text_button('Replace input'); t('words from photo',js('return document.querySelector("#words").value').strip()==PH.strip())
    else: text_button('Close')
    # create, reveal, Back
    click('header button.brand'); 
    if has('#leave-yes'): click('#leave-yes')
    click('#create'); js('const r=document.querySelector(\'main input[name="choice-method"][value="device"]\');if(r)r.click();else{const s=document.querySelector("#method");s.value="device";s.dispatchEvent(new Event("change",{bubbles:true}))}')
    click('#empty');click('#review');click('#begin');wait(lambda:has('#reveal'));click('#reveal');w=txt('#phrase');t('words shown after create',len(w)>40)
    call('POST',sid+'/back',{});wait(lambda:has('#leave-no'),30);t('Back asks',has('#leave-no'))
    if has('#leave-no'): click('#leave-no')
    t('Stay keeps the words',txt('#phrase')==w)
    click('#hide');time.sleep(.3);t('Hide now removes the words',not js('return document.body.innerText.includes(arguments[0])',w.split('\n')[0]+'\n'+w.split('\n')[1]) and not js('return !!document.querySelector("#phrase")'))
    js('[...document.querySelectorAll("dialog[open] button")][0]?.click()')
    # SLIP39 create
    click('header button.brand')
    if has('#leave-yes'): click('#leave-yes')
    wait(lambda:has('#slip39')); click('#slip39'); t('SLIP39 screen',wait(lambda:'SLIP39' in txt()))
    t('no error or policy violation',js('return window.__e||["page was reloaded"]')==[],js('return window.__e'))
    call('POST',sid+'/url',{'url':url.replace(PG+'.html','recovery-card.html')});t('card opens','bc1qsqs4ja3sm84vhtc7k3palld0nwga7tf47azjsq' in txt('body'))
except Exception as e: t('stopped',False,repr(e))
finally:
    try: call('DELETE',sid)
    except Exception: pass
    os.killpg(drv.pid,signal.SIGTERM)
print(f'{sum(R)}/{len(R)}'); sys.exit(0 if R and all(R) else 1)
