"""Compare combined and standalone timed focus observations. Never substitute a result silently."""
import json,sys,hashlib
from pathlib import Path
if not __debug__:raise SystemExit('Assertions required')
out,standalone=map(Path,sys.argv[1:])
def read(name):return json.loads((out/name).read_text(encoding='utf-8'))
plan=read('selection.json')
stats={}
def delay(row):
 target=(0,500,1250)
 assert len(row['samples'])==3
 return any(s['at']>d+200 for s,d in zip(row['samples'],target))
def timeRange(cases):
 return [[min(window),max(window)] for window in zip(*[[s['at'] for s in c['samples']] for c in cases.values()])]
def assemble(file,kind):
 report=read(file)
 assert report['engine']==engine and report['phase']==kind and len(report['rows'])==9
 assert not any(report.get(i) for i in ('external','sockets','errors','interrupted'))
 checks=passed=0
 c={}
 for row in report['rows']:
  page=row['ed']+':'+row['form']
  assert row.get('complete')
  if kind=='standalone-timing':
   assert set(plan[engine][page])=={r['label'] for r in row['cases']}
   data=(standalone/row['ed']/'release'/(row['form']+'.html')).read_bytes()
   assert hashlib.sha256(data).hexdigest()==row['sha256']
  checks+=len(row['checks'])
  passed+=sum(row['checks'].values())
  for case in row['cases']:
   if 'samples' not in case:continue
   k=page+':'+case['label']
   assert k not in c
   c[k]=case
 return c,{'cases':len(c),'checks':checks,'passed':passed,'delayed':sum(map(delay,c.values())),'elapsedMs':timeRange(c)}
for engine in ('chromium','webkit','firefox'):
 first,initial=assemble('final-'+engine+'.json','wall-clock')
 other,repeat=assemble('standalone-'+engine+'.json','standalone-timing')
 late={key for key,value in first.items() if delay(value)}
 assert late.issubset(other)
 assert all(k in first or k.endswith((":word-choice",":word-edit")) for k in other)
 stats[engine]={
  'combined':initial,'standalone':repeat,
  'combinedLateAlsoLateOnStandalone':sorted(key for key in late if delay(other[key])),
  'standaloneLateIncludingAdditionalControls':sorted(key for key,value in other.items() if delay(value)),
 }
print(json.dumps(stats,indent=2))
