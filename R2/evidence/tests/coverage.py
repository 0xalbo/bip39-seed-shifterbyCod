"""Developer adjudication index. Reads immutable evidence. Writes new files into a NEW directory.
The assignment Browser field is the intended Windows target, never a claim of native execution.
Run the per-suite validators first. This crosswalk records review judgments, not machine verdicts."""
from pathlib import Path
from collections import Counter
import sys,json,csv
base=Path(__file__).resolve().parents[1]
root=base/'results'
template=base.parent/'windows/COVERAGE.csv'
project=base.parent.parent
prior=project/'R1/windows/results/20261220T014456Z/COVERAGE.csv'
dst=Path(sys.argv[1])
if not __debug__:raise SystemExit('Assertions required')
def read(path):
 with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
rows=read(template)
old=read(prior)
assert len(rows)==361 and len(old)==301
keys=list(rows[0])[:4]
assert all([a[k] for k in keys]==[b[k] for k in keys] for a,b in zip(rows,old))
assert all(r['Status']=='NOT RUN' for r in rows)
assert len(set(tuple(r[k] for k in keys) for r in rows))==len(rows)
dst.mkdir(parents=True,exist_ok=False)
records=[]
for i,r in enumerate(rows,1):
 case,ed,form,slot=(r[k] for k in keys)
 second=slot=='Edge'
 e='firefox' if second else 'chromium'
 version='Firefox 155' if second else 'Chromium 153'
 q='regression-firefox/' if second else 'regression/'
 eng='webkit' if second else 'chromium'
 web='WebKit 26.6' if second else 'Chromium 153'
 nav='access/package-'+eng+'-navigate'+('-proxy' if second else '')+'.json'
 qr='full/qr-R2-'+e+('-2' if second else '-1')+'.json'
 make=qr.replace('qr-','make-')
 ext='more-'+('f' if second else 'c')+'.json'
 net='net-'+('f' if second else 'c2')+'.json'
 split='split/'+('isolated-firefox' if second else 'final-chromium')+'.json'
 pair='rest/06-r2-pairs.json'
 ref='rest/09-r2-reference.json'
 watch=q+'watch/Flexible-Dice-'+ed+'.json'
 wc=q+'shift/Flexible-Dice-'+e+'.json'
 imports=q+'imports-Flexible-Dice.json'
 guide=q+'guides/checks.json'
 layout='access/package-'+eng+'-layout.json'
 dlg='access/package-'+eng+'-dialogs-'+('proxy' if second else 'repeat')+'.json'
 common='integrity.json'
 index={
 'SRC-01':('Package identity, guide and notices checked. Original dependency lock unavailable.',common,'dependencies.json'),
 'SRC-02':('Reviewed inline code and computed worker strings. CSP matches.',common,'static.json'),
 'SRC-03':('Reviewed state transitions and disclosure lifetimes. No persistence found in tested flows.','static.json','net-c2.json','net-f.json','visibility-real.json'),
 'SRC-04':('Reviewed restricted feature gates statically. No restricted execution.','static.json','../REVIEW.md'),
 'ZIP-01':('Navigation and edition downloads matched both trees.',nav,common),
 'WIN-01':('Unicode file paths and local navigation passed on Linux. Windows file policy and shell unavailable.',nav,'access/package-pages.json'),
 'WIN-02':('Layout, focus and dialog samples recorded. No live Narrator or exhaustive Windows keyboard run.',layout,dlg),
 'WIN-03':('Effective layout and pixel density sampled. Native zoom and Windows scaling unavailable.',layout,dlg),
 'NET-01':('Offline browser probes recorded. Host disconnection and machine traffic unverified.',net,'tab-c.json'),
 'GUIDE-01':('Recovery guide content, warnings and simulated A4 and Letter layouts checked.',guide,ext),
 'GUIDE-02':('Wallet record controls, blank content and both print sizes checked in CSS.',guide),
 'WATCH-01':('Compared full public rows, ranges and boundaries.',watch),
 'WATCH-02':('Public formats, invalid cases, stale state and public exports exercised.',watch,net,ext),
 'MODE-01':('Mode switches and private entry exercised with public samples.',ext,q+'pc05-Flexible-Dice.json',nav),
 'MAKE-01':('Generation checksums, sources and reference comparisons matched.',make),
 'MAKE-02':('Roll controls, validation, replacement, review and restart checked.','roll/roll-packaged.json','roll/digital-packaged.json',make),
 'WORDS-01':('English list, numbering, malformed input and word modes checked.',wc,ref),
 'REST-01':('Supported recovery formats, invalid cases and passphrases checked.',ref),
 'REST-02':('Supported profiles and boundary results matched independent references.',ref,'rest/08-r2-limits.json'),
 'REST-03':('Trusted and rehearsal pair behavior matched the guide.',pair),
 'EXP-01':('Public exploration, profile paths and error handling checked.',ref,'rest/08-r2-limits.json'),
 'SPLIT-01':('Public splits and reconstruction matched independent checks.',split),
 'SPLIT-02':('Advanced local QR and share presentation paths exercised. Native print dialog still pending.',split,'split/advanced-firefox.json',dlg),
 'SHIFT-01':('Signed shifts, words, inverse, ruler and identity checks passed.',wc,ext),
 'QR-01':('Supported round trips and image controls passed.',qr),
 'SESSION-01':('Session cleanup and clipboard checks passed. Shared Chromium controls only for elapsed idle and actual tabs.',net,q+'privacy/flexible-'+e+'.json','visibility-real.json','idle.json'),
 'EXPERT-01':('Custom path controls and independent rows checked.',ref,'rest/08-r2-limits.json'),
 'CLASSIC-01':('Classic consecutive and formatting behavior retained.',pair),
 'PAIR-01':('Modern pair behavior and rechecks retained.',pair,ref),
 'LITE-01':('Reviewed shipped controls and notices for the Lite boundary.','static.json','dependencies.json','../REVIEW.md'),
 'PRO-01':('Physical and digital options and length checks passed.',make,q+'results.json'),
 'PRO-02':('Replay checked against separate references. Route capability checks only.',make,q+'results.json'),
 'PRO-03':('Fixed Workbench behavior preserved.',make,imports),
 'PC-01':('Failed replacement retained prior entries with a resolution gate.',imports),
 'PC-02':('Replay route and shortcut distinctions preserved.',q+'results.json'),
 'PC-03':('Confirmation count follows equality.',q+'results.json'),
 'PC-04':('UTF-8 signature and invalid input guards passed.',imports),
 'PC-05':('Resume and concealment checks passed.',q+'pc05-Flexible-Dice.json'),
 'PC-06':('Short-record cautions present on both routes.',q+'results.json'),
 'PC-07':('ASCII minus, required input and accessible hint passed.',q+'pc07-Flexible-Dice.json'),
 'R2-SPLIT-01':('Drafts remain masked until fresh disclosure. Recovery and Clear checked.',split,'visibility-real.json'),
 'R2-ROLL-01':('No stale review after replacement. Interruption and expiry checked.','roll/roll-packaged.json'),
 'R2-REST-01':('Classic guide agrees with both correction paths.',pair),
 'R2-REST-CONTROL-01':('Control retained trusted-source requirement.',pair),
 'R2-DIGITAL-MASK':('Digital batch and face remasked. Fresh review checked.','roll/digital-packaged.json','visibility-real.json'),
 'R2-AX-01':('Reveal and dismissal leave focus on usable controls.','access/package-'+eng+'-qr-focus.json')}
 note,*files=index[case]
 if slot=='Static':version='Static review'
 elif case in ('ZIP-01','WIN-01','WIN-02','WIN-03','R2-ROLL-01','R2-DIGITAL-MASK','R2-AX-01'):version=web
 elif second and case in ('MAKE-02','MODE-01','SPLIT-02'):version+=' + WebKit'
 if case in ('SPLIT-02','SESSION-01','R2-SPLIT-01','R2-DIGITAL-MASK','NET-01','WORDS-01','PRO-01','PRO-02','PRO-03'):version+=' + shared controls'
 if case in ('WORDS-01','PRO-01','PRO-02','PRO-03'):
  files+=['regression/hist-out/summary.json','regression/hist-out/'+('words' if case=='WORDS-01' else 'flexible')+'.json']
 first=final='BLOCKED' if case.startswith('WIN-') or case=='NET-01' else 'PASS'
 initial=''
 if second and case in ('R2-SPLIT-01','SPLIT-01'):
  first='FAIL';initial='Concurrent field or suggestion assertion failed. Delivery isolated on repeat.';files+=['split/final-firefox.json','split/delivery.json']
 if second and case=='QR-01':
  first='FAIL';initial='Fixture round trip differed. Concurrent fill left demo inputs unchanged.';files+=['full/qr-R2-firefox-1.json','full/focus-R2.json']
 if second and case=='PC-05' and ed=='B4' and form=='Expert':
  first='FAIL';initial='Concurrent private Restore assertion failed.';files+=['initial-firefox/pc05-Flexible-Dice.json']
 if second and ed=='B2' and case in ('MAKE-01','PC-07'):
  first='BLOCKED';initial='Parallel generation driver timed out before assertions.' if case=='MAKE-01' else 'Parallel shift driver stopped during the B2 run. Expert reported Error and Workbench was incomplete.';files+=['full/make-R2-firefox-1.json' if case=='MAKE-01' else 'initial-firefox/pc07-Flexible-Dice.json']
 if case=='REST-02':
  first='BLOCKED';initial='Supplement stopped on a driver variable collision before reference comparisons.';files+=['rest/07-r2-supplement-interrupted.json']
 if second and case in ('ZIP-01','WIN-01'):
  first='BLOCKED';initial='Navigation interrupted during document transition, then local worker interception.';files+=['access/package-webkit-navigate.json','access/worker-matrix.json']
 if not second and case=='WATCH-02':
  first='FAIL';initial='Invalid-input assertion sampled before worker completion. Separate CSV pilot hit closed controls.'
  files+=['net-c.json','more1.json']
 if case=='SESSION-01':
  first='BLOCKED';initial='No actual visibility change in the Playwright lane. Shared Chrome pilot misidentified the expected return state.';files+=['visibility.json']
 if case=='NET-01' and not second:
  initial='Pilot monitor disturbed browser offline state. No verified host isolation.';files+=['net-c.json']
 if case=='WIN-02':
  initial='Dialog pilot interrupted. Native Narrator unavailable.';files+=['access/package-'+eng+'-dialogs.json']
 label='Linux '+version+' · '
 r.update(Status=first,Observed=label+(initial or note),Evidence=f'D{i:03d}',Repeat=(final+' | '+note) if initial else '')
 for f in files:assert (root/f).is_file(),f
 records.append(dict(ID=r['Evidence'],R1=old[i-1]['Evidence'] if i<=len(old) else 'New',Case=case,Edition=ed,Surface=form,WindowsTarget=slot,DeveloperMethod=version,First=first,Final=final,Results=' | '.join(files)))
for fname,data in [('DEVELOPER-COVERAGE',rows),('EVIDENCE-INDEX',records)]:
 with (dst/(fname+'.csv')).open('w',newline='',encoding='utf-8') as fp:
  w=csv.DictWriter(fp,list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
for group in ['B2','B3','B4','All']:
 print(group,*[dict(Counter(r[key] for r in records if r['Edition']==group or group=='All')) for key in ('First','Final')])
