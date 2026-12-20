"""Reconcile the developer evidence map. Preserves independent inventory and prior results.
First run the individual suite validators and review attempt notes. Row mapping expresses
developer judgments within the Linux scope, never independent Windows observations.
"""
import csv,json,sys
from pathlib import Path
from collections import Counter
if not __debug__:raise SystemExit('Assertions required')
ev=Path(__file__).resolve().parents[1]
r=ev/'results'
project=ev.parent.parent
dest=Path(sys.argv[1])
def read(path):
 with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(name,entries):
 with (dest/name).open('x',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=list(entries[0]),lineterminator='\n')
  w.writeheader()
  w.writerows(entries)
rows=read(ev.parent/'windows/COVERAGE.csv')
prior=read(project/'R2/windows/results/20261220T032313Z/COVERAGE.csv')
broad={x['ID']:x for x in read(r/'broad/assignment-links.csv')}
assert len(rows)==403 and len(prior)==361 and len(broad)==306
keys=['Case','Edition','Surface','Browser']
def identity(row):
 return tuple(row[k] for k in keys)
assert len(set(map(identity,rows)))==403
assert list(map(identity,rows[:361]))==list(map(identity,prior))
assert all(x['Status']=='NOT RUN' and not(x['Observed'] or x['Repeat'] or x['Evidence']) for x in rows)
assert all(x['Evidence']==f'W{i:03d}' for i,x in enumerate(prior,1))
assert Counter(x['Browser'] for x in rows)=={'Static':13,'Edge':195,'Brave':195}
assert Counter(x['Edition'] for x in rows)=={'B2':130,'B3':131,'B4':142}
assert Counter(x['Case'] for x in rows[361:])=={'R3-RESUME-FOCUS':18,'R3-DIGITAL-COPY':12,'R3-ENTRY-COPY':12}
index=[]
notes={
 'GUIDE-01':'Guide and simulated print layouts. Windows preview pending.',
 'GUIDE-02':'Wallet record and simulated print layouts. Windows preview pending.',
 'SPLIT-02':'Local QR and split presentation checks. Windows preview pending.',
 'SESSION-01':'Cleanup, with shared Chromium elapsed and actual visibility controls.',
 'R2-DIGITAL-MASK':'Primary record and last face covered. Chrome actual tab control.',
 'R2-SPLIT-01':'Disclosures and independent re-reveal. Chrome actual tab control.',
 'R2-ROLL-01':'Import during review. Two repetitions per mode.',
 'R2-REST-01':'Classic instructions and recovery comparisons.',
 'R2-REST-CONTROL-01':'Newer comparisons including nonconsecutive references.',
 'PC-01':'Failed replacement gate and recovery.',
 'PC-02':'Recovery shortcut and Home distinction.',
 'PC-03':'Confirmation count based on equality.',
 'PC-04':'UTF-8 markers and invalid files.',
 'PC-05':'Concealment, direct QR dismissal and cover.',
 'PC-06':'Short input caution and recovery thresholds.',
 'PC-07':'ASCII shift controls, limits and accessible hint.'}
