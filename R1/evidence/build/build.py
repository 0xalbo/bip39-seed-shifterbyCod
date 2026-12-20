"""Seed Shifter 2.5.0 PC R1. Use only with the two hash-pinned original ZIPs."""
import re,hashlib,base64,io,sys,zipfile,json,importlib.util
from pathlib import Path
from audit_packages import content,manifest,check,sha
HERE=Path(__file__).resolve().parent
ED={'B2':'Classic','B3':'Lite','B4':'Pro'}
VAR={'Flexible-Dice':'51ae093b7d66e8f9f5f479f0587b394b5b85d773b85f8c067108f280c44abb4e','Themes':'a52f08c999773821ee72640b57893ebc0fd7176a888915e5a0a96ce251d5677a'}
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
def note(rel,ed):
 base=rel.replace('-',' ')
 msg=f"""Seed Shifter 2.5.0 PC | {ed} | R1 | {base}
Experimental, unsigned developer update. Independent retest pending.
Use offline, outside synced folders, with disposable public examples only.
Never use actual recovery words or private keys. Do not sign, connect
devices or fund any example. Extract to a new folder and open index.html.

R1 changes in Expert and Workbench
PC-01   A failed file import preserves existing rolls. Review your entries.
        Choose Keep current entries, edit a field or load a valid file.
PC-04   A UTF-8 .txt file may begin with one byte order mark.
PC-05   Closing a full-secret QR or hiding the screen covers disclosures.
        Resume is available to anyone. Clear the session before leaving.
PC-07   Signed shifts use a normal hyphen for minus. A value is required.
"""
 if rel=='Flexible-Dice' and ed.startswith('B4'):
  msg+="""
Additional R1 changes in B4 Pro Expert
PC-02   Clear & rehearse recovery now also offers Dice rolls. Match the
        original method and word count. Mixed randomness needs the words.
PC-03   The second entry is confirmed only when it matches the first.
PC-06   Short-roll replay now warns about the shortfall, including the
        99-roll, 24-word example. Do not pad or truncate original records.
"""
 return msg+'\n'
def build(src,out,rel):
 raw=(src/('Seed-Shifter-'+rel+'-All.zip')).read_bytes()
 if sha(raw)!=VAR[rel]:raise ValueError('Incorrect original ZIP')
 origin=content(raw);assert manifest(origin)==257
 data=origin.copy()
 patches=[module(n) for n in ('imports','dice','privacy','shift')]
 old=data['index.html'].decode()
 d=old.replace('</title>', ' · R1 · '+rel.replace('-',' ')+'</title>',1)
 d=d.replace('2.5.0 PC</div>', '2.5.0 PC · R1 · '+rel.replace('-',' ')+'</div>').replace('2.5.0 PC · Experimental design edition','2.5.0 PC · R1 · Experimental')
 d=d.replace('These downloads are experimental design variants.', 'R1 · Experimental offline practice.').replace('Independent review of all three revised ZIPs is pending.','R1 protects existing rolls during imports, covers revealed content and clarifies signed shifts. Independent review is pending.')
 mb={}
 for ed,name in ED.items():
  tag=ed+'/'
  zn=name+'.zip'
  files=content(origin[tag+zn])
  assert manifest(files)==83 and files=={k[len(tag):]:b for k,b in origin.items() if k.startswith(tag) and k!=tag+zn}
  for pg in ('expert','workbench','index'):
   k='index.html' if pg=='index' else 'release/'+pg+'.html'
   h=files[k].decode();s=h
   if pg!='index':
    for patch in patches:s=patch(s,rel,ed,pg)
   label='v2.5.0'+(' · '+ed if pg!='index' else '')
   assert s.count(label)==1
   s=s.replace(label,label+' · R1').replace('</title>',' · R1 · '+rel.replace('-',' ')+'</title>',1)
   files[k]=repin(h,s)
  files['START-HERE.txt']=note(rel,ed+' '+name).encode()+b'Original edition guide follows. Earlier test references are historical.\n\n'+files['START-HERE.txt']
  attach(files)
  for k,v in files.items():data[tag+k]=v
  data[tag+zn]=archive(files)
  assert content(data[tag+zn])==files
  pre=origin[tag+zn];new=data[tag+zn]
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
 data['TESTS.txt']=(note(rel,'B2 Classic, B3 Lite, B4 Pro')+"""
R1 developer checks cover original archive integrity, local links, inline
script and style hashes, roll imports, recovery, masking, signed shifts,
address and word-list references, shares, themes and layout. See the R1
evidence download for exact test counts, limitations and SHA-256 records.
This is a patch to the packaged application. Original development source
and native Windows verification remain unavailable.

Historical notes from the input package follow. Earlier statements about
which apps changed and old test results apply to their original versions.

""").encode()+origin['TESTS.txt']
 attach(data)
 output=out/('Seed-Shifter-'+rel+'-All.zip')
 packed=archive(data)
 assert content(packed)==data
 output.write_bytes(packed)
 audit=check(output)
 assert all(h['connectNone'] and h['none'] and not h['missing'] and not h['unpinned'] and not h['externalTags'] for h in audit['html'].values())
 (out/(output.stem+'.json')).write_text(json.dumps(audit,indent=2)+'\n')
 for k,v in data.items():
  p=out/rel/k
  p.parent.mkdir(parents=True,exist_ok=True)
  p.write_bytes(v)
 assert all(sha((out/rel/k).read_bytes())==h for k,h in audit['fileHashes'].items())
 changed={k for k in data if data[k]!=origin[k]}
 expected={'index.html','TESTS.txt','SHA256SUMS'}|{e+'/'+p for e,v in ED.items() for p in (v+'.zip','index.html','START-HERE.txt','SHA256SUMS','release/expert.html','release/workbench.html')}
 assert changed==expected,(changed-expected,expected-changed)
 print(rel,len(packed),sha(packed),len(changed),'changed,',len(origin)-len(changed),'unchanged')
if __name__=='__main__':
 if not __debug__:raise SystemExit("Use Python without -O")
 src=Path(sys.argv[1]).resolve()
 out=Path(sys.argv[2]).resolve()
 assert src!=out and not out.exists(),'Create a fresh output directory.'
 out.mkdir(parents=True)
 for rel in VAR:build(src,out,rel)
