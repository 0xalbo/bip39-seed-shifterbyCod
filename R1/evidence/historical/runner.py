"""Run all three historical suites using offline, virtual .invalid origins. No application changes."""
from hashlib import sha256
from pathlib import Path
import json,subprocess,sys,os
from zipfile import ZipFile
from importlib.metadata import version
from playwright.sync_api import sync_playwright
from io import BytesIO
origin=Path(__file__).resolve().parent
archive,folder,output=map(lambda x: Path(x).resolve(),sys.argv[1:])
output.mkdir(parents=True,exist_ok=False)
def hashfile(f):return sha256(f.read_bytes()).hexdigest()
def verify():
 with ZipFile(archive) as z:
  assert sorted(z.namelist())==sorted(p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file())
  assert all((folder/n).read_bytes()==z.read(n) for n in z.namelist())
  assert b''.join((sha256(z.read(n)).hexdigest()+'  '+n+'\n').encode() for n in sorted(z.namelist()) if n!='SHA256SUMS')==z.read('SHA256SUMS')
  inners={}
  for ed,name in zip(['B2','B3','B4'],['Classic','Lite','Pro']):
   path=ed+'/'+name+'.zip'
   inners[ed]=sha256(z.read(path)).hexdigest()
   with ZipFile(BytesIO(z.read(path))) as i:
    assert len(i.namelist())==84
    assert all(z.read(ed+'/'+n)==i.read(n) for n in i.namelist())
    assert b''.join((sha256(i.read(n)).hexdigest()+'  '+n+'\n').encode() for n in sorted(i.namelist()) if n!='SHA256SUMS')==i.read('SHA256SUMS')
 return inners
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('AUDIT_CHROMIUM'),headless=True)
 browser=b.version
 b.close()
report={'archive':hashfile(archive),'editions':verify(),'platform':sys.platform,'chromium':browser,'python_playwright':version('playwright'),'embit':version('embit'),'mode':'offline in-memory route from verified ZIP bytes','suites':{}}
from concurrent.futures import ThreadPoolExecutor, as_completed
jobs=[('flexible','flexible.py',folder/'B4/Pro.zip',74),('words','check.py',archive,48),('flows-results','flows.py',folder,24),('other-forms','other_forms.py',archive,34),('layout','layout.py',folder/'B4/Pro.zip',88),('public-demo','public-demo.py',archive,1)]
def run(job):
 name,script,path,expected=job
 entry={'script':script,'sha256':hashfile(origin/script),'expected':expected,'passed':False}
 r=subprocess.run([sys.executable,'-B',str(origin/script),str(path)],capture_output=True,timeout=300)
 if r.returncode!=0:
  err=r.stderr.decode('utf-8','replace').splitlines()
  entry['failure']=next((x for x in err if x.startswith('FAIL ')),'test failed')
  print(name,entry['failure'],flush=True)
 else:
  data=json.loads(r.stdout)
  actual=data['checks'] if isinstance(data,dict) else len(data)
  entry['checks']=actual
  entry['passed']=actual==expected
  print(name,actual,entry['passed'],flush=True)
  (output/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
 return name,entry
with ThreadPoolExecutor(max_workers=1) as pool:
 for fut in as_completed([pool.submit(run,j) for j in jobs]):
  n,res=fut.result()
  report['suites'][n]=res
  (output/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
assert report['editions']==verify() and report['archive']==hashfile(archive)
assert all(item['passed'] for item in report['suites'].values())
