"""Optional one-pass repeat for timing outliers in the standalone probes."""
import sys,json,hashlib
from pathlib import Path
if not __debug__:raise SystemExit('Assertions required')
out,standalone=map(Path,sys.argv[1:3])
reporting=len(sys.argv)>3 and sys.argv[3]=='summary'
result={}
for engine in ('chromium','webkit','firefox'):
 d=json.loads((out/('standalone-'+engine+'.json')).read_text(encoding='utf-8'))
 assert len(d['rows'])==9
 plan={};late={}
 for row in d['rows']:
  assert row.get('complete')
  key=row['ed']+':'+row['form']
  selected=set()
  for c in row['cases']:
   if any(s['at']>target+200 for s,target in zip(c['samples'],(0,500,1250))):
    late[key+':'+c['label']]=[s['at'] for s in c['samples']]
    selected.add(c['label'])
  if 'repeated' in selected:selected.add('public')
  if row['form']!='watch-only' and selected & {'empty-after-mode-change','derive-then-escape'}:
   selected.update(('empty-after-mode-change','derive-then-escape'))
  plan[key]=sorted(selected)
 if not reporting:
  result[engine]=plan
  continue
 if not late:
  result[engine]={'late':{}}
  continue
 redo=json.loads((out/('extra-'+engine+'.json')).read_text(encoding='utf-8'))
 assert redo['engine']==engine and redo['phase']=='standalone-timing'
 assert not any(redo.get(k) for k in ('interrupted','external','errors','sockets'))
 replay={};checks=passed=0
 for row in redo['rows']:
  key=row['ed']+':'+row['form']
  assert row.get('complete') and set(plan[key])=={c['label'] for c in row['cases']}
  data=standalone/row['ed']/'release'/(row['form']+'.html')
  assert hashlib.sha256(data.read_bytes()).hexdigest()==row['sha256']
  checks+=len(row['checks'])
  passed+=sum(row['checks'].values())
  for c in row['cases']:
   replay[key+':'+c['label']]=[s['at'] for s in c['samples']]
 assert set(late).issubset(replay)
 result[engine]={'late':late,'repeat':replay,'checks':checks,'passed':passed}
print(json.dumps(result,indent=2))
