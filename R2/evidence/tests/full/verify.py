"""Read-only matrix report cross-check. Pass extraction and one or more reports."""
import json
import sys
from pathlib import Path
from hashlib import sha256

if not __debug__ or len(sys.argv)<3:
    raise SystemExit("Use Python with assertions enabled and supply extraction and reports")
base=Path(sys.argv[1])
for report in sys.argv[2:]:
    source=json.loads(Path(report).read_text(encoding='utf-8'))
    assert not source.get('failure') and source['incomplete']==0
    matrix=source['rows']
    assert len(matrix)==6
    assert {(r['ed'],r['page']) for r in matrix}=={(e,f) for e in ('B2','B3','B4') for f in ('expert','workbench')}
    qr=source['mode']=='qr'
    assert qr or source['mode']=='make'
    for row in matrix:
        doc=base/row['ed']/'release'/(row['page']+'.html')
        assert row['sha256']==sha256(doc.read_bytes()).hexdigest()
        assert row['complete'] and not row.get('failure')
        assert all(value==0 for value in row['events'].values())
        assert all(v is True for v in row['checks'].values())
        flex=row['page']=='expert' and row['ed']=='B4'
        expected=set()
        for bits in [128,160,192,224,256]:
            special=bits in (128,256)
            if qr:
                for fmt in ['words']+(['standard','compact'] if special else []):
                    expected.add(f'QR-01.{bits}.{fmt}')
            else:
                for method in ['physical','digital','hybrid','device']+(['ian'] if flex else []):
                    rules=['ian'] if method=='ian' else ['seed']
                    if flex and method in ('physical','digital'):
                        rules+=['ian']+(['literal'] if special else [])
                    for rule in rules:
                        expected.add(f'MAKE-01.{bits}.{method}.{rule}')
        if qr:
            for item in ['invalid','exactLimit','oversize','2048x1024','2049x1022','2048x1025','jpeg','metadata']:
                expected.add('QR-01.image.'+item)
        assert set(row['groups'])==expected and len(row['groups'])==len(expected)
        assert len(row['checks'])==(114 if qr else 658 if flex else 260)
    total=sum(len(r['checks']) for r in matrix)
    assert total==source['passed']
    counter=lambda suffix:sum(k.endswith('.'+suffix) for r in matrix for k in r['checks'])
    summary={'mode':source['mode'],'engine':source['engine'],'version':source['browserVersion'],'checks':total}
    if qr:
        summary.update(encoded=counter('rawBytes'),legacy=counter('decoded'),reimport=counter('reimport'),imageControls=len(matrix)*8)
        assert (summary['encoded'],summary['legacy'],summary['reimport'])==(54,12,54)
    else:
        summary.update(examples=counter('checksum'),deterministic=counter('deterministic'),referenceRows=counter('addresses')*2,rehearsalRows=counter('rehearsal')*2,methodResets=counter('invalidated'))
        assert (summary['examples'],summary['deterministic'],summary['referenceRows'],summary['rehearsalRows'],summary['methodResets'])==(139,79,76,76,12)
    print(json.dumps(summary))
