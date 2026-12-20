"""Summarize sanitized R3 broad checks. Use without -O."""
from pathlib import Path
import json, sys
from itertools import product
if not __debug__: raise SystemExit("Assertions required")
editions = ('B2','B3','B4')
forms = ('expert','workbench')
engines = ('chromium','firefox')
doc = lambda p: json.loads(p.read_text())
def clean(d,names):
    for k in names.split():assert d[k]==0,(k,d[k])
def check(v):
    assert v and all(value is True for value in v.values()),[k for k,b in v.items() if b is not True]
    return len(v)
def allrows(rows):
    assert all(not (r.get('failure') or r.get('failures') or r.get('interrupted') or r.get('stop') or r.get('abort') or r.get('error')) and r.get('complete',True) for r in rows)
    return sum(check(r.get('tests',r.get('checks',{}))) for r in rows)
def report(name,s,engine,marks,phase):
    rows=s.get('rows',s.get('runs',[]))
    for k in ('errors','external','exceptions','sockets','cspErrors','requestsBlocked','downloads','stale','incomplete','network','failure','failures','error'):
        assert not s.get(k),k
    if name in ('pc05','imports','shift'):
        n={'pc05':150,'imports':382,'shift':114}[name]
        assert len(rows)==(12 if name=='imports' else 6) and set((r['edition'],r['page']) for r in rows)==set(product(editions,forms))
        assert allrows(rows)==s['passed']==n
    elif name=='dice':
        assert s['step']=='done' and s['sha256']==marks['B4/release/expert.html']
        n=check(s['checks']);assert n==s['passed']==26
    elif name in ('digital','roll'):
        assert s['phase']==('targeted' if phase=='targeted' else 'packaged')
        roll=name=='roll'
        assert len(rows)==(24 if roll else 12)
        assert set((r['edition'],r['form'],r['engine'],r.get('source')) for r in rows)==set(product(editions,forms,['Playwright Chromium','WebKit'],('physical','hybrid') if roll else (None,)))
        n=allrows(rows)
        assert n==s['pass']==s['total']==(1058 if roll else 204)
        if roll:
            assert s['trials']==48 and s['stale']==0
            for r in rows:
                assert len(r['trials'])==2 and all(t==dict(open=True,replaced=True,disabled=True,concealed=True,stale=False) for t in r['trials'])
    elif name in ('pairs','extended','limits'):
        n=allrows(rows)
        assert s['stage']=='R3'
        expect={(ed,form,k) for ed,form in product(editions,forms) for k in ((1,2) if ed=='B2' and name=='pairs' else (1,))}
        assert n=={'pairs':424,'limits':78,'extended':1726}[name]
        assert len(rows)==len(expect) and {(r['edition'],r['form'],r.get('run',1)) for r in rows}==expect
        for r in rows:
            assert r['engine']==engine and r['complete']
            clean(r,'errors unexpected requests')
            if name=='pairs':
                assert not r['unqualified'] and len(r['checks'])==53 and len(r['states'])==13
                assert r['states']['corrected rehearsal']=='rehearsal' and r['states']['failed trusted then rehearsal']=='pending' and r['states']['corrected trusted']=='matched'
                expected=24
            else:
                classic=r['edition']=='B2'
                cases={'REST-01':42 if classic else 44,'REST-02':44,'REST-03':8,'CLASSIC-01' if classic else 'PAIR-01':27,'EXP-01':71}
                if r['form']=='expert': cases['EXPERT-01']=13
                if name=='limits':cases={'REST-02':60}
                assert r['cases']=={k:dict(checked=b,matched=b) for k,b in cases.items()}
                expected=sum(cases.values())
            assert r['matched']==r['checked']==expected
    elif name in ('make','qr'):
        assert s['mode']==name and len(rows)==6 and {(r['ed'],r['page']) for r in rows}==set(product(editions,forms))
        n=allrows(rows);assert n==s['passed']==(1958 if name=='make' else 684)
        for r in rows:
            assert r['complete'] and not any(r['events'].values())
            assert r['sha256']==marks[r['ed']+'/release/'+r['page']+'.html']
            expected=set()
            flex=r['ed']=='B4' and r['page']=='expert'
            for bits in (128,160,192,224,256):
                special=bits in (128,256)
                if name=='qr':
                    for fmt in ['words']+(['standard','compact'] if special else []):expected.add(f'QR-01.{bits}.{fmt}')
                else:
                    for method in ['physical','digital','hybrid','device']+(['ian'] if flex else []):
                        rules=['ian'] if method=='ian' else ['seed']
                        if flex and method in ('physical','digital'): rules+=['ian']+(['literal'] if special else [])
                        for rule in rules:expected.add(f'MAKE-01.{bits}.{method}.{rule}')
            if name=='qr':
                for item in ['invalid','exactLimit','oversize','2048x1024','2049x1022','2048x1025','jpeg','metadata']:expected.add('QR-01.image.'+item)
            assert set(r['groups'])==expected and len(r['groups'])==len(expected)
            assert len(r['checks'])==(114 if name=='qr' else 658 if flex else 260)
        total=lambda suffix:sum(k.endswith('.'+suffix) for r in rows for k in r['checks'])
        if name=='qr':assert [total(s) for s in ('rawBytes','decoded','reimport')]==[54,12,54]
        else:assert [total(s) for s in ('checksum','deterministic','addresses','rehearsal','invalidated')]==[139,79,38,38,12]
    elif name=='words':
        clean(s['totals'],'exceptions nonlocal ws')
        n=allrows(rows);assert n==426 and len(rows)==6
        for r in rows:
            a=r['blankField']
            assert a['required'] and a['blocked'] and a['prompt'] and a['empty'] and a['ariaInvalid']!='false'
    elif name=='watch':
        n=check(s['checks']); assert n==34 and s['rowsCompared']==121
    elif name=='extra':
        n=allrows(rows);assert n==87 and len(rows)==12
    elif name in ('split','advanced'):
        isolated=engine=='firefox' and name=='split'
        advanced=name=='advanced'
        assert len(rows)==(6 if advanced else 12)
        n=allrows(rows);assert n==s['passed']==(3060 if isolated else 414 if advanced else 2784)
        assert set((r['edition'],r['form'],r['length']) for r in rows)==set(product(editions,forms,['12+24'] if advanced else [12,24]))
        for r in rows:
            clean(r,'pageErrors requestsDenied')
            assert r['pageSha256']==marks[r['edition']+'/release/'+r['form']+'.html']
            assert r['referenceMatches']==(4 if isolated else 2 if advanced else 5)
            assert r['qrMatches']==(4 if advanced else 2)
    elif name in ('launch','webkit'):
        assert len(rows)==19 and len(s['trips'])==3 and all(t['expert'] and t['edition'] for t in s['trips'])
        assert all(r['sha256']==marks[r['s']] and len(r['probes'])==2 and all(p['words'] and p['theme']==p['requested'] and p['width']>=p['scroll'] for p in r['probes']) for r in rows)
        n=0
    elif name=='guides':
        assert len(rows)==6
        for r in rows:
            assert not r['fields'] and all(r[k] is True for k in ('edition','theme','blank','exampleAsExpected','warning','screen320','screen1280')) and r['A4']['ok'] and r['Letter']['ok']
        n=0
    elif name=='privacy':
        assert len(rows)==19 and sum(r['storageSamples'] for r in rows)==43 and sum(r['events']['clipboardWrites'] for r in rows)==6
        assert s['static']==dict(defaultNone=19,connectionsNone=19,formsNone=19,externalResources=0,storageAPIs=0,networkAPIs=0,clipboardRead=0)
        for r in rows:
            clean(r['events'],'externalAttempts errors clipboardReads hardwareRequests downloads dialogs storageWrites')
            assert not r.get('incomplete') and not r.get('nonemptyStorage')
            for k,v in r.items():
                if type(v) is bool:
                    excepted=k in ('resumeRestoreIsPlain','escapeLeavesLegacyWords','resumeLegacyWordsVisible','manualCopyAreaOnResume') or (k=='passToggle' and r['page'].startswith('B2'))
                    assert v!=excepted,(r['page'],k)
        n=0
    else:raise KeyError(name)
    return n

