"""Replay hash-pinned R2 regression drivers with offline public fixtures only."""
import hashlib, json, os, re, shutil, subprocess, sys, time
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

if not __debug__:
    raise SystemExit("Keep Python assertions enabled.")
here = Path(__file__).resolve().parent
editions = {'B2':'Classic', 'B3':'Lite', 'B4':'Pro'}
sha = lambda x: hashlib.sha256(x).hexdigest()
def save(path, result):
    path.write_text(json.dumps(result, indent=2)+'\n',encoding='utf-8')
def read(path):
    return json.loads(path.read_bytes())
def tree(path):
    return {p.relative_to(path).as_posix():p.read_bytes() for p in path.rglob('*') if p.is_file() and not p.is_symlink()}

def validate(archive, root):
    raw = archive.read_bytes()
    def zread(payload, size):
        with ZipFile(BytesIO(payload)) as z:
            assert len(z.namelist()) == len(set(x.casefold() for x in z.namelist())) == size
            assert sum(x.file_size for x in z.infolist()) < 80000000 and not z.testzip()
            files = {k:z.read(k) for k in z.namelist()}
            assert files['SHA256SUMS'] == ''.join(sha(files[k])+'  '+k+'\n' for k in sorted(files) if k!='SHA256SUMS').encode()
            return files
    collection = zread(raw,258)
    assert tree(root/'Flexible-Dice')==collection
    pins={'combined':sha(raw),'editions':{},'html':{}}
    for ed, name in editions.items():
        payload=collection[ed+'/'+name+'.zip']
        child=zread(payload,84)
        assert tree(root/ed)==child and all(collection[ed+'/'+k]==v for k,v in child.items())
        pins['editions'][ed]=sha(payload)
        for page in ('expert','workbench'):
            file='release/'+page+'.html'
            data=child[file]
            assert b"connect-src 'none'" in data and b"default-src 'none'" in data
            pins['html'][ed+'/'+file]=sha(data)
    return pins

def prepare(r2,root,mode,work):
    assert mode in ('combined','standalone','historical')
    work.mkdir(parents=True)
    base = r2/'evidence/tests/regression'
    template=(here/'R2-CHECKSUMS').read_text().splitlines()
    assert len(template)==18
    mock='for (const k of ["clipboard","usb","hid","serial","mediaDevices","bluetooth"])Object.defineProperty(navigator,k,{value:undefined});'
    for item in template:
        digest,k=item.split('  ',1)
        assert re.fullmatch('[a-zA-Z0-9_/-]+\\.(?:py|cjs)',k)
        payload=(base/k).read_bytes()
        assert sha(payload)==digest
        out=work/k
        out.parent.mkdir(parents=True,exist_ok=True)
        s=payload.decode()
        if k in ('historical/flows.py','historical/public-demo.py'):
            assert s.count('p=ctx.new_page()')==1
            s=re.sub(r'(?m)^( *)p=ctx.new_page\(\)',lambda m:m[1]+'ctx.add_init_script(\''+mock+'\')\n'+m[0],s)
        if k.endswith('.cjs') and '.newContext(' in s:
            pattern=r'(?m)^( *)const (\w+) *?= *?await (\w+)\.newContext\([^\n]+$'
            def guard(m):
                return m[0]+'\n'+m[1]+'await '+m[2]+'.addInitScript(\''+mock+'\');'
            s,n=re.subn(pattern,guard,s)
            assert n==1,k
        if k=='shift/base.cjs': # Remove the unused interactive debugging helper.
            s,n=re.subn(r'(?m)^async function dump\(\).*$', 'const dump=()=>{throw Error("No output")}',s)
            assert n==1
        out.write_bytes(s.encode())
    stage=work/'targets/Flexible-Dice'
    for ed in editions:
        src=(root/'Flexible-Dice' if mode!='standalone' else root)/ed
        shutil.copytree(src,stage/ed)
        assert tree(stage/ed)==tree(src)
    return stage.resolve()

alljobs={
    'physical-dice':('dice/dice.cjs','dice/dice-Flexible.json'),
    'options':('dice/compare.cjs','dice/comparison-Flexible-Dice.json'),
    'restore':('function/restore.cjs','function/Flexible-Dice-restore.json'),
    'known':('known_dice.cjs','conversion-Flexible-Dice.json'),
    'imports':('check_import.cjs','import-Flexible-Dice.json'),
    'races':('state.cjs','state-Flexible-Dice.json'),
    'notation':('shift/notation.cjs','shift/Flexible-Dice-notation.json'),
    'historical':('historical/runner.py','hist-out/summary.json'),
}

