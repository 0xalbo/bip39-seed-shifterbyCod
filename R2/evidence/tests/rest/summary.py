"""Read local, sanitized evidence. No browser interaction."""
from pathlib import Path
import json, sys
from collections import Counter
def summarize(filename):
    raw=json.loads(Path(filename).read_bytes())
    results=[]
    for r in raw['runs']:
        s={k:v for k,v in r.items() if k in ('engine','build','edition','form','run','requests','errors','unexpected','checked','matched','complete','interrupted','cases','unqualified')}
        s['assertions']=len(r['checks'])
        s['failed']=[k for k,v in r['checks'].items() if not v]
        results.append(s)
    return dict(stage=raw['stage'],versions=raw.get('versions'),runs=results)
if __name__=='__main__':
    for n in sys.argv[1:]:
        rows=summarize(n)['runs']
        print(n,'runs',len(rows),'completed',sum(r['complete'] for r in rows))
        for ed in ('B2','B3','B4'):
            y=[r for r in rows if r['edition']==ed]
            print(ed,sum(r['checked'] for r in y),sum(r['matched'] for r in y),
                  sum(r['assertions'] for r in y),Counter(k for r in y for k in r['failed']),
                  sum(r['requests']+r['errors']+r['unexpected'] for r in y))
