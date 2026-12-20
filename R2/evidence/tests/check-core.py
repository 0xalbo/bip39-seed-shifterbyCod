"""Run in results to verify the outcome of each recorded packaged R2 test family."""
from pathlib import Path
import json,sys
if not __debug__: raise SystemExit("Run without -O")
def get(n):
 root=Path('.') if n=='integrity' else Path(directory)
 if n.startswith('launch-firefox'): root=Path('regression-firefox')
 return json.loads((root/(n+'.json')).read_text())
directory='regression'
def count(row):
 assert row and all(v is True for v in row.values()),[k for k,v in row.items() if v is not True]
 return len(row)
def clean(d,keys):
 for key in keys.split():assert d[key]==0,(key,d[key])
integrity=get('integrity')
for r,p,n,qty,ni in [('Flexible-Dice','flexible',37,268,382)]:
 d=integrity
 assert d['sha256']=='9d656a97815ae1042e230f423046155829d7aafbc28654ab80c831e212052e35' and d['newBuildIdentical']
 assert d['members']==258 and d['pins']==257 and len(d['editions'])==3 and all(e['equal'] and e['pins']==83 for e in d['editions'].values())
 assert all(not (e['unpinned'] or e['missing'] or e['externalTags']) and e['none'] and e['connectNone'] for e in d['html'].values())
 for suite,k,expected,nrows in [('imports','tests',ni,12),('pc05','tests',150,6),('pc07','checks',114,6)]:
  m=get(suite+'-'+r)
  assert len(m['rows'])==nrows and all(x['complete'] for x in m['rows'])
  assert sum(count(x[k]) for x in m['rows'])==expected==m['passed']
  assert not any(m.get(sk) for sk in ['errors','external','exceptions','sockets'])
 print(r,'focused OK')
 for pre in ['launch-chromium-','launch-firefox-','guarded-launch-webkit-']:
  l=get(pre+r)
  assert len(l['rows'])==19 and len(l['trips'])==3 and all(e['edition'] and e['expert'] for e in l['trips'])
  assert all(x['sha256']==d['fileHashes'][x['s']] and len(x['probes'])==2 and all(v['theme']==v['requested'] and v['words'] and v['scroll']<=v['width'] for v in x['probes']) for x in l['rows'])
  clean(l,'external cspErrors exceptions sockets')
 a=get('function/'+r+'-restore')['editions']
 assert sum(count(e['tests']) for e in a.values())==qty
 assert sum(e['rowsMatching'] for e in a.values())==194 and all(e['rowsCompared']==e['rowsMatching'] and e['complete'] and not e['failed'] for e in a.values())
 for e in a.values():clean(e,'externalRequests pageErrors unexpectedActions')
 s=get('shift/'+r+'-chromium')
 assert sum(count(x['tests']) for x in s['rows'])==426
 assert all(row['blankField']['required'] and row['blankField']['blocked'] and row['blankField']['prompt'] and row['blankField']['ariaInvalid']!='false' for row in s['rows'])
 assert all(row['asciiAccepted'] and not row['showsUnicode'] and not row['unicodeAccepted'] and row['unicodePrompts'] for row in get('shift/'+r+'-notation')['rows'])
 clean(s['totals'],'exceptions nonlocal ws')
 st=get('state-'+r)
 assert len(st['rows'])==6 and all(x['editPreserved'] and x['freshEntryClean'] and x['complete'] for x in st['rows'])
 assert all(v['scroll']<=v['width'] for x in st['rows'] for v in x['layout'].values())
 clean(st,'errors external')
 pr=get('privacy/'+p+'-chromium')
 assert len(pr['runs'])==19 and sum(e['storageSamples'] for e in pr['runs'])==43
 assert sum(e['events']['clipboardWrites'] for e in pr['runs'])==6
 for e in pr['runs']:
  clean(e['events'],'externalAttempts errors clipboardReads hardwareRequests downloads dialogs storageWrites')
  assert not e.get('incomplete') and not e.get('nonemptyStorage')
  for k,v in e.items():
   if type(v)==bool:
    excepted=k in ['resumeRestoreIsPlain','escapeLeavesLegacyWords','resumeLegacyWordsVisible','manualCopyAreaOnResume'] or (k=='passToggle' and e['page'].startswith('B2'))
    assert v!=excepted,(e['page'],k,v)
 i=get('import-'+r)
 assert len(i['formChecks'])==6
 clean(i,'errors external')
 for el in i['formChecks']:
  assert el['completed'] and not el['unpaired']['claimedConfirmed'] and el['unpaired']['generateBlocked']
  assert len(el['cases'])==5
  for step in el['cases']:
   assert step['before']==[55,55] and step['enabled'] and step['matches']
   if step['kind'] in ['valid','recovery','valid-with-BOM']:assert step['after']==[55,0] and not step['alert']
   else: assert step['after']==[55,55] and step['alert'] and not step['canFinish']
 cmp=get('dice/comparison-'+r)
 assert cmp['sha256']==d['fileHashes'][cmp['file']] and not any(cmp['events'].values())
 assert cmp['facts']['restore_dice']==(r=='Flexible-Dice') and cmp['facts']['mismatch_prevents_generation']
 print(r,'input and privacy OK')
 data=get('conversion-'+r)
 assert len(data['results'])==n and all(e['hidden'] and e['matches'] and e['cleared'] for e in data['results'])
 clean(data,'errors external')
 for b in ['B2','B3','B4']:
  w=get('watch/'+r+'-'+b)
  assert count(w['checks'])==34 and w['rowsCompared']==121
  clean(w,'network sockets exceptions')
 print(r,'reference checks OK')
