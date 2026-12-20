from pathlib import Path
from hashlib import sha256
import json,re,zipfile,sys,io,base64,os
from build import ED,VAR
def digest(d):return sha256(d).hexdigest()
def readzip(data):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert not z.testzip()
  assert len(z.namelist())==len(set(i.casefold() for i in z.namelist()))
  docs={k:z.read(k) for k in z.namelist()}
 assert dict((k,h) for h,k in [l.split('  ',1) for l in docs['SHA256SUMS'].decode().splitlines()])=={k:digest(v) for k,v in docs.items() if k!='SHA256SUMS'}
 return docs
def page(html):
 doc=html.decode()
 blocks=re.findall(r'<(?:script|style)\b[^>]*>(.*?)</(?:script|style)\s*>',doc,flags=re.S)
 grants=re.findall(r"'sha256-(.*?)'",doc)
 assert sorted(base64.b64encode(sha256(block.replace('\r\n','\n').encode()).digest()).decode() for block in blocks)==sorted(grants)
 assert "connect-src 'none'" in doc and "default-src 'none'" in doc and "form-action 'none'" in doc
def audit(root):
 targets=root/'suite'/'targets'
 report={}
 for rel,expect in VAR.items():
  name='Seed-Shifter-'+rel+'-All.zip'
  original=(root/'inputs'/name).read_bytes()
  assert digest(original)==expect
  new=(targets/name).read_bytes()
  assert new==(root/'build'/'pass2'/name).read_bytes()
  d=readzip(new)
  old=readzip(original)
  assert len(d)==len(old)==258 and set(d)==set(old)
  details=dict(original=expect,sha256=digest(new),zipBytes=len(new),newBuildIdentical=True,editions={},changed={k:digest(v) for k,v in d.items() if old[k]!=v})
  assert len(details['changed'])==21
  for n,v in d.items():
   assert (targets/rel/n).read_bytes()==v
   if n.endswith('.html'):page(v)
  launch=d['index.html'].decode()
  assert '2.5.0 PC · R1' in launch
  codes=re.findall('<strong>([^<]+)</strong><code>([0-9a-f]{64})</code>',launch)
  assert len(codes)==252
  for ed,label in ED.items():
   zpath=ed+'/'+label+'.zip'
   packed=d[zpath]; inside=readzip(packed)
   assert len(inside)==84
   assert inside=={k[3:]:v for k,v in d.items() if k.startswith(ed+'/') and k!=zpath}
   assert f'href="{zpath}"' in launch
   key=f'SHA-256 · {label}.zip · {len(packed):,} bytes'
   j=codes.index((key,digest(packed)))
   assert dict(codes[j+1:j+84])=={k:digest(v) for k,v in inside.items() if k!='SHA256SUMS'}
   assert f'{label}.zip · {len(packed)/1e6:.2f} MB' in launch
   for n in ['release/expert.html','release/workbench.html']:
    assert f'v2.5.0 · {ed} · R1' in inside[n].decode()
   details['editions'][ed]=dict(sha256=digest(packed),bytes=len(packed),manifest=83,equal=True,launcherAllDigests=True)
  report[rel]=details
 print('Both original hashes, complete manifests, launcher pins, regenerated packages and unpacked test files match.')
 return report
if __name__=='__main__':
 r=audit(Path.cwd())
 Path('suite/integrity.json').write_text(json.dumps(r,indent=2)+'\n')
