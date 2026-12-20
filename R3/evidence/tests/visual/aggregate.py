"""Aggregate only sanitized data, and compare probes with fresh extracted bytes."""
import sys,json,hashlib
from pathlib import Path
from summary import summarize
from collections import Counter
if not __debug__:raise SystemExit('Assertions are required')
def package(dataRoot,finalRoot):
    base=Path(dataRoot); final=Path(finalRoot)
    ordered={}
    for item in sorted(base.glob('*.json')):
        data=json.loads(item.read_text())
        if 'rows' not in data:continue
        row=ordered[item.stem]={}
        if item.stem.startswith(('final-','trusted-')) and 'hashes' in data:
            expected_files={'index.html'}|{e+'/'+f for e in ('B2','B3','B4') for f in ('index.html','release/workbench.html','release/expert.html','release/watch-only.html','release/wallet-record.html','release/recovery-card.html')}
            assert set(data['hashes'])==expected_files
            for rel,expected in data['hashes'].items():
                assert hashlib.sha256((final/rel).read_bytes()).hexdigest()==expected
        if 'mode' in data:
            row.update(summarize(item))
            if data['mode']=='focus':
                alltargets=[z for x in data['rows'] for z in x['stops'] if z['name']!='body']
                if all('anyHit' in z for z in alltargets):
                    row['notHitAtAnySample']=sum(not z['anyHit']for z in alltargets)
                row['centerMisses']=dict(Counter(z['name']for z in alltargets if not z['hit']))
                row['outOfPageTabStopsBySurface']=dict(Counter(x['file'].split('/')[-1] for x in data['rows'] for z in x['stops'] if z['name']=='body'))
                row['outlineMeasured']=sum(z['outlineContrast'] is not None for z in alltargets)
            if data['mode']=='motion':
                row['later']={}
                for i,target in enumerate((100,370,1000,2250)):
                    l=[x['motion'][i] for x in data['rows']]
                    row['later'][target]={'measurements':sum(r['tests'] for r in l),'flags':sum(len(r['flags']) for r in l),
                            'rangeMs':[min(r['ms'] for r in l),max(r['ms'] for r in l)],'activeTransitions':sum(r['activeTransitions'] for r in l)}
            if data['mode']=='forced':
                row['forcedActive']=sum(x['env']['forced'] for x in data['rows'])
            if data['mode']=='density':
                row['densityReached']=sum(x['env']['density']==x['dpr'] for x in data['rows'])
            if data['mode']=='sample':
                row['workflows']=dict(Counter(x['state'] for x in data['rows']))
            if data['mode']=='matrix':
                row['uniqueCombinations']=len(set((x['file'],x['width'],x['theme']) for x in data['rows']))
        else:
            row['cases']=len(data['rows'])
            row['unexpected']=data['unexpected']
            if 'version' in data:row['version']=data['version']
            if 'zoom' in item.name or 'projection' in item.name:
                rows=data['rows']
                row['requestedRatios']=[str(z) for z in sorted(set(x['factor'] for x in rows))]
                row['viewportObservations']=dict(Counter(f"{x['width']}x{x['height']} @ {x['dpr']} dpr, scale {x['scale']}" for x in rows))
                row['overflow']=sum(x['overflow'] for x in rows)
                row['missingMarkers']=sum(not x['marker'] or not x['title'] for x in rows)
                row['bounds']=sum(x['bounds'] for x in rows)
                row['controls']=sum(x['controls'] for x in rows)
                row['dprDisagreement']=sum(x['factor']!=x['dpr'] for x in rows)
            elif 'marker' in item.name:
                for field in ('fragments','mVisible','mHit','controls','cVisible','cHit','overlap','overflow'):
                    row[field]=sum(r[field] for r in data['rows'])
                row['missingMarkers']=sum(not r['marker'] or not r['fragments'] for r in data['rows'])
                row['missingTitle']=sum(not r['title'] for r in data['rows'])
            elif 'picker' in item.name:
                row['transparentEdges']=sum(r['edge']=='rgba(0, 0, 0, 0)' for r in data['rows'])
            else:
                row['missingMarkers']=sum(not r['first']['versionMarker'] for r in data['rows'])
                row['transitions']=sum(r['samples'][0]['animated'] for r in data['rows'])
    return ordered
if __name__=='__main__':
    results=package(sys.argv[1],sys.argv[2])
    print(json.dumps(results,indent=2))