def outputs(engine):
    out={k:[k+'.json'] for k in ('roll','digital','pairs','limits','extended','make','qr','extra','privacy','split','advanced')}
    out.update(pc05=['pc05-Flexible-Dice.json'],imports=['imports-Flexible-Dice.json'],dice=['results.json'],shift=['pc07-Flexible-Dice.json'],words=[f'shift/Flexible-Dice-{engine}.json'],watch=[f'watch/Flexible-Dice-{ed}.json' for ed in editions],guides=['guides/checks.json'],launch=[f'launch-{engine}-Flexible-Dice.json'],webkit=['guarded-launch-webkit-Flexible-Dice.json'])
    return out

def score(location,strict=True):
    run=doc(location/'runner.json')
    engine=run['engine']
    assert engine in engines and run['wordListMatches']
    inputs=run['hashes']
    records=[]
    for a in run['attempts']:
        name=a['driver']
        files=outputs(engine)[name]
        tests=0
        try:
            assert a['exit']==0,a['exit']
            for n in files:
                tests+=report(name,doc(location/n),engine,inputs,run['mode'])
            passed=True
        except (AssertionError,KeyError,FileNotFoundError) as e:
            print(location.name,'review required',name,e.__class__.__name__,e.args[:1],file=sys.stderr)
            passed=False
            if strict:raise
        records.append(dict(driver=name,files=files,passed=passed,assertions=tests))
    if strict:assert run['inputsUnchanged']
    return records

if __name__=='__main__':
    for base in sys.argv[1:]:
        root=Path(base)
        records=score(root)
        print(root.name,len(records),'drivers,',sum(r['assertions'] for r in records),'named assertions')