def run(mode,r2,archive,root,work,out):
    manifest=validate(archive,root)
    app=prepare(r2,root,mode,work)
    out.mkdir(parents=True)
    report={'layout':mode,'bind':manifest,'jobs':{}}
    env=dict(os.environ,ENGINE='chromium',RUN_ID='Flexible-Dice',RELEASE='Flexible-Dice',BUILD_ROOT=str(app),
             APP_ROOT=str(app),PYTHONDONTWRITEBYTECODE='1')
    assert os.path.isabs(env['OFFLINE_PYTHON']) and os.path.isabs(env['AUDIT_CHROMIUM'])
    for name,(driver,result) in alljobs.items():
        if (mode=='historical')!=(name=='historical'):continue
        args=['node',driver]
        if name in ('physical-dice','options'):args+=[str(app),Path(result).name]
        if name=='notation':args+=['Flexible-Dice']
        if name=='historical':args=[sys.executable,'-B',driver,str(archive),str(root/'Flexible-Dice'),'hist-out']
        begin=time.monotonic()
        try:
            proc=subprocess.run(args,cwd=work,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=1600)
            status=proc.returncode
        except subprocess.TimeoutExpired: status='timeout'
        row=report['jobs'][name]={'exit':status,'elapsedSeconds':round(time.monotonic()-begin,1),
                                  'driverSHA256':sha((work/driver).read_bytes()),'captured':(work/result).is_file()}
        if row['captured']:
            if name=='historical':shutil.copytree(work/'hist-out',out/'hist-out')
            else:shutil.copyfile(work/result,out/(name+'.json'))
        save(out/'run.json',report)
        print(mode,name,status,row['elapsedSeconds'],flush=True)
    assert validate(archive,root)==manifest
    verify(mode,archive,root,out)

def verify(mode,archive,root,out):
    report=read(out/'run.json')
    pins=validate(archive,root)
    assert report['bind']==pins and mode==report['layout']
    assert set(report['jobs'])=={n for n in alljobs if (n=='historical')==(mode=='historical')}
    assert all(not job['exit'] and job['captured'] for job in report['jobs'].values())
    if mode=='historical':
        data=read(out/'hist-out/summary.json')
        assert data['archive']==pins['combined'] and data['editions']==pins['editions']
        assert len(data['suites'])==6
        for k,e in data['suites'].items():
            item=read(out/('hist-out/'+k+'.json'))
            assert e['checks']==e['expected']==(len(item) if type(item)==list else item['checks'])
            assert e['passed']
        assert sum(e['checks'] for e in data['suites'].values())==265
        print('Historical checks 265/265')
        return
    def get(n):return read(out/(n+'.json'))
    def clean(d,s):assert all(d[k]==0 for k in s.split())
    def rows(d):assert sorted((r['edition'],r['page']) for r in d)==[(ed,page) for ed in editions for page in ('expert','workbench')]
    for k in ('physical-dice','options'):
        d=get(k)
        assert d['sha256']==pins['html']['B4/release/expert.html'] and not any(d['events'].values())
    dice=get('physical-dice')
    assert not dice['failed'] and not dice['unfinished'] and len(dice['checks'])==dice['passed']==239 and all(dice['checks'].values())
    facts=get('options')['facts']
    assert len(facts)==39 and sorted(k for k,v in facts.items() if not v)==sorted('requires_'+str(n)+'_rolls' for n in (55,67,80,92,105))
    d=get('restore')['editions']
    assert set(d)==set(editions)
    assert sum(len(e['tests']) for e in d.values())==268 and sum(e['rowsMatching'] for e in d.values())==194
    for e in d.values():
        assert e['complete'] and all(e['tests'].values()) and not e['failed'] and e['rowsMatching']==e['rowsCompared']
        clean(e,'externalRequests pageErrors unexpectedActions')
    d=get('known')
    assert len(d['results'])==37 and all(e['hidden'] and e['matches'] and e['cleared'] for e in d['results'])
    clean(d,'external errors')
    d=get('imports')
    clean(d,'external errors')
    rows(d['formChecks'])
    for row in d['formChecks']:
        assert row['completed'] and row['unpaired']['generateBlocked'] and not row['unpaired']['claimedConfirmed']
        assert len(row['cases'])==5
        for s in row['cases']:
            assert s['before']==[55,55] and s['enabled'] and s['matches']
            if s['kind'] in ('valid','valid-with-BOM','recovery'):assert s['after']==[55,0] and not s['alert']
            else:assert s['after']==[55,55] and s['alert'] and not s['canFinish']
    d=get('races')
    clean(d,'external errors')
    rows(d['rows'])
    for e in d['rows']:
        assert e['complete'] and e['editPreserved'] and e['freshEntryClean']
        assert len(e['layout'])==4 and all(i['scroll']<=i['width'] and not i['unlabeledControls'] for i in e['layout'].values())
    d=get('notation')
    clean(d['totals'],'exceptions nonlocal ws')
    rows(d['rows'])
    assert all(r['asciiAccepted'] and not r['showsUnicode'] and not r['unicodeAccepted'] and r['unicodePrompts'] for r in d['rows'])
    print(mode,'239 dice, 39 option observations, 268 restore, 194 rows, 37 conversion, 30 import, six race/layout and six notation groups validated.')

if __name__=='__main__':
    if sys.argv[1]=='verify':verify(sys.argv[2],*[Path(x).resolve() for x in sys.argv[3:]])
    elif sys.argv[1]=='run':run(sys.argv[2],*[Path(x).resolve() for x in sys.argv[3:]])
    else:raise SystemExit("Use run or verify. See README.md.")
