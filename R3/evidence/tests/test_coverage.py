"""Offline template and validator checks. Supply the R3/windows folder.
Only count structure and synthetic local CSVs. Never operate on an application.
"""
import csv,hashlib,io,json,os,pathlib,shutil,subprocess,sys,tempfile
from collections import Counter
if not __debug__: raise SystemExit('Enable Python assertions.')
D=pathlib.Path(sys.argv[1]).resolve()
ps=os.environ.get('PS') or shutil.which('pwsh') or shutil.which('powershell')
if not ps: raise SystemExit('PowerShell is required.')
e={'kind':'Developer checks of blank Windows templates only','templates':{},'probes':{}}
def add_test(k,v):
 assert k not in e['probes'] and v,k
 e['probes'][k]=True
pins={
'COVERAGE':(361,403,'c8e70792be29cd9f07beef0ebdba6096814cdabe063891ad012e206febcdd7b5'),
'NARRATOR':(298,574,'fd32744149d07888093b2759e799597bec87bf310eadcc77c2041a33d94bd8b6'),
'PRESENTATION':(1102,1614,'e2c11a90dec619eae5d932594096e25ef6745a2337396f742277bddcd206e8ae'),
'NETWORK':(80,136,'8d681be3ae52b104c3d46bc4a51baab1426ce65c05abc7aeda7ac3aa94270dd0')}
for k,(n,count,h) in pins.items():
 src=(D/(k+'.csv')).read_bytes()
 rows=list(csv.DictReader(io.StringIO(src.decode('utf-8'))))
 prefix=b''.join(src.splitlines(keepends=True)[:n+1])
 add_test(k+' keeps original prefix',hashlib.sha256(prefix).hexdigest()==h)
 add_test(k+' row count',len(rows)==count)
 add_test(k+' unique rows',len(set(tuple(r.values())for r in rows))==count)
 add_test(k+' blank',all(r['Status']=='NOT RUN' and not r['Evidence'] and not r['Repeat'] for r in rows))
 e['templates'][k]={'prefix':n,'added':len(rows)-n,'rows':len(rows),'sha256':hashlib.sha256(src).hexdigest()}
 if k=='COVERAGE':
  add_test('editions',Counter(r['Edition']for r in rows)=={'B2':130,'B3':131,'B4':142})
  add_test('browsers',Counter(r['Browser']for r in rows)=={'Brave':195,'Edge':195,'Static':13})
  add_test('groups',len(set(r['Case']for r in rows))==49 and all(r['Observed']==''for r in rows))
  add_test('new groups',Counter(r['Case']for r in rows[n:])=={'R3-DIGITAL-COPY':12,'R3-RESUME-FOCUS':18,'R3-ENTRY-COPY':12})
  add_test('first 391 unchanged',hashlib.sha256(b''.join(src.splitlines(keepends=True)[:392])).hexdigest()=='4011840f38053bd66fdbfa07bfbdcc0436787676a3bfb40ed1b944e3779b6f49')
  original=src
with tempfile.TemporaryDirectory() as tmp:
 base=pathlib.Path(tmp)
 working=base/'synthetic.csv'
 validate=base/'Measure-Coverage.ps1'
 template=base/'COVERAGE.csv'
 shutil.copyfile(D/validate.name,validate)
 shutil.copyfile(D/template.name,template)
 def run(name,content,accept=False,submission=True,checks=()):
  working.write_bytes(content)
  cmd=[ps,'-NoProfile','-NonInteractive','-File',str(validate),'-Coverage',str(working)]
  if submission:cmd.append('-Submission')
  p=subprocess.run(cmd,capture_output=True,timeout=60)
  add_test(name,(p.returncode==0)==accept and all(t.encode()in p.stdout for t in checks))
 run('blank sheet reconciliation',original,True,False,['Total First PASS=0 FAIL=0 BLOCKED=0 NOT RUN=403 N/A=0','Total Final PASS=0 FAIL=0 BLOCKED=0 NOT RUN=403 N/A=0','Missing notes or evidence 403.'])
 run('blank sheet refused as submission',original)
 a=list(csv.reader(io.StringIO(original.decode())))
 for n,r in enumerate(a[1:],1):
  r[4:]=['BLOCKED','Synthetic validator record, no application observed',f'W{n:03}','']
 a[1][4]='NOT RUN';a[1][7]='BLOCKED | Simulated status count only'
 out=io.StringIO();csv.writer(out).writerows(a)
 data=out.getvalue().encode()
 run('complete synthetic rows and repeat counting',data,True,True,['Total First PASS=0 FAIL=0 BLOCKED=402 NOT RUN=1 N/A=0','Total Final PASS=0 FAIL=0 BLOCKED=403 NOT RUN=0 N/A=0','Assigned 403. Repeated 1. Missing notes or evidence 0.','PARTIAL.'])
 run('UTF-8 BOM and final empty column',b'\xef\xbb\xbf'+data.rstrip(b'\r\n'),True)
 lines=data.splitlines(keepends=True)
 run('missing row',b''.join(lines[:-1]))
 run('extra row',data+lines[1])
 run('reordered rows',lines[0]+lines[2]+lines[1]+b''.join(lines[3:]))
 run('duplicate row',lines[0]+lines[1]+b''.join(lines[1:-1]))
 for name,x,y in [('changed assignment','Expert','expert'),('duplicate ID','W402','W403'),('bad status','NOT RUN','ok'),('missing ID','W001',''),('unknown repeat outcome','BLOCKED |','DONE |'),('wrong delimiter in repeat','BLOCKED |','BLOCKED -'),('control character','record','rec\tord'),('formula','Synthetic','=Test'),('blank observation','"Synthetic validator record, no application observed"',''),('trailing column','W403,','W403,,other')]:
  value=data.replace(x.encode(),y.encode(),1)
  assert value!=data
  run(name,value)
 run('invalid UTF-8',data.replace(b'Synthetic',b'\xff',1))
 template.write_bytes(original+b'\n')
 run('template changed',data)
print(json.dumps(e,indent=2))