ss=get('split/results')
assert sum(count(z['checks']) for z in ss.values())==90 and sum(z['recovered'] for z in ss.values())==12
for z in ss.values():clean(z,'errors external')
g=get('guides/checks')
assert len(g['rows'])==6 and all(x['screen320'] and x['screen1280'] and x['A4']['ok'] and x['Letter']['ok'] for x in g['rows'])
clean(g,'requestsBlocked errors')
q=get('dice/dice-Flexible')
assert count(q['checks'])==q['passed']==239 and not q['failed'] and not q['unfinished'] and not any(q['events'].values())
assert q['sha256']==d['fileHashes'][q['file']]
q=get('results')
assert count(q['checks'])==q['passed']==26 and not q['failures'] and q['sha256']==d['fileHashes']['B4/release/expert.html']
clean(q,'errors external sockets')
hs=get('hist-out/summary')
assert hs['archive']==d['sha256'] and len(hs['suites'])==6
assert all(t['passed'] and t['expected']==t['checks'] for t in hs['suites'].values())

assert sum(t['checks'] for t in hs['suites'].values())==265
for directory in ('regression-firefox','targeted'):
 for suite,k,expected,nrows in [('imports','tests',ni,12),('pc05','tests',150,6),('pc07','checks',114,6)]:
  m=get(suite+'-'+r)
  assert len(m['rows'])==nrows and all(x['complete'] for x in m['rows'])
  assert sum(count(x[k]) for x in m['rows'])==expected==m['passed']
  assert not any(m.get(sk) for sk in ['errors','external','exceptions','sockets'])
 q=get('results')
 assert count(q['checks'])==26 and not q['failures']
 clean(q,'errors external sockets')
directory='regression-firefox'
if directory:
 s=get('shift/'+r+'-firefox')
 assert sum(count(x['tests']) for x in s['rows'])==426
 assert all(row['blankField']['required'] and row['blankField']['blocked'] and row['blankField']['prompt'] and row['blankField']['ariaInvalid']!='false' for row in s['rows'])
 pr=get('privacy/'+p+'-firefox')
 assert len(pr['runs'])==19 and sum(e['storageSamples'] for e in pr['runs'])==43
 assert sum(e['events']['clipboardWrites'] for e in pr['runs'])==6
 for e in pr['runs']:
  clean(e['events'],'externalAttempts errors clipboardReads hardwareRequests downloads dialogs storageWrites')
  assert not e.get('incomplete') and not e.get('nonemptyStorage')
  for k,v in e.items():
   if type(v)==bool:
    excepted=k in ['resumeRestoreIsPlain','escapeLeavesLegacyWords','resumeLegacyWordsVisible','manualCopyAreaOnResume'] or (k=='passToggle' and e['page'].startswith('B2'))
    assert v!=excepted,(e['page'],k,v)
 for b in ['B2','B3','B4']:
  w=get('watch/'+r+'-'+b)
  assert count(w['checks'])==34 and w['rowsCompared']==121
  clean(w,'network sockets exceptions')
 print(r,'reference checks OK')
ss=get('split/results')
assert sum(count(z['checks']) for z in ss.values())==90 and sum(z['recovered'] for z in ss.values())==12
for z in ss.values():clean(z,'errors external')
g=get('guides/checks')
assert len(g['rows'])==6 and all(x['screen320'] and x['screen1280'] and x['A4']['ok'] and x['Letter']['ok'] for x in g['rows'])
clean(g,'requestsBlocked errors')

directory='.'
idle=get('idle')
assert len(idle['rows'])==12 and all(row['passed'] for row in idle['rows'])
clean(idle,'errors external')
tabs=get('visibility-real')
assert len(tabs['rows'])==18 and all(row[k] is True for row in tabs['rows'] for k in ('loaded','revealed','hidden','covered','restored','masked'))
clean(tabs['events'],'unexpected exceptions sockets')
for path in ('net-c2','net-f','tab-c'):
 obs=get(path)
 clean(obs,'externalAttempts externalResponses blocked sockets prompts downloads permissions loggedCanary exceptions consoleErrors')
 assert len(obs['rows'])==19 and sum(len(v['states']) for v in obs['rows'])==81
 for row in obs['rows']:
  assert 'failure' not in row
  count(row['checks'])
  for z in row['states']:
   assert all(z[k] is True for k in ('offline','historyNull','clean','routesOnly'))
   assert all(z[k] in (0,'InvalidStateError','SecurityError','TypeError') for k in ('storage','cookies','databases','caches','serviceWorkers'))
for path in ('more-c','more-f'):
 f=get(path)
 clean(f,'errors external sockets downloads')
 assert sum(count(row['checks']) for row in f['rows'])==87
print('Core R2 results agree with the expected counts.')
