"""Use Python 3.12, assertions enabled. Run against reviewed R2 and R3 extractions."""
import json,sys,hashlib,collections
from pathlib import Path
if not __debug__: raise SystemExit('Assertions required')
old,new,outputs=map(Path,sys.argv[1:])
def report(file):
 d=json.loads((outputs/file).read_text(encoding='utf-8'))
 assert not any(d.get(k) for k in ('external','errors','sockets','issue','interrupted'))
 assert len(d['rows'])==9 and all(x.get('complete') for x in d['rows'])
 assert len({(x['ed'],x['form']) for x in d['rows']})==9
 return d
def hashcheck(row,root):
 p=root/row['ed']/'release'/(row['form']+'.html')
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
def baseline(engine,where):
 d=report((('R2-serial-' if engine=='firefox' else 'R2-env-') if where==old else ('iso-serial-' if engine=='firefox' else 'iso-')) +engine+'.json')
 r={}
 for x in d['rows']:
  if where==old:hashcheck(x,where)
  for c in x['checks']:
   a=r.setdefault(c['s'],[0,0,0,0,0])
   a[0]+=1
   for i,t in enumerate(['t0','t500','t1250'],1):a[i]+=int(c[t]['body'])
   a[4]+=int(c['t1250']['named'] and c['t1250']['usable'])
 return r
def packaged(engine):
 d=report('final-'+engine+'.json')
 totals=collections.Counter()
 times=[[],[],[]]
 for x in d['rows']:
  hashcheck(x,new)
  assert not x.get('interrupted')
  totals['observations']+=len(x['checks'])
  totals['passed']+=sum(x['checks'].values())
  for c in x['cases']:
   if 'samples' in c:
    totals['resume']+=1
    assert len(c['samples'])==3
    if c['label'].endswith('-hide'):totals['qrResume']+=1
    for i,obs in enumerate(c['samples']):
     times[i].append(obs['at'])
     totals['body']+=int(obs['body'])
     totals['safeButton']+=int(obs['named'] and obs['usable'] and obs['onScreen'] and obs['role']=='button')
    totals['tab']+=int(not c['next']['body'])
    totals['reverse']+=int(not c['previous']['body'])
    totals['forwardBack']+=int(c['returned'])
    totals['reverseBack']+=int(c['back'])
   if 'direct' in c:
    totals['direct']+=1
    v=c['direct'];totals['directSafe']+=int(v['named'] and v['usable'] and not v['body'])
   totals['tabRedirect']+=sum(1 for k in c if k.endswith('KeyboardFallback'))
  totals['warn']+=sum(k.endswith('warning focus') for k in x['checks'])
  totals['reveal']+=sum(k.endswith('reveal focus') for k in x['checks'])
 return {'version':d['version'],'elapsedMs':[[min(i),max(i)]for i in times],'totals':totals}
summary={e:{'R2':baseline(e,old),'isolated':baseline(e,None),'packaged':packaged(e)}for e in ('chromium','webkit','firefox')}
print(json.dumps(summary,indent=2))
