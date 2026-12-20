from collections import Counter
from pathlib import Path
import sys,json
def summarize(path,verbose=False):
 data=json.loads(Path(path).read_text())
 result={key:data[key] for key in ['engine','version','mode','tag','unexpected','errors','sockets','dialogs'] if key in data}
 result['driverFailures']=data['failures']
 result['rows']=len(data['rows'])
 if data['mode']=='focus':
  allStops=[z for x in data['rows'] for z in x['stops'] if z['name']!='body']
  result['body']=sum(z['name']=='body' for x in data['rows'] for z in x['stops'])
  result['targets']=len(allStops)
  for key in ['hit','named','visible','focusVisible','outline']:
   result[key+'Flags']=sum(not z[key] for z in allStops)
   if verbose:print(key,Counter(z['name'] for z in allStops if not z[key]))
  result['contrastFlags']=sum(z['outlineContrast'] is not None and z['outlineContrast']<3 for z in allStops)
  return result
 for snap in ('initial','settled'):
  rows=[(x,x[snap]) for x in data['rows'] if snap in x]
  if not rows:continue
  c=result[snap]={'states':len(rows)}
  for key in ['fields','controls','tests','skipped','activeTransitions']:c[key]=sum(z[key] for x,z in rows)
  for key in ['bounds','flags','borderFlags','unlabelled']:
   c[key]=sum(len(z[key]) for x,z in rows)
   if verbose and c[key]: print(key,Counter((x['file'].split('/')[-1],x['state'],x['theme'],str(t)) for x,z in rows for t in z[key]).most_common(15))
  c['wrongTheme']=sum(x['theme']!=z['theme'] for x,z in rows)
  c['overflow']=sum(z['dx']>1 for _,z in rows)
  c['missingMarker']=sum(not z['marker'] for _,z in rows)
  if verbose and c['overflow']:print('overflow',Counter((x['file'].split('/')[-1],x['state'],x['width'],z['dx']) for x,z in rows if z['dx']>1))
  if verbose and c['missingMarker']:print('missingMarker',Counter((x['file'].split('/')[-1],x['state'],x['width']) for x,z in rows if not z['marker']))
  for key in ['minText','minLarge']:c[key]=min((z[key] for x,z in rows if z[key] is not None),default=None)
 return result
if __name__=='__main__':
 for path in sys.argv[1:]:
  print(path,summarize(path,True))
