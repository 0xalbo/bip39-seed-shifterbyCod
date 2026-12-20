"""Construct Flexible Dice R3 from the exact distributed R2. No dependency fetches."""
import re,hashlib,base64,io,sys,zipfile,json,importlib.util
from pathlib import Path
from audit_packages import content,manifest,check,sha
HERE=Path(__file__).resolve().parent
ED={'B2':'Classic','B3':'Lite','B4':'Pro'}
BASE='9d656a97815ae1042e230f423046155829d7aafbc28654ab80c831e212052e35'
def module(n):
 spec=importlib.util.spec_from_file_location(n,HERE/n/'patch.py')
 mod=importlib.util.module_from_spec(spec)
 spec.loader.exec_module(mod)
 return mod.patch
def archive(files):
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w') as z:
  for k,b in sorted(files.items()):
   i=zipfile.ZipInfo(k,(2026,12,20,0,0,0))
   assert k.isascii() and chr(92) not in k
   i.create_system=3
   i.create_version=i.extract_version=20
   i.extra=i.comment=b''
   i.external_attr=0o100644<<16
   z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 return out.getvalue()
def attach(f):
 f['SHA256SUMS']=''.join(sha(b)+'  '+n+'\n' for n,b in sorted(f.items()) if n!='SHA256SUMS').encode()
 manifest(f)
def parts(s):
 return [(t,base64.b64encode(hashlib.sha256(txt.replace('\r\n','\n').encode()).digest()).decode()) for t,txt in re.findall(r'<(script|style)\b[^>]*>(.*?)</\1\s*>',s,re.S|re.I)]
def repin(old,new):
 a=parts(old); b=parts(new)
 assert [t for t,h in a]==[t for t,h in b] and len(a)==old.count("'sha256-")
 for (t,u),(_,v) in zip(a,b):
  assert old.count("'sha256-"+u+"'")==1 and new.count("'sha256-"+u+"'")==1
  new=new.replace("'sha256-"+u+"'","'sha256-"+v+"'")
 assert old.split('<title>')[0].count('sha256-')==new.split('<title>')[0].count('sha256-')
 return new.encode()
def once(text,before,after):
 assert text.count(before)==1, before
 return text.replace(before,after)
def guide(before,ed):
 s=once(before,'| R2 |','| R3 |')
 s=once(s,'R2 changes in Expert and Workbench',"""R3 privacy and keyboard changes
Digital rolls, the last face and manual copy share one 30-second
review. Mask closes the manual field. Show digital rolls to review
again. A completed clipboard write cannot be recalled. After Resume,
check keyboard focus before continuing. Clear when leaving the PC.
These are display changes. Conversion and wallet rules are unchanged.

Earlier R2 changes in Expert and Workbench""")
 if not ed:
  s=s[:s.index('R2 is built from')] + """R3 continues the published R2 application. The R2 Windows auditor
held all three editions for two shared problems. A denied digital copy
could remain visible after masking. Resume could lose keyboard focus.
See the separate R3 developer report for checks and limitations.
Independent Windows review of R3 is pending. These packages do not
include the separate dice preview or an online broadcaster.
"""
 return s.encode('utf-8')
def page(h,ed,pg,patches):
 digital,focus,visual=patches
 assert h.count(' · R2')==2
 s=h.replace(' · R2',' · R3')
 if pg in ('expert','workbench'):s=digital(s,ed,pg)
 if pg in ('expert','workbench','watch-only'):s=focus(s,ed,pg)
 return repin(h,visual(s,ed,pg))
