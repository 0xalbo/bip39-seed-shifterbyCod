"""Reproduce selected R3 broad tests in a fresh scratch directory. Read README.md first."""
from pathlib import Path
from hashlib import sha256
import os, sys, shutil, json, subprocess, time, signal
if not __debug__: raise SystemExit('Run in assertion-enabled Python')
repo, app, destination, mode, engine, *subset=sys.argv[1:]
repo=Path(repo).resolve()
app=Path(app).resolve()
work=Path(destination).resolve()
assert mode in ('combined','standalone','targeted') and engine in ('chromium','firefox')
ev=repo/'evidence'
T=ev/'tests'
fixtures=repo/'windows/fixtures'
def sha(p): return sha256(p.read_bytes()).hexdigest()
manifest=ev/'SHA256SUMS'
assert sha(manifest)=='f87b61c6e32872d19961e6846f897089633a39da9824956c41bea01e323be15b'
for line in manifest.read_text().splitlines():
    h,n=line.split('  ',1)
    if n.startswith('tests/'):assert sha(ev/n)==h,n
for n,h in [('initial-55','2d810e68225bcc04a184ec7eeba3a6ca3e1c2620a798750da4e207c84481bb8a'),('replacement-55','fb00cedd09244cc7cc8f406c6946efdd6918d302633e29b125da348c64eedac0'),('invalid-face','7902699be42c8a8e46fbbb4501726517e86b22c56a189f7625a6da49081b2451'),('over-limit','fd2eb0be06af228707657d6c7ad54dabd0d82500479685eb8cbd886ebfb3fb58')]:
    assert sha(fixtures/(n+'.txt'))==h
py=os.environ['OFFLINE_PYTHON']
work.mkdir(parents=True)
os.chdir(work)
target=work/'targets'/'Flexible-Dice'
if mode=='standalone':
    for n in ('B2','B3','B4'):shutil.copytree(app/n,target/n)
else:shutil.copytree(app,target)
def hashes():
    result={}
    for f in target.rglob('*'):
        if f.is_file():
            name=f.relative_to(target)
            result[str(name)]=sha(f)
            assert result[str(name)]==sha(app/name),name
    return result
before=hashes()
assert sum(n.endswith('.html') for n in before)==(18 if mode=='standalone' else 19)
for n in ('focused','shift','privacy','guides','watch'):
    shutil.copytree(T/'regression'/n,n)
    if engine=='firefox' and (T/'regression-firefox'/n).exists():
        shutil.copytree(T/'regression-firefox'/n,n,dirs_exist_ok=True)
for n in ('check_launch.cjs','guarded.cjs'):shutil.copy2(T/'regression'/n,n)
shutil.copytree(T/'rest','rest')
for n in ('pairs','limits','extended'):
    p=Path('rest')/(n+'.cjs')
    s=p.read_text()
    assert s.count("['R1','R2']")==1
    s=s.replace("['R1','R2']","['R1','R2','R3']")
    if n=='pairs':
        assert s.count('of [firefox,chromium]')==1
        s=s.replace('of [firefox,chromium]',"of [process.env.ENGINE==='firefox'?firefox:chromium]")
    p.write_text(s)
assert Path('shift/public.txt').read_text().split()==subprocess.check_output([py,'-I','-B','-c','from mnemonic import Mnemonic;print(*Mnemonic("english").wordlist)'],text=True).split()
os.environ.update(APP_ROOT=str(target),BUILD_ROOT=str(target),RELEASE='Flexible-Dice',RUN_ID='Flexible-Dice',ENGINE=engine,PYTHONDONTWRITEBYTECODE='1')
for v in ('PILOT','ONLY_ED','ONLY_FORM','SERIAL','DRIVER','PROBE_BROWSER'):os.environ.pop(v,None)
commands={}
for n in ('pc05','imports','dice','shift'):commands[n]=['focused/'+n+'.cjs']
if engine=='chromium':
    for n in ('roll','digital'):commands[n]=[T/'roll'/(n+'.cjs'),target,fixtures,'targeted' if mode=='targeted' else 'packaged',n+'.json']
for n in ('pairs','limits','extended'):
    commands[n]=['rest/'+n+'.cjs',target,'R3',n+'.json']
for n in ('make','qr'):commands[n]=[T/'full/matrix.cjs',target,n+'.json',n]
commands['words']=['shift/test.cjs','Flexible-Dice',engine]
commands['watch']=['watch/run.cjs']
commands['guides']=['guides/test.cjs']
commands['extra']=[T/'checks/extra.cjs',target,engine,'extra.json']
if mode!='standalone':
    commands['privacy']=['privacy/check.js','privacy.json']
    commands['launch']=['check_launch.cjs',engine,'Flexible-Dice']
    if engine=='chromium':commands['webkit']=['guarded.cjs','webkit','Flexible-Dice']
commands['split']=[T/'split'/('isolated.cjs' if engine=='firefox' else 'suite.cjs'),target,engine,'split.json']
if engine=='firefox':commands['advanced']=[T/'split/advanced.cjs',target,engine,'advanced.json']
if not subset:subset=list(commands)
assert set(subset)<=set(commands)
report=dict(mode=mode,engine=engine,hashes={k:h for k,h in before.items() if k.endswith('.html')},attempts=[],inputsUnchanged=False,wordListMatches=True)
def save():
    Path('runner.json').write_text(json.dumps(report,indent=2)+'\n')
save()
for name in subset:
    env=dict(os.environ)
    if name=='make' or (engine=='firefox' and name=='qr'):env.update(DRIVER='dom')
    if engine=='firefox' and name in ('make','qr'):env.update(SERIAL='1')
    start=time.monotonic()
    print(engine,name,'start',flush=True)
    with subprocess.Popen(['node',*commands[name]],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=env,start_new_session=True) as p:
        try:status=p.wait(timeout=900)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid,signal.SIGKILL);p.wait();status='timeout'
    result=dict(driver=name,exit=status,elapsedSeconds=round(time.monotonic()-start,2))
    print(result,flush=True)
    report['attempts'].append(result)
    save()
report['inputsUnchanged']=hashes()==before
save()
assert report['inputsUnchanged']
if any(r['exit'] for r in report['attempts']):raise SystemExit(1)
