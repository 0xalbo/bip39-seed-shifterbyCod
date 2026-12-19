"""Offline tests for the theme chooser. Never load a remote page or system profile."""
from pathlib import Path
from zipfile import ZipFile
from urllib.parse import urlsplit, parse_qs
from io import BytesIO
from hashlib import sha256
from playwright.sync_api import sync_playwright
from pypdf import PdfReader
import json,sys

here = Path(__file__).resolve().parent
source = Path(sys.argv[1]) if len(sys.argv)>1 else here.parent/'app'
baseline = Path(sys.argv[2]) if len(sys.argv)>2 else here.parent/'Seed-Shifter-Redesigned-All.zip'
assert sha256(baseline.read_bytes()).hexdigest()=='3e09b4379be8143142a8d585fb65ea32628333035e2a940c7e9c2c9c7c716900'
with ZipFile(baseline) as old:
    originals = {p:old.read(p) for p in old.namelist() if p.endswith('.html')}
if source.is_file():
    with ZipFile(source) as new:
        pages={n:new.read(n) for n in originals}
else:
    pages={n:(source/n).read_bytes() for n in originals}
assert len(pages)==19
ORIGIN='https://offline.invalid/'
THEMES={'auto','dark','contrast','light','classic'}
WIDTHS=(320,390,1366)
edition_order=('B3','B2','B4')
results={'files':{k:sha256(v).hexdigest() for k,v in pages.items()},'layouts':[],'keyboard':[],
         'print':[],'links':[],'navigation':[],'auto':[],'extras':[],'errors':[]}
err=results['errors']
def check(ok, *what):
    if not ok:
        err.append(list(what))
        if len(err)<=10:print('FAIL', *what,flush=True)
current='before loading'
def intercept(route):
    req=route.request
    key=urlsplit(req.url).path.lstrip('/')
    table=pages
    if key.startswith('_original/'):
        table=originals;key=key.split('/',1)[1]
    if req.url.startswith(ORIGIN) and key in table and req.method=='GET' and req.resource_type=='document':
        return route.fulfill(body=table[key],content_type='text/html; charset=utf-8')
    err.append([current,'unexpected request',req.resource_type])
    route.abort()

def launch(name):
    global current
    current=name
    page.goto(ORIGIN+name,wait_until='load')
    if not name.startswith('_original/'):
        page.wait_for_selector('#theme',state='visible',timeout=7500)
def resize(w):
    page.set_viewport_size({'width':w,'height':860 if w>480 else 740})
def system(v):
    page.emulate_media(color_scheme=v,reduced_motion='reduce')
def mode_check(mode, expected_bg):
    theme=page.locator('#theme')
    check(theme.input_value()==mode,current,'selected',mode)
    test=page.evaluate("""() => {
      const html=document.documentElement, style=getComputedStyle(html)
      const color=style.getPropertyValue('--paper').trim()
      return {data:html.dataset.theme || 'auto',bg:color, scheme:style.colorScheme}
    }""")
    check(test['data']==mode,current,'data-theme',mode,test)
    check(test['scheme']==expected_bg,current,mode,'color-scheme',test)
    return test['bg']
def select(mode, expected_bg):
    page.select_option('#theme',mode)
    return mode_check(mode,expected_bg)