def build(path,out):
 raw=path.read_bytes()
 if sha(raw)!=BASE:raise ValueError('Wrong R2 distribution')
 origin=content(raw)
 assert manifest(origin)==257
 data=origin.copy()
 patches=[module(n) for n in ('digital','focus','visual')]
 old=data['index.html'].decode()
 d=old.replace(' · R2 · ',' · R3 · ')
 d,n=re.subn(r'R2 · Experimental offline practice\.</strong>.*?See the <a class="offline" href="TESTS.txt">',
 'R3 · Experimental offline practice.</strong> R3 closes manual copies when digital rolls are masked and restores keyboard focus after Resume. The Windows auditor found both issues in R2. R3 awaits independent retesting. B4 Expert retains flexible dice. Workbench uses fixed batches. See the <a class="offline" href="TESTS.txt">',d)
 assert n==1
 d=patches[2](d,'','index')
 mb={}
 (out/'downloads').mkdir(parents=True,exist_ok=False)
 for ed,name in ED.items():
  tag=ed+'/'
  zn=name+'.zip'
  files=content(origin[tag+zn])
  assert manifest(files)==83 and files=={k[len(tag):]:b for k,b in origin.items() if k.startswith(tag) and k!=tag+zn}
  for pg in ('expert','workbench','index','watch-only','wallet-record','recovery-card'):
   k='index.html' if pg=='index' else 'release/'+pg+'.html'
   files[k]=page(files[k].decode(),ed,pg,patches)
  files['START-HERE.txt']=guide(files['START-HERE.txt'].decode(),ed)
  attach(files)
  for k,v in files.items():data[tag+k]=v
  data[tag+zn]=archive(files)
  assert content(data[tag+zn])==files
  pre=origin[tag+zn];new=data[tag+zn]
  (out/'downloads'/f'Seed-Shifter-{ed}-{name}-R3.zip').write_bytes(new)
  mb['%.2f MB'%(len(pre)/1e6)]='%.2f MB'%(len(new)/1e6)
  d=d.replace(zn+f' · {len(pre):,} bytes',zn+f' · {len(new):,} bytes')
 assert len(mb)==3
 d=re.sub(r'\d\.\d\d MB',lambda m:mb[m[0]],d)
 heading=[None]
 def update_hash(m):
  key=m[1]
  if key.startswith('SHA-256 · '):
   short=key.split(' · ')[1]
   heading[0]=next(k for k,v in ED.items() if v+'.zip'==short)
   key=short
   assert key+f" · {len(data[heading[0]+'/'+key]):,} bytes" in m[1]
  path=heading[0]+'/'+key
  assert m[2]==sha(origin[path])
  return m[0].replace(m[2],sha(data[path]))
 d,n=re.subn(r'<strong>([^<]+)</strong><code>([0-9a-f]{64})</code>',update_hash,d)
 assert n==252,n
 data['index.html']=repin(old,d)
 data['TESTS.txt']=guide(data['TESTS.txt'].decode(),None)
 attach(data)
 output=out/'downloads'/'Seed-Shifter-Flexible-Dice-R3-All.zip'
 packed=archive(data)
 assert content(packed)==data
 output.write_bytes(packed)
 audit=check(output)
 assert all(h['connectNone'] and h['none'] and not h['missing'] and not h['unpinned'] and not h['externalTags'] for h in audit['html'].values())
 for k,v in data.items():
  p=out/'Flexible-Dice'/k
  p.parent.mkdir(parents=True,exist_ok=True)
  p.write_bytes(v)
 assert all(sha((out/'Flexible-Dice'/k).read_bytes())==h for k,h in audit['fileHashes'].items())
 changed={k for k in data if data[k]!=origin[k]}
 expected={'index.html','TESTS.txt','SHA256SUMS'}|{e+'/'+p for e,v in ED.items() for p in (v+'.zip','index.html','START-HERE.txt','SHA256SUMS','release/expert.html','release/workbench.html','release/watch-only.html','release/recovery-card.html','release/wallet-record.html')}
 assert changed==expected,(changed-expected,expected-changed)
 print('Flexible Dice R3',len(packed),sha(packed),len(changed),'changed,',len(origin)-len(changed),'unchanged')
if __name__=='__main__':
 if not __debug__:raise SystemExit("Use Python without -O")
 path,out=(Path(x).resolve() for x in sys.argv[1:])
 if out.exists():raise FileExistsError('Use a fresh output folder')
 build(path,out)
