"""Generate only the nine R2 pages with the focus patch and refreshed CSP hashes."""
import importlib.util,hashlib,re,base64,sys
from pathlib import Path
if not __debug__:raise SystemExit('Assertions required')
root,patchfile,out=map(Path,sys.argv[1:])
assert not out.exists()
spec=importlib.util.spec_from_file_location('focus_patch',patchfile)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
def pin(s):return base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
def parts(s):return re.findall(r'<script[^>]*>(.*?)</script>',s,re.S)
for ed in ['B2','B3','B4']:
 for form in ['expert','workbench','watch-only']:
  rel=Path(ed)/'release'/(form+'.html')
  original=(root/rel).read_bytes().decode('utf-8')
  revised=module.patch(original,ed,form)
  assert len(parts(original))==len(parts(revised))>0
  for a,b in zip(parts(original),parts(revised)):
   assert pin(a) in original
   revised=revised.replace(pin(a),pin(b))
  (out/rel).parent.mkdir(parents=True,exist_ok=True)
  (out/rel).write_bytes(revised.encode('utf-8'))
