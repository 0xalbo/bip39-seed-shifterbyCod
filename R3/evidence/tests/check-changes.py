"""Reconcile the three new suites against the retrieved application digests.
Run from R3/evidence/results with assertions on. Keep deliberate first failures visible.
"""
from pathlib import Path
import json
from itertools import product
if not __debug__: raise SystemExit("Assertions required")
def load(name):
 return json.loads(Path(name+'.json').read_text(encoding='utf8'))
hashes=load('integrity')['fileHashes']
forms=set(product(('B2','B3','B4'),('expert','workbench')))
def inspect(path,n):
 d=load(path)
 assert not any(d.get(k) for k in ('external','exceptions','errors','blocked','interruptions','sockets')),path
 assert len(d['rows'])==n,path
 rows=d['rows']
 for r in rows:
  f=r.get('ed',r.get('edition'))+'/release/'+r['form']+'.html'
  assert hashes[f]==r.get('sha256',r.get('digest')) and r.get('complete', True), (path,f)
 return rows
def count(rows,field):
 checks=[x for r in rows for x in r[field].values()]
 assert all(v is True for v in checks)
 return len(checks)
for engine in ['chromium','firefox','webkit']:
 x=inspect('digital/packaged-matrix-'+engine,6)
 assert {(r['ed'],r['form']) for r in x}==forms
 assert count(x,'tests')==503 and sum(r['ax'] for r in x)==290 and sum(r['configs'] for r in x)==37
 for form in ('combined','standalone'):
  w=inspect('digital/packaged-wall-'+engine+'-'+form,6)
  assert count(w,'checks')==102 and {(r['ed'],r['form']) for r in w}==forms
  assert all(r['timestamps']['masked']==r['timestamps']['closed'] for r in w)
 a=inspect('digital/packaged-flex-'+engine,1)[0]['tests']
 assert len(a)==108 and [name for name,v in a.items() if v]==[name for name in a if not name.endswith(' method')]
 assert sum(not x for x in a.values())==12
 assert count(inspect('digital/packaged-flex-repeat-'+engine,1),'tests')==120
 t=inspect('focus/final-'+engine,9)
 assert count(t,'checks')==2508
 assert {(r['ed'],r['form']) for r in t}==forms|{(ed,'watch-only') for ed,_ in forms}
 f=load('focus/summary')[engine]['packaged']['totals']
 assert f['body']==f['tabRedirect']==0 and f['resume']==f['tab']==f['reverse']==f['forwardBack']==f['reverseBack']==132
 assert f['safeButton']==396 and f['directSafe']==108 and f['qrResume']==36
 y=inspect('secondary/extra-final-'+engine,144)
 assert {(r['edition'],r['form']) for r in y}==forms
 assert len({(r['edition'],r['form'],r['method'],r['field'],r['scenario']) for r in y})==144
 print(engine,'digital, focus and both entry reviews reconciled')
for name,status,n in [('chrome-visibility','PASS',24),('tabs-firefox','BLOCKED',12),('tabs-webkit','BLOCKED',12)]:
 obs=[z for r in load('digital/packaged-'+name)['rows'] for z in r['observations']]
 assert len(obs)==n and all(o['status']==status for o in obs)
 if status=='PASS':assert all(o['away'] and o['cover'] and o['returned'] and o['retired'] and o['privateAx'] for o in obs)
 else:assert all(o['syntheticBlur'] for o in obs)
 print(name,n,status)
for suffix,target in [('',23),('-repeat',24)]:
 r=inspect('secondary/manual-elapsed'+suffix,24)
 assert sum(x['pass'] for x in r)==target and all(x['clean'] and x['draftRetained'] for x in r)
 if not suffix:assert [(x['edition'],x['form'],x['method'],x['field']) for x in r if not x['pass']]==[('B3','workbench','hybrid','first')]
 print('Timed entries',target,'of 24',min(x['retiredMs'] for x in r),max(x['retiredMs'] for x in r))
