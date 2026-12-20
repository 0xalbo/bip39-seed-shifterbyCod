"""Check page identity in both extraction paths. Report edition-relative file IDs only."""
import sys,json,hashlib
from pathlib import Path
root=Path(sys.argv[1]).resolve()
summary={}
for n in ['Flexible-Dice','B2','B3','B4']:
 d=root/n
 z=[]
 for p in sorted(d.rglob('*.html')):
  b=p.read_bytes()
  s=b.decode()
  z.append({'path':p.relative_to(d).as_posix(),'sha256':hashlib.sha256(b).hexdigest(),'label':'R2' in s.split('<title>')[1].split('</title>')[0],'lang':'lang="en"' in s[:100],'viewport':'<meta name="viewport"' in s,'oneTitle':s.count('<title>')==1})
  if n!='Flexible-Dice':
   assert b==(root/'Flexible-Dice'/n/p.relative_to(d)).read_bytes()
 assert len(z)==(19 if n=='Flexible-Dice' else 6)
 assert all(all(i.values()) for i in z)
 summary[n]=z
print(json.dumps(summary,indent=1))
