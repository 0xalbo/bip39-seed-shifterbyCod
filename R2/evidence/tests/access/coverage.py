import json,sys,collections,pathlib
for file in sys.argv[1:]:
 data=json.load(open(file))
 if 'rows' not in data:
  assert set(data)=={'Flexible-Dice','B2','B3','B4'}
  assert all(len(v)==(19 if k=='Flexible-Dice' else 6) and all(all(i.values()) for i in v) for k,v in data.items())
  print(file,'pages',sum(len(x) for x in data.values()))
  continue
 rows=data['rows']
 print(file,'rows',len(rows),'interruptions',len(data['interrupted']),data['interrupted'][:2],'host',data['version'],'counters', [data[k] for k in ('external','exceptions','sockets','csp')])
 if 'qr-' in file:
  c=collections.Counter((j['kind'],j['afterReveal'],j['restored'],j['concealed']) for row in rows for j in row['scenarios'])
  print(c)
 if 'layout' in file:
  keyboard=[k for r in rows for k in r['keys']]
  issues=[z for x in keyboard for z in x['issues']]
  print('widths',sum(len(r['dimensions']) for r in rows),'keyboard',len(keyboard),'stops',sum(k['forward']+k['reverse'] for k in keyboard),'AX',sum((r.get('ax') or {}).get('roles',0) for r in rows),'unnamed',sum(len((r.get('ax') or {}).get('unnamed',[])) for r in rows),'zoom',sum(len(r['zoom']) for r in rows))
  print('immediate sampled overlaps',sum(len(k.get('immediate',[])) for k in keyboard))
  print('keyboard issue counts',collections.Counter((i['el'],i['hidden'],i['outside'],i['covered'],i['outline']) for i in issues))
  print('layout anomalies',collections.Counter(tuple((k,v) for k,v in x.items() if v and k not in ['width','scroll','theme','controls']) for r in rows for x in [*r['dimensions'],*r['zoom']] if not x['ok'] or not x.get('match',True) or x.get('ratio')!=x.get('measured')))
  t=[x for r in rows for x in r['tokens'].values()]
  if t:print('lowest contrast by token order',list(map(min,zip(*t))))
 if 'dialog' in file:
  states=[k for r in rows for k in r['states']]
  print('states',len(states),'modals',sum(k['modal'] for k in states),'measurements',sum(len(k['measurements']) for k in states),'stops',sum(k.get('focusStops',0) for k in states),'AX',sum((r.get('ax') or {}).get('roles',0) for r in states))
  print('issues',collections.Counter(x['name'] for x in states if x.get('escapes') or x.get('unmarked') or not x.get('openFocus',True) or (x['ax'] or {}).get('unnamed') or not all(m['ok'] for m in x['measurements'])))
  print('share viewer closures on window blur',sum(j.get('closedOnBlur',False) for j in states))
  print('guard failures',collections.Counter(k for r in rows for k,v in r['checks'].items() if not v))
 if 'nav' in file:
  print('archives',len(rows[0]['archives']),'trips',sum(len(r['targets']) for r in rows[1:]))
  print('failures',collections.Counter(k for x in [rows[0]['checks'],*rows[0]['archives'],*rows[1:],*[t for r in rows[1:] for t in r['targets']]] for k,v in x.items() if k!='wordList' and v==False))
