"""Read-only checksum, file equality, CSP and local link checks. Public app distributions only."""
import io, hashlib, base64, re, collections, zipfile, json
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import posixpath, stat,sys

def sha(x):return hashlib.sha256(x).hexdigest()
def content(raw):
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert len(z.infolist())<=500 and sum(i.file_size for i in z.infolist())<80000000
  seen=set()
  for i in z.infolist():
   s=i.filename
   assert s==i.orig_filename and not stat.S_ISLNK(i.external_attr>>16) and not i.flag_bits&1
   assert not re.search(r'[:\\\x00-\x1f]',s) and not any(x in ('','.','..') or x.endswith((' ','.')) for x in s.split('/'))
   assert s.casefold() not in seen
   seen.add(s.casefold())
  assert not z.testzip()
  return {n:z.read(n) for n in z.namelist()}
def manifest(entries):
 d={}
 for l in entries['SHA256SUMS'].decode('utf8').splitlines():
  h,k=l.split('  ',1)
  assert k not in d and sha(entries[k])==h
  d[k]=h
 assert set(d)==set(entries)-{'SHA256SUMS'}
 return len(d)
class Links(HTMLParser):
 def __init__(self):
  super().__init__(); self.csp=''; self.links=[];self.external=[];self.ids=set()
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if a.get('http-equiv','').lower()=='content-security-policy':self.csp=a['content']
  if 'id' in a:self.ids.add(a['id'])
  for k in ('href','src','action','poster'):
   v=a.get(k)
   if not v or v.startswith(('#','data:')):continue
   u=urlsplit(v)
   if u.scheme or u.netloc:self.external.append(tag)
   else:self.links.append(unquote(u.path))
def check(p):
 raw=p.read_bytes()
 f=content(raw)
 r=dict(package=p.name,sha256=sha(raw),members=len(f),pins=manifest(f),editions={},html={},fileHashes={k:sha(b) for k,b in f.items()})
 for i,n in enumerate(['Classic','Lite','Pro'],2):
  pre='B%d/'%i
  name=pre+n+'.zip'
  z=content(f[name])
  assert z=={k[len(pre):]:b for k,b in f.items() if k.startswith(pre) and k!=name}
  r['editions'][pre[:-1]]=dict(sha256=sha(f[name]),members=len(z),pins=manifest(z),equal=True)
 for n,b in f.items():
  if not n.endswith('.html'):continue
  s=b.decode('utf-8')
  a=Links();a.feed(s)
  missing=[v for v in a.links if posixpath.normpath(posixpath.join(posixpath.dirname(n),v)) not in f]
  pins=re.findall(r"'sha256-([A-Za-z0-9+/=]+)'",a.csp)
  scripts=[]
  for tag,inner in re.findall(r'<(script|style)\b[^>]*>(.*?)</\1\s*>',s,re.S|re.I):
   h=base64.b64encode(hashlib.sha256(inner.replace('\r\n','\n').encode()).digest()).decode()
   scripts.append(h in pins)
  r['html'][n]=dict(bytes=len(b),pins=len(pins),scriptsStyles=len(scripts),unpinned=scripts.count(False),none="default-src 'none'" in a.csp,connectNone="connect-src 'none'" in a.csp,externalTags=a.external,localLinks=len(a.links),missing=missing)
 return r
if __name__=='__main__':
 for path in sys.argv[1:]:
  p=Path(path)
  r=check(p)
  print(p.name,r['members'],len(r['html']),sum(x['unpinned'] for x in r['html'].values()),sum(len(x['missing']) for x in r['html'].values()))
  Path(p.stem+'.json').write_text(json.dumps(r,indent=2)+'\n')
