"""Build the broad lane's developer-only assignment cross-reference. Read README first."""
import csv, json, sys
from pathlib import Path
from hashlib import sha256
from check import outputs,score,doc,engines
if not __debug__:raise SystemExit('Run with assertions enabled')
inputs,coverage,out=map(Path,sys.argv[1:4])
out.mkdir(exist_ok=False,parents=True)
def marks(folder):
    return {str(p.relative_to(folder)):sha256(p.read_bytes()).hexdigest() for p in folder.rglob('*.html')}
def dump(name,data):
    (out/name).write_text(json.dumps(data,indent=2)+'\n')

# Historical probes and standalone controls never count toward the combined assertions.
expected_marks=marks(inputs/'Flexible-Dice')
assert len(expected_marks)==19
for n,h in expected_marks.items():
    if n!='index.html': assert sha256((inputs/n).read_bytes()).hexdigest()==h,n
summary={}
for folder in sorted(coverage.glob('*/runner.json')):
    folder=folder.parent
    run=doc(folder/'runner.json')
    phase=run['mode']
    engine=run['engine']
    if phase!='targeted':
        assert run['hashes']=={n:h for n,h in expected_marks.items() if n!='index.html' or phase=='combined'}
    r=score(folder)
    summary[folder.name]=dict(mode=phase,engine=engine,drivers=r,assertions=sum(x['assertions'] for x in r))
for engine in engines:
    name='combined-'+engine
    expected=set(outputs(engine))-({'advanced'} if engine=='chromium' else {'roll','digital','webkit'})
    assert {r['driver'] for r in summary[name]['drivers']}==expected
    separate='standalone-'+engine
    selected={'pairs','limits','extended','guides'}
    if engine=='chromium':selected.update(['pc05','imports','dice','shift'])
    assert {r['driver'] for r in summary[separate]['drivers']}==selected
dump('summary.json',summary)

# Browser column is inherited assignment metadata only. The actual Linux engine is a separate column.
scope=Path(sys.argv[4])
with scope.open(encoding='utf-8-sig') as f:original=list(csv.DictReader(f))
assert len(original)==361
slots=[]
for num,r in enumerate(original,1):
    k,ed,surface,slot=(r[h] for h in ['Case','Edition','Surface','Browser'])
    if k.startswith(('SRC-','WIN-')) or k in ('ZIP-01','NET-01','LITE-01','R2-AX-01'):continue
    assert slot in ('Brave','Edge')
    engine=engines[slot=='Edge']
    drivers={
      'GUIDE-01':'guides extra','GUIDE-02':'guides',
      'WATCH-01':'watch','WATCH-02':'watch extra',
      'MODE-01':'pc05 privacy extra','MAKE-01':'make','MAKE-02':'make imports roll digital',
      'WORDS-01':'words extended','REST-01':'extended','REST-02':'extended limits','REST-03':'pairs extended',
      'EXP-01':'extended limits','EXPERT-01':'extended limits','CLASSIC-01':'pairs extended','PAIR-01':'pairs extended',
      'SPLIT-01':'split','SPLIT-02':'split'+(' advanced' if engine=='firefox' else ''),
      'SHIFT-01':'words shift extra','QR-01':'qr','SESSION-01':'privacy',
      'PRO-01':'make dice','PRO-02':'make dice','PRO-03':'make imports',
      'PC-01':'imports','PC-04':'imports','PC-02':'dice','PC-03':'dice','PC-06':'dice','PC-05':'pc05','PC-07':'shift',
      'R2-SPLIT-01':'split','R2-ROLL-01':'roll','R2-REST-01':'pairs','R2-REST-CONTROL-01':'pairs','R2-DIGITAL-MASK':'digital'
    }[k].split()
    paths=[];used=[];observations=[]
    for driver in drivers:
        alternate=driver in ('digital','roll')
        lane_engine='chromium' if alternate else engine
        lane='combined-'+lane_engine
        item=[t for t in summary[lane]['drivers'] if t['driver']==driver]
        assert len(item)==1
        observations.append(item[0]['passed'])
        if alternate:
            web='WebKit' if engine=='firefox' else 'Playwright Chromium'
            version=next(v['version'] for v in doc(coverage/lane/(driver+'.json'))['engines'] if v['engine']==web)
            used.append(web.removeprefix('Playwright ')+' '+version)
        else:
            used.append(engine.capitalize()+' '+doc(coverage/lane/'pc05-Flexible-Dice.json')['version'])
        for f in outputs(lane_engine)[driver]:
            if driver=='watch' and ed not in f:continue
            rel=lane+'/'+f
            assert (coverage/rel).exists()
            paths.append(rel)
    subset={s['driver']:s for s in summary['standalone-'+engine]['drivers']}
    standalone=[]
    for driver in drivers:
        if driver in subset:
            standalone.extend('standalone-'+engine+'/'+f for f in subset[driver]['files'])
    assert len(observations)==len(drivers)
    status='PASS' if all(observations) else 'FAIL'
    slots.append(dict(ID=f'W{num:03d}',Case=k,Edition=ed,Surface=surface,Browser=slot,Engine='Linux '+' + '.join(dict.fromkeys(used)),First=status,Final=status,Evidence=' | '.join(paths),Repeat='',Standalone=' | '.join(standalone)))
assert len(slots)==306 and sum(r['Case'].startswith('PC-') for r in slots)==54
with (out/'assignment-links.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(slots[0]),lineterminator='\n')
    w.writeheader();w.writerows(slots)
print(len(slots),'assignment links')
