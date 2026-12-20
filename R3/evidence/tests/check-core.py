"""Validate final structured reports from tests/checks. Run in the results folder."""
from pathlib import Path
import hashlib,json,collections
if not __debug__:raise SystemExit('Assertions required')
def read(file):
 return json.loads(Path(file+'.json').read_bytes())
integrity=read('integrity')
assert integrity['members']==258 and integrity['pins']==257 and len(integrity['changed'])==30
assert integrity['newBuildIdentical'] and integrity['launcherDigests']==252
assert sum(h['scriptsStyles'] for h in integrity['html'].values())==48
assert all(h['pins']==h['scriptsStyles'] and h['none'] and h['connectNone'] and not any(h[k] for k in ('externalTags','missing','unpinned')) for h in integrity['html'].values())
s=read('static')
assert len(s['files'])==19 and s['totalWorkers']==s['unchangedWorkers']==23 and s['functions']==26988 and s['blocks']==48
assert all(not q['flagged'] for q in s['files'].values())
notices=read('dependencies')
assert len(notices['labels'])==24 and [row['count'] for row in notices['editions'].values()]==[75]*3
for name in ['net-c','net-f','tab-c']:
 d=read(name)
 assert not any(d[k] for k in ('externalAttempts','externalResponses','blocked','sockets','prompts','downloads','permissions','loggedCanary','exceptions','consoleErrors'))
 assert set(row['file'] for row in d['rows'])==set(s['files'])
 assert all('failure' not in r and r['checks'] and all(r['checks'].values()) for r in d['rows'])
 states=[a for row in d['rows'] for a in row['states']]
 assert len(states)==81 and all(a['offline'] and a['clean'] and a['historyNull'] and a['routesOnly'] for a in states)
 assert all(all(a[k]==0 for k in ('storage','cookies','databases','caches')) for a in states)
 print(name, len(states),'service worker observations',dict(collections.Counter(a['serviceWorkers'] for a in states)), 'true tab events',sum(bool(r.get('tabHidden')) for r in d['rows']))
t=read('visibility-real')
assert not any(t['events'].values())
assert len(t['rows'])==18 and all(all(r[k] for k in ('loaded','revealed','hidden','covered','restored','masked')) for r in t['rows'])
r=read('restart')
assert not any(r[k] for k in ('network','websockets','exceptions','clipboard'))
assert 'failure' not in r and len(r['rows'])==18 and all(q['passChecks'] for q in r['rows'])
print('Visibility and clean-profile restart checked')
for name in ['nav-c','nav-w']:
 d=read(name)
 assert not any(d[k] for k in ('external','exceptions','sockets','interrupted','csp'))
 home,*eds=d['rows']
 assert all(home['checks'].values())
 assert collections.Counter(x['file'] for x in home['archives'])=={'B3/Lite.zip':2,'B2/Classic.zip':2,'B4/Pro.zip':2} and all(x['match'] and x['name'] for x in home['archives'])
 assert len(eds)==6 and all(x['theme'] and x['version'] and len(x['targets'])==6 for x in eds)
 targets=[t for x in eds for t in x['targets']]
 assert all(all(t[k] for k in ('focus','title','theme','reload','back','forward','returned')) for t in targets)
 assert len([t for t in targets if t.get('clear') and t.get('publicWatch')])==6
 print(name,len(targets),'navigation checks',len(home['archives']),'download links')
d=read('idle')
assert d['type']=='wall clock' and not (d['errors'] or d['external']) and len(d['rows'])==12
assert all(r['passed'] and len(r['observations'])==11 for r in d['rows'])
for index,r in enumerate(d['rows']):
 for a in r['observations'][2:]:
  ms=a['elapsedMs']
  assert (a['label']<600)==(ms<600000) and (a['label']<900)==(ms<900000)
  assert a['foreground'] and a['cover']==(600000<=ms<900000) and a['expired']==(ms>=900000)
for sec in (594,606,894,906):
 stamps=[a['elapsedMs'] for r in d['rows'] for a in r['observations'] if a['label']==sec]
 print(sec,min(stamps),max(stamps))
print('Core evidence consistent')