GEOMETRY = """() => {
  const issues=[]
  const root=document.documentElement, picker=document.getElementById('theme')
  const box=picker.getBoundingClientRect()
  if(root.scrollWidth>innerWidth+1) issues.push('horizontal overflow '+root.scrollWidth)
  if(box.width<35 || box.height<23 || box.left<0 || box.right>innerWidth+1) issues.push('picker dimensions '+[box.x,box.y,box.width,box.height])
  const x=box.left+box.width/2, y=box.top+box.height/2
  if(y>0 && y<innerHeight && document.elementFromPoint(x,y)!==picker) issues.push('picker obscured')
  const controls=[...document.querySelectorAll('button,a,select,header .brand,.pf-brand,.pf-status,.pf-edition,.location,.mode')].filter(e=>e.clientWidth>0 && !e.closest('[hidden]')&&!e.matches('.skip'))
  for (const el of controls){
    if(el===picker || el.contains(picker) || picker.contains(el))continue
    const b=el.getBoundingClientRect(), who=el.tagName+'#'+el.id+'.'+el.className
    if(b.left< -1 || b.right>innerWidth+1)issues.push('outside '+who)
    if(Math.min(box.right,b.right)-Math.max(box.left,b.left)>1 && Math.min(box.bottom,b.bottom)-Math.max(box.top,b.top)>1) issues.push('picker overlaps '+who)
  }
  const pickerStyle=getComputedStyle(picker)
  const compact=pickerStyle.color==='rgba(0, 0, 0, 0)'
  const overlay=picker.closest('.skin')?.querySelector('.skin-name')
  if(compact&&(!overlay||!overlay.clientWidth||overlay.clientWidth<overlay.scrollWidth-1||!overlay.innerText.trim())) issues.push('missing compact theme label')
  const foreground=(compact&&overlay?getComputedStyle(overlay):pickerStyle).color
  const text = picker.selectedOptions[0]?.textContent || ''
  const context = document.createElement('canvas').getContext('2d')
  context.font=pickerStyle.font || `${pickerStyle.fontWeight} ${pickerStyle.fontSize} ${pickerStyle.fontFamily}`
  const minWidth=context.measureText(text).width+parseFloat(pickerStyle.paddingLeft)+parseFloat(pickerStyle.paddingRight)+(pickerStyle.appearance==='none'?0:12)
  if(!compact&&minWidth>box.width+2)issues.push('picker text too wide '+minWidth+' vs '+box.width)
  function opaqueBg(el) {
    while(el){
      const bg=getComputedStyle(el).backgroundColor
      if(bg.startsWith('rgb('))return bg
      el=el.parentElement
    }
    return null
  }
  const rgbLuminance=(color)=>{
    const [r,g,b]=color.match(/[0-9.]+/g).map(c=>c/255).map(v=>v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4)
    return 0.2126*r+0.7152*g+0.0722*b
  }
  const bg=opaqueBg(picker)
  if(bg && foreground.startsWith('rgb(')){
    const l1=rgbLuminance(bg), l2=rgbLuminance(foreground)
    const ratio=(Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05)
    if(ratio<4.5)issues.push('picker text contrast below 4.5, '+ratio)
  }
  const style=getComputedStyle(root)
  return {issues,scheme:style.colorScheme,actualTheme:root.dataset.theme||'auto',bg:style.getPropertyValue('--paper').trim()}
}"""

def check_links(key,mode):
    urls=page.evaluate("""()=>[...document.links].map(x=>[x.getAttribute('href'),x.href,x.hasAttribute('download')])""")
    html_count=0
    for raw,absurl,download in urls:
        if not raw or raw.startswith('#'):continue
        u=urlsplit(absurl)
        check(absurl.startswith(ORIGIN),key,'external link')
        if download or not u.path.endswith('.html'):
            check(not u.query,key,'unthemed download',raw)
            continue
        html_count+=1
        check(u.path.lstrip('/') in pages,key,'unknown destination',u.path)
        check(parse_qs(u.query)==({'theme':[mode]} if mode!='auto' else {}),key,'link mode',mode,raw)
    if key in [f'{ed}/index.html' for ed in edition_order]:
        check(html_count==6,key,'six original launcher links',html_count)
        check(urlsplit(page.locator('#openWords').get_attribute('href')).fragment=='word-list',key,'lost word-list fragment')
    if key=='index.html':check(html_count>=3,key,'all edition links',html_count)
    results['links'].append([key,mode,html_count])

def tab_to_picker(key):
    for _ in range(24):
        page.keyboard.press('Tab')
        if page.evaluate("document.activeElement.id==='theme'"):break
    isfocused=page.evaluate("""()=>{
      const t=document.getElementById('theme'),s=getComputedStyle(t),b=t.getBoundingClientRect()
      return t===document.activeElement && t.matches(':focus-visible') && (parseFloat(s.outlineWidth)>0 || s.boxShadow!=='none') && b.top>=0 && b.bottom<=innerHeight
    }""")
    check(isfocused,key,'keyboard focus')
    label=page.locator('#theme').evaluate("""el=>el.getAttribute('aria-label') || Array.from(el.labels||[]).map(l=>l.innerText).join(' ')""")
    check(bool(label.strip()),key,'theme accessible label')
    page.keyboard.press('ArrowDown')
    page.keyboard.press('Enter')
    check(page.input_value('#theme')!='auto',key,'keyboard change')
    page.keyboard.press('Home')
    page.keyboard.press('Enter')
    check(page.input_value('#theme')=='auto',key,'keyboard reset')
    results['keyboard'].append(key)

def all_modes(key):
    system('dark');resize(1366);launch(key)
    if key=='index.html':page.evaluate('useExtractedEditions()')
    opts=page.locator('#theme option').evaluate_all("opts=>opts.map(o=>o.value)")
    check(set(opts)==THEMES,key,'options',opts)
    tab_to_picker(key)
    colors={}
    for scheme in ('dark','light'):
        system(scheme)
        colors[scheme]=mode_check('auto',scheme)
        results['auto'].append([key,scheme,colors[scheme]])
    system('dark')
    for m in ['light','classic','dark','contrast','auto']:
        bg='light' if m in ('light','classic') else 'dark'
        # Force each explicit selection against the opposite OS preference.
        system('dark' if bg=='light' or m=='auto' else 'light')
        color=select(m,bg)
        if m in colors:check(colors[m]==color,key,m,'auto equivalent',colors,color)
        if m=='classic':check(color!=colors['light'],key,m,'distinct palette')
        if key=='index.html' or key.endswith('/index.html'):check_links(key,m)
        for width in WIDTHS:
            resize(width)
            page.evaluate('window.scrollTo(0,0)')
            geo=page.evaluate(GEOMETRY)
            check(geo['actualTheme']==m and geo['scheme']==bg,key,'mode changed on resize',m,width)
            check(not geo['issues'],key,m,width,geo['issues'])
            results['layouts'].append([key,width,m,geo['bg']])
    check(page.evaluate('localStorage.length===0 && sessionStorage.length===0'),key,'storage')
    print(key,'modes checked',len(err),'errors',flush=True)
