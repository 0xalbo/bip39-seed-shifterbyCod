"""Verify page identity and sanitize counts without reading input material."""
from pathlib import Path
import json, hashlib, sys
if not __debug__:
    raise ValueError("Use assertions")
root, results = map(Path,sys.argv[1:3])
for name in ['targeted-chromium','final-chromium','final-firefox','isolated-firefox','advanced-firefox']:
    data=json.loads((results/(name+'.json')).read_text())
    rows=data['rows']
    advanced=name.startswith('advanced')
    expected={(ed,form,n) for ed in ['B2','B3','B4'] for form in ['expert','workbench'] for n in (['12+24'] if advanced else [12,24])}
    assert len(rows)==len(expected)==len({(r['edition'],r['form'],r['length']) for r in rows} & expected)
    checked=root
    if name=='targeted-chromium':
        checked=Path(sys.argv[3]) if len(sys.argv)>3 else None
        if checked is None: print('Intermediate target absent. Counting first targeted tests only.')
    for r in rows:
        if checked: assert r['pageSha256']==hashlib.sha256((checked/r['edition']/'release'/(r['form']+'.html')).read_bytes()).hexdigest()
        assert not r['pageErrors'] and not r['requestsDenied']
    passed=sum(sum(v is True for v in r['tests'].values()) for r in rows)
    failed=sum(not (r.get('complete') and all(r['tests'].values())) for r in rows)
    assert failed==data['failures'] and passed==data['passed']
    assert failed==0 or name=='final-firefox'
    print(name, data['version'],len(rows),'rows',failed,'incomplete or failed',passed,'passed checks',
          sum(r.get('referenceMatches',0) for r in rows),'independent reconstructions',
          sum(r['qrMatches'] for r in rows),'independent QR comparisons')
