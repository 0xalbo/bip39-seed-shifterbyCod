"""Check the shape, recorded assertions and full path comparison counts of the three developer lanes."""
import argparse, json
from collections import Counter
from pathlib import Path
from itertools import product

def validate(path, lane):
    tests = json.loads(path.read_text())
    assert tests['stage'] == 'R2'
    observed = Counter()
    expected = Counter()
    for engine, ed, form in product(('chromium','firefox'),('B2','B3','B4'),('expert','workbench')):
        expected[engine,ed,form,1] += 1
        if lane=='pairs' and ed=='B2':
            expected[engine,ed,form,2] += 1
    sums = Counter()
    for r in tests['runs']:
        ed,engine,form = r['edition'],r['engine'],r['form']
        observed[engine,ed,form,r.get('run',1)] += 1
        assert r['complete'] and not r['failures'] and not r.get('interrupted')
        assert not (r['requests'] or r['unexpected'] or r['errors'])
        assert all(g is True for g in r['checks'].values())
        if lane=='pairs':
            assert len(r['checks']) == 53 and not r['unqualified']
            assert len(r['states']) == 13
            assert r['states']['corrected rehearsal'] == 'rehearsal'
            assert r['states']['failed trusted then rehearsal'] == 'pending'
            assert r['states']['corrected trusted'] == 'matched'
            required = 24
        elif lane=='limits':
            required = 60
            assert len(r['checks'])==13
            assert r['cases']=={'REST-02':dict(checked=required,matched=required)}
        else:
            cases={'REST-01':42 if ed=='B2' else 44, 'REST-02':44, 'REST-03':8,
                   'CLASSIC-01' if ed=='B2' else 'PAIR-01':27, 'EXP-01':71}
            if form=='expert':
                cases['EXPERT-01']=13
            assert r['cases']=={k:dict(checked=n,matched=n) for k,n in cases.items()}
            required = sum(cases.values())
        assert required == r['checked'] == r['matched']
        sums[ed+' rows'] += required
        sums[ed+' checks'] += len(r['checks'])
        sums['all rows'] += required
        sums['all checks'] += len(r['checks'])
    assert observed == expected
    return dict(sums)
if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions')
    p=argparse.ArgumentParser()
    p.add_argument('pairs',type=Path)
    p.add_argument('extended',type=Path)
    p.add_argument('limits',type=Path)
    args=p.parse_args()
    for k in ('pairs','extended','limits'):
        print(k,validate(getattr(args,k),k))
