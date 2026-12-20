from pathlib import Path
import json,sys
from collections import Counter
for file in sys.argv[1:]:
 d=json.loads(Path(file).read_text())
 print(file,len(d['rows']),len(d.get('failures',[])))
 if d.get('mode')=='focus':
  allStops=[z for x in d['rows'] for z in x['stops'] if z['name']!='body']
  print('body',sum(z['name']=='body' for x in d['rows'] for z in x['stops']),'in-app controls',len(allStops))
  for k in ['anyHit','hit','named','visible','focusVisible','outline','outlineContrast']:
   print(k,Counter(z['name'] for z in allStops if (z[k] is not None and z[k]<3 if k=='outlineContrast' else not z.get(k))))
 elif d.get('mode')=='motion':
  for i in range(5):
   rows=[x['initial'] if i==0 else x['motion'][i-1] for x in d['rows']]
   print(i,sum(x['tests'] for x in rows),sum(len(x['flags']) for x in rows),sum(x['activeTransitions'] for x in rows))
 elif d.get('mode')in ['forced','density']:
  print(Counter((x['dpr'],x['env']['density'],x['env']['forced'])for x in d['rows']))
