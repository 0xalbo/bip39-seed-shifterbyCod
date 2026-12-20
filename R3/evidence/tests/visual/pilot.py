from pathlib import Path
from patch import patch
from hashlib import sha256
import os, re,sys,base64
def pin(s):return base64.b64encode(sha256(s.encode()).digest()).decode()
a=Path(os.environ['A']);dest=Path(sys.argv[1]);dest.mkdir()
for file in a.rglob('*.html'):
 rel=file.relative_to(a);form=file.stem
 ed='' if len(rel.parts)==1 else rel.parts[0]
 s=file.read_text();t=patch(s,ed,form)
 old=s.partition('<style>')[2].partition('</style>')[0]
 new=t.partition('<style>')[2].partition('</style>')[0]
 t=t.replace(pin(old),pin(new))
 w=dest/rel;w.parent.mkdir(exist_ok=True,parents=True);w.write_text(t)
