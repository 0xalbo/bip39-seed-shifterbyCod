"""Count bundled notices and compare each member with the pinned R2 distribution."""
from pathlib import Path
import hashlib, json, sys, re
if not __debug__: raise SystemExit('Assertions required')
old,app=map(Path,sys.argv[1:])
report={'basis':'Bundled notice labels only. No upstream lockfile or package authenticity guarantee.', 'editions':{}}
for ed in ['B2','B3','B4']:
 def read(folder):
  d=folder/ed/'Notices'
  return {p.relative_to(d).as_posix():p.read_bytes() for p in d.rglob('*') if p.is_file()}
 entries=read(app)
 assert len(entries)==75 and entries==read(old)
 text=entries['NOTICES.txt'].decode()
 assert 'jsQR modified for strict mode' in text
 labels=re.findall(r'^(?:@|[a-z0-9-]+ [0-9]+\.[0-9]+\.|MyEtherWallet ).*$',text,re.M)
 assert len(labels)==24 and report.setdefault('labels',labels)==labels
 report['editions'][ed]={'count':len(entries),'sha256Main':hashlib.sha256(entries['NOTICES.txt']).hexdigest()}
print(json.dumps(report,indent=2))