def pdf(key,size):
    data=page.pdf(format=size,print_background=True,display_header_footer=False)
    f=PdfReader(BytesIO(data))
    check(len(f.pages)==1,key,size,'pages',len(f.pages))
    return ' '.join(f.pages[0].extract_text().split())
def print_check(key):
    system('dark');resize(1366)
    launch('_original/'+key)
    before={size:pdf(key,size) for size in ['A4','Letter']}
    launch(key+'?theme=dark')
    mode_check('dark','dark')
    for size in before:
        actual=pdf(key,size)
        check(actual==before[size] and len(actual)>100,key,size,'print text changed')
        results['print'].append([key,size,len(actual)])
def extras():
    system('dark');resize(390)
    launch('index.html')
    downloads="()=>[...document.links].filter(a=>a.hasAttribute('download')||a.pathname.endsWith('.zip')).map(a=>a.getAttribute('href'))"
    original=page.evaluate(downloads)
    check(len(original)>=3,current,'missing downloads')
    select('classic','light')
    check(original==page.evaluate(downloads),current,'download links changed')
    page.evaluate('useExtractedEditions()')
    check_links('index.html','classic')
    results['extras'].append('download links and late file mode')
    for key in ('index.html','B2/index.html','B3/release/expert.html','B4/release/recovery-card.html'):
        launch(key+'?theme=unsupported')
        mode_check('auto','dark')
        results['extras'].append(key+' unsupported theme fallback')
    for key in ('index.html','B2/index.html','B3/release/expert.html','B4/release/recovery-card.html'):
        launch(key+'?theme=classic')
        mode_check('classic','light')
        select('contrast','dark')
        page.reload()
        page.wait_for_selector('#theme')
        mode_check('contrast','dark')
        select('auto','dark')
        check(not urlsplit(page.url).query,current,'reset URL')
        results['extras'].append(key+' reload and reset')
def follow(ed,mode,scheme,selector,target):
    global current
    system('dark' if scheme=='light' else 'light');resize(1366)
    launch('index.html')
    page.evaluate('useExtractedEditions()');select(mode,scheme)
    page.click(f'#{ed.lower()} .main-link')
    page.wait_for_url(f'**/{ed}/index.html*')
    current=f'{ed}/index.html'
    page.wait_for_selector('#theme')
    mode_check(mode,scheme)
    page.click(selector)
    page.wait_for_selector('#theme')
    current=ed+'/'+target
    path=urlsplit(page.url)
    check(path.path=='/'+ed+'/release/'+target.split('#')[0],current,'navigation')
    if '#' in target:
        check(path.fragment=='word-list',current,'lost word-list anchor')
        page.wait_for_selector('.lg-list li')
        check(page.locator('.lg-list li').count()==2048,current,'word list count')
    mode_check(mode,scheme)
    if '#' in target:
        select('dark','dark')
        check(urlsplit(page.url).fragment=='word-list',current,'lost anchor on change')
        check(page.locator('.lg-list li').count()==2048,current,'word list count after theme change')
    results['navigation'].append([ed,mode,target])

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
    ctx=b.new_context(offline=True,service_workers='block',accept_downloads=False,reduced_motion='reduce')
    ctx.route('**/*',intercept)
    page=ctx.new_page()
    page.set_default_timeout(7000)
    page.on('pageerror',lambda e:err.append([current,'page error',type(e).__name__]))
    page.on('console',lambda e:err.append([current,'browser error']) if e.type=='error' else None)
    page.on('popup',lambda _:err.append([current,'popup']))
    page.on('websocket',lambda _:err.append([current,'socket']))
    try:
        for key in ['index.html']+sorted(n for n in pages if n!='index.html'):
            all_modes(key)
        for key in pages:
            if key.endswith(('/wallet-record.html','/recovery-card.html')):print_check(key)
        follow('B3','classic','light','#openWords','workbench.html#word-list')
        follow('B4','dark','dark','a[href*="expert.html"]','expert.html')
        follow('B2','light','light','a[href*="watch-only.html"]','watch-only.html')
        extras()
        check(not ctx.cookies(),'cookies')
    finally:
        ctx.close();b.close()
        (here/'theme-results.json').write_text(json.dumps(results,indent=2)+'\n')
        print({k:len(v) for k,v in results.items()})
assert not err,len(err)
