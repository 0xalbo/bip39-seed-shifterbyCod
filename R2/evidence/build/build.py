"""Construct Flexible Dice R2 from the exact distributed R1. No dependency fetches."""
import re,hashlib,base64,io,sys,zipfile,json,importlib.util
from pathlib import Path
from audit_packages import content,manifest,check,sha
HERE=Path(__file__).resolve().parent
ED={'B2':'Classic','B3':'Lite','B4':'Pro'}
BASE='a41c6554b4d078de5c8ae1e8cedfd08812fc0cd9ce9750c4517489722781ad0e'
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
 s=once(before,'| R1 |','| R2 |')
 s=once(s,'R1 changes in Expert and Workbench',"""R2 changes in Expert and Workbench
After Hide, use the individual controls to show a Split or Combine
draft again. Revealed shares stay closed. Replacing rolls closes the
old review. Digital rolls also need a fresh action after Resume.
Anyone can resume. Clear ends the session. Browser memory, clipboard
and saved files are outside this screen cover.

Earlier R1 changes in Expert and Workbench""")
 if ed=='B2':
  s=once(s,'A failed pair requires a fresh trusted pair.',"""If a pair fails, enter both references again
and compare them together. A corrected rehearsal checks rehearsal only.
A failed trusted comparison requires a fresh matching pair of trusted
references. A rehearsal cannot resolve a failed trusted comparison.
Leaving the form resets the warning without verifying the backup.""")
 if not ed:
  s=once(s,'R1 developer checks cover',"""R2 is built from the published Flexible Dice R1 distribution.
The independent R1 Windows audit held all three editions for changes.
R2 addresses the two shared display findings and corrects Classic's
instructions for retrying a failed reference comparison. Consult the R2
report for developer test evidence and outstanding Windows checks.
R2 has no independent approval. Historical results below apply only to
their original packages.

R1 developer checks cover""")
 return s.encode()
def page(h,ed,name,pg,patches):
 s=h
 if pg in ('expert','workbench'):
  for patch in patches:s=patch(s,'Flexible-Dice',ed,pg)
 title={'index':'Choose an offline edition','expert':'Expert','workbench':'Workbench',
        'watch-only':'Watch only','wallet-record':'Wallet settings record','recovery-card':'Recovery card'}[pg]
 s,n=re.subn(r'<title>[^<]+</title>',f'<title>Seed Shifter · {ed} {name} · {title} · R2 · Flexible Dice</title>',s,count=1)
 assert n==1
 if pg in ('wallet-record','recovery-card'):
  tag=f'<span class="pf-edition"><b>{ed}</b> {name}'
  s=once(s,tag+'</span>',tag+' · R2</span>')
 elif pg=='watch-only':
  tag='v2.5.0 · '+ed
  s=once(s,tag,tag+' · R2')
 else:
  s=once(s,' · R1',' · R2')
 return repin(h,s)
def build(path,out):
 raw=path.read_bytes()
 if sha(raw)!=BASE:raise ValueError('Wrong R1 distribution')
 origin=content(raw)
 assert manifest(origin)==257
 data=origin.copy()
 patches=[module(n) for n in ('split','roll','access')]
 old=data['index.html'].decode()
 d=old.replace(' · R1 · ',' · R2 · ')
 d,n=re.subn(r'R1 · Experimental offline practice\.</strong>.*?See the <a class="offline" href="TESTS.txt">',
 'R2 · Experimental offline practice.</strong> The independent Windows review of R1 called for changes in all three editions. R2 covers Split and Combine drafts after Resume, closes outdated roll reviews and clarifies retry instructions in Classic. Independent R2 review is pending. B4 Expert retains flexible dice. Workbench uses fixed batches. See the <a class="offline" href="TESTS.txt">',d)
 assert n==1
 mb={}
 (out/'downloads').mkdir(parents=True,exist_ok=False)
 for ed,name in ED.items():
  tag=ed+'/'
  zn=name+'.zip'
  files=content(origin[tag+zn])
  assert manifest(files)==83 and files=={k[len(tag):]:b for k,b in origin.items() if k.startswith(tag) and k!=tag+zn}
  for pg in ('expert','workbench','index','watch-only','wallet-record','recovery-card'):
   k='index.html' if pg=='index' else 'release/'+pg+'.html'
   files[k]=page(files[k].decode(),ed,name,pg,patches)
  files['START-HERE.txt']=guide(files['START-HERE.txt'].decode(),ed)
  attach(files)
  for k,v in files.items():data[tag+k]=v
  data[tag+zn]=archive(files)
  assert content(data[tag+zn])==files
  pre=origin[tag+zn];new=data[tag+zn]
  (out/'downloads'/f'Seed-Shifter-{ed}-{name}-R2.zip').write_bytes(new)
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
 output=out/'downloads'/'Seed-Shifter-Flexible-Dice-R2-All.zip'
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
 print('Flexible Dice R2',len(packed),sha(packed),len(changed),'changed,',len(origin)-len(changed),'unchanged')
if __name__=='__main__':
 if not __debug__:raise SystemExit("Use Python without -O")
 path,out=(Path(x).resolve() for x in sys.argv[1:])
 if out.exists():raise FileExistsError('Use a fresh output folder')
 build(path,out)
