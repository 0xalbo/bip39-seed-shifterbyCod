"""Check EX-ENTRY-MANUAL coverage, digests, phase-specific outcomes and replays."""
import json
from pathlib import Path
from itertools import product
import sys
from replay import verify, validate, read, sha

if not __debug__:
    raise SystemExit("Keep assertions enabled")
results, r2, zipfile, root=map(lambda p: Path(p).resolve(),sys.argv[1:])
pins=validate(zipfile,root)
siblings=read(results/'siblings.json')
assert siblings['collection']==pins['combined']
assert set(siblings['editions'])==set(pins['editions'])
for ed,item in siblings['editions'].items():
    assert item['identical'] and item['members']==84 and item['sha256']==pins['editions'][ed]

def get(name):
    d=read(results/(name+'.json'))
    assert not d['blocked'] and not d['errors']
    return d
def scope(d,narrow=False,scenarios=None,r2mode=False):
    keys=['edition','form','method','field']
    settings=[['B2'] if narrow else ['B2','B3','B4'],['expert'] if narrow else ['expert','workbench'],['physical','hybrid'],['first','second']]
    if scenarios:
        keys.append('scenario')
        settings.append(scenarios)
    observed=[]
    for row in d['rows']:
        path=row['edition']+'/release/'+row['form']+'.html'
        expected=sha((r2/path).read_bytes()) if r2mode else pins['html'][path]
        assert row['digest']==expected
        observed.append(tuple(row[k] for k in keys))
    assert sorted(observed)==sorted(product(*settings))
for baseline in (True,False):
    for narrow in (True,False):
        name='pilot-'+('' if narrow else 'all-')+('r2' if baseline else 'rc2')
        d=get(name)
        scope(d,narrow,r2mode=baseline)
        for r in d['rows']:
            assert r['complete'] and r['reviewStarted'] and r['retired']!=baseline
            assert r['at10']['manual'] and r['at10']['visible'] and r['at10']['review']
            for key in ['manual','visible','review']:
                assert r['at31'][key]==baseline
            assert r['at31']['clearField']==(baseline and r['field']=='first')
            assert not any(r['at42'].values())
        print(name,len(d['rows']),'reproduced' if baseline else 'corrected')
cases=['reject-immediate','reject-delayed','reject-expired','cancel-pending','mask-manual','edit-pending']
for phase in ['pilot','final-chromium','final-webkit','final-firefox']:
    name='extra-'+phase
    d=get(name)
    scope(d,phase=='pilot',cases)
    for r in d['rows']:
        assert r['complete'] and r['review'] and r['confirmed'] and all(r['at31'].values())
        if r['scenario'] in cases[3:]:assert all(r['early'].values())
        if r['scenario'] in cases[:2]+['mask-manual']:assert r['selected']
    print(name,d['version'],len(d['rows']),'complete')
initial=get('extra-final-firefox-initial')
assert initial['rows']==[]
first=get('manual-elapsed')
scope(first)
assert not first['interruptions']
late=[r for r in first['rows'] if not r['pass']]
assert len(late)==1 and late[0]['retiredMs']==31579 and (late[0]['edition'],late[0]['form'],late[0]['method'],late[0]['field'])==('B3','workbench','hybrid','first')
assert all(r['clean'] and r['draftRetained'] and r['selected'] and r['visibleBefore'] for r in first['rows'])
print('Retained first elapsed run: 23/24 in timing window, one FAIL. All reviews closed at follow-up.')
for phase in ['busy','repeat']:
    control=get('scheduling-'+phase)
    assert control['digest']==pins['html']['B3/release/workbench.html']
    obs=control['observation']
    assert obs['selected'] and obs['review'] and obs['visibleBefore'] and obs['clean']
    print('Control',phase,obs['beforeControlMs'],obs['retiredMs'],obs['afterControlMs'])
d=get('manual-elapsed-repeat')
scope(d)
assert not d['interruptions']
for r in d['rows']:
    assert r['pass'] and r['review'] and r['selected'] and r['visibleBefore'] and r['clean'] and r['draftRetained']
    assert 9900<r['deniedMs']<r['beforeMs']<30000 and 29990<=r['retiredMs']<=31500 and r['afterMs']>=31500
times=[r['retiredMs'] for r in d['rows']]
print('manual-elapsed',len(times),'complete, retirement range ms',min(times),max(times))
for mode in ['combined','standalone','historical']:
    verify(mode,zipfile,root,results/mode)
for name in read(results/'combined/run.json')['jobs']:
    assert (results/'combined'/(name+'.json')).read_bytes()==(results/'standalone'/(name+'.json')).read_bytes()
print('All seven combined and standalone observation sets match.')