for i,row in enumerate(rows,1):
 key=f'W{i:03d}'
 case,ed,surface,slot=identity(row)
 group2=slot=='Edge'
 engine='firefox' if group2 else 'chromium'
 lane='Linux '+('Firefox 155' if group2 else 'Chromium 153')
 net='net-f.json' if group2 else 'net-c.json'
 nav='nav-w.json' if group2 else 'nav-c.json'
 focus='focus/final-'+engine+'.json'
 matrix='digital/packaged-matrix-'+engine+'.json'
 vis='digital/packaged-chrome-visibility.json'
 css='visual/VISUAL-RESULTS.md'
 first=final='PASS'
 repeat=''
 if key in broad:
  rec=broad[key]
  assert identity(rec)==identity(row)
  first,final,repeat=rec['First'],rec['Final'],rec['Repeat']
  lane=rec['Engine']
  files=['broad/'+p for p in rec['Evidence'].split(' | ')]
  if rec['Standalone']:files+=['broad/'+p for p in rec['Standalone'].split(' | ')]
  note=notes.get(case,case+' checks in the cited broad reports.')
  if case in ('R2-DIGITAL-MASK','R2-SPLIT-01','SESSION-01','PC-05'):
   files+=['visibility-real.json','idle.json']
  if case in ('GUIDE-01','GUIDE-02','SPLIT-02'):files+=[css]
  if case in ('REST-03','R2-REST-01','R2-REST-CONTROL-01'):
   files+=['secondary/validation.txt']
  if case=='R2-DIGITAL-MASK':files.extend([matrix,vis])
 elif slot=='Static':
  lane='Static review'
  files=['integrity.json','dependencies.json','static.json','../REVIEW.md']
  note={
   'SRC-01':'Archive contents and notices. Pre-bundle provenance unavailable.',
   'SRC-02':'Script and style hashes, generated workers and local boundaries.',
   'SRC-03':'Reviewed display lifetime, cleanup and persistence limits.',
   'SRC-04':'Restricted gates reviewed statically. No restricted runtime.',
   'LITE-01':'Reviewed Lite capability boundary. No signing or device claim.'}[case]
  if case=='SRC-03':files+=[matrix,'net-c.json','net-f.json','restart.json','digital/detached-final.json','digital/detached-gc-combined.json']
 elif case in ('ZIP-01','WIN-01'):
  lane='Linux WebKit 26.6' if group2 else lane
  files=[nav,'integrity.json']
  note='Both installation paths, local links, navigation and ZIP bytes.'
  if case=='WIN-01':
   first=final='BLOCKED'
   note='Unicode path tested on Linux. Native Windows launch still required.'
 elif case in ('WIN-02','WIN-03','NET-01'):
  first=final='BLOCKED'
  if case=='NET-01':
   files=[net,'tab-c.json','restart.json','static.json']
   note='No physical disconnection or system-level DNS and connection attribution.'
  else:
   files=[css,'visual/summary.json',focus]
   note='Live Narrator and exhaustive Windows traversal unavailable.' if case=='WIN-02' else 'Direct menu zoom and independent Windows scale changes unavailable.'
 elif case in ('R2-AX-01','R3-RESUME-FOCUS'):
  files=[focus,'focus/standalone-'+engine+'.json','focus/summary.json','../tests/focus/README.md']
  note='Direct QR handling and keyboard return on Resume.' if case=='R2-AX-01' else 'Keyboard recovery, continued concealment, Tab and reverse Tab.'
 elif case=='R3-DIGITAL-COPY':
  files=[matrix,vis]+['digital/packaged-wall-'+engine+'-'+pkg+'.json' for pkg in ['combined','standalone']]
  note='Deadline, delayed writes, accessibility and trusted Chrome visibility.'
  if group2:
   files.extend(['digital/packaged-tabs-firefox.json','digital/packaged-tabs-webkit.json'])
   first=final='BLOCKED'
   note='Copy and clock probes completed. No trusted tab switch on Firefox or WebKit.'
  if ed=='B4' and surface=='Expert':
   files+=['digital/packaged-flex-'+engine+'.json','digital/packaged-flex-repeat-'+engine+'.json']
   first='FAIL'
   note='Initial standalone method-change test assumed visible history after a prior mask.'
   repeat='Post-mask coverage and fresh recovery passed. '+('Trusted tab transition still unavailable.' if group2 else 'Chrome tab and minimize passed.')
 elif case=='R3-ENTRY-COPY':
  files=['secondary/extra-final-'+engine+'.json','secondary/manual-elapsed.json','secondary/manual-elapsed-repeat.json','secondary/ATTEMPTS.md']
  note='Physical and hybrid review expiry, delayed denial, edits and cancellation.'
  if group2:
   files+=['secondary/extra-final-firefox-initial.json']
   first='BLOCKED'
   note='Firefox startup blocked before any review case.'
   repeat='Same tests on isolated runner. Shared Chromium elapsed control.'
  elif ed=='B3' and surface=='Workbench':
   first='FAIL'
   note='Hybrid first review retired at 31.579 seconds outside the 31.5 second test limit.'
   repeat='Unchanged rerun retired at 30.006 seconds. Scheduling cause unproven.'
  else:repeat='Second Chromium elapsed series confirmed retirement.'
 else:raise AssertionError(key)
 assert all((r/f).is_file() for f in files),(key,files)
 assert first in ('PASS','FAIL','BLOCKED') and final in ('PASS','FAIL','BLOCKED')
 if first!=final:assert repeat
 row.update(Status=first,Observed=lane+'. '+note,Evidence=key,Repeat=final+' | '+repeat if repeat else '')
 index.append(dict(ID=key,Case=case,Edition=ed,Surface=surface,WindowsTarget=slot,DeveloperScope=lane,First=first,Final=final,Reports=' | '.join(dict.fromkeys(files))))
dest.mkdir(parents=True,exist_ok=False)
write('DEVELOPER-COVERAGE.csv',rows)
write('EVIDENCE-INDEX.csv',index)
for subset in [index,index[:361],index[361:]]+[[i for i in index if i['Edition']==e] for e in ['B2','B3','B4']]:
 print(len(subset),*(dict(Counter(i[k] for i in subset)) for k in ('First','Final')))
