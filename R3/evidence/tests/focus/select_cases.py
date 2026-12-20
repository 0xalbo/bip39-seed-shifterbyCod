"""Pick all combined cases delayed >200 ms plus controls on each standalone page."""
import json,sys
from pathlib import Path
if not __debug__: raise SystemExit('Assertions required')
out=Path(sys.argv[1])
plan={}
for engine in ('chromium','webkit','firefox'):
 raw=json.loads((out/('final-'+engine+'.json')).read_text(encoding='utf-8'))
 assert raw['engine']==engine and raw['phase']=='wall-clock' and len(raw['rows'])==9
 by_page=plan[engine]={}
 for row in raw['rows']:
  assert row.get('complete')
  page=row['ed']+':'+row['form']
  want={'public','header'}
  if row['form']!='watch-only':want.update(('legacy-restore-hide','word-edit','word-choice'))
  for c in row['cases']:
   if 'samples' not in c:continue
   assert len(c['samples'])==3
   if any(s['at']>target+200 for s,target in zip(c['samples'],(0,500,1250))):want.add(c['label'])
  if row['form']!='watch-only' and want & {'empty-after-mode-change','derive-then-escape'}:
   want.update(('empty-after-mode-change','derive-then-escape'))
  by_page[page]=sorted(want)
 assert len(by_page)==9
print(json.dumps(plan,indent=2))
