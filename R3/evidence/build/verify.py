"""Read the four R3 downloads. Compare to both independent builds and extract into a fresh directory."""
from pathlib import Path
from audit_packages import check,content,sha,manifest
from zipfile import ZipFile
import re,sys,json,hashlib,unicodedata
def tree(root):
 return {f.relative_to(root).as_posix():f.read_bytes() for f in sorted(root.rglob('*')) if f.is_file() and not f.is_symlink()}
def run(r2,app,second,dest,output):
 if dest.exists() or output.exists():raise ValueError('Fresh destination and report required')
 ref=content(r2.read_bytes())
 assert sha(r2.read_bytes())=='9d656a97815ae1042e230f423046155829d7aafbc28654ab80c831e212052e35'
 zipname='Seed-Shifter-Flexible-Dice-R3-All.zip'
 pkg=app/'downloads'/zipname
 r=check(pkg)
 assert r['members']==258 and r['pins']==257 and len(r['html'])==19
 assert all(not (e['unpinned'] or e['missing'] or e['externalTags']) and e['none'] and e['connectNone'] for e in r['html'].values())
 r['newBuildIdentical']=True
 r['packageHashes']={}
 eds=dict(B2='Classic',B3='Lite',B4='Pro')
 for directory,name in [('Flexible-Dice',zipname)]+[(k,f'Seed-Shifter-{k}-{n}-R3.zip') for k,n in eds.items()]:
  path=app/'downloads'/name
  raw=path.read_bytes();assert raw==(second/'downloads'/name).read_bytes()
  r['packageHashes'][name]=sha(raw)
  f=content(raw)
  assert manifest(f)==(257 if directory=='Flexible-Dice' else 83)
  with ZipFile(path) as z:
   assert z.namelist()==sorted(f)
   assert not z.comment
   for i in z.infolist():
    assert i.create_system==3 and i.create_version==i.extract_version==20
    assert i.date_time==(2026,12,20,0,0,0) and i.compress_type==8
    assert not (i.extra or i.comment or i.flag_bits) and i.filename.isascii()
    assert i.external_attr==(0o100644<<16)
   z.extractall(dest/directory)
  assert tree(dest/directory)==f
  if directory=='Flexible-Dice':
   allfiles=f
   assert f==tree(app/directory)==tree(second/directory)
  else:
   assert f=={k[3:]:v for k,v in allfiles.items() if k.startswith(directory+'/') and not k.endswith('.zip')}
   assert raw==allfiles[directory+'/'+eds[directory]+'.zip']
   assert sum('Notices/' in k for k in f)==75
   assert all(f[k]==ref[directory+'/'+k] for k in f if k.startswith('Notices/'))
   assert b'A failed pair requires a fresh trusted pair' not in f['START-HERE.txt']
 d=allfiles['index.html'].decode()
 for ed,name in eds.items():
  region=d.split('id="files-'+ed+'"')[1].split('id="files-')[0]
  zz=ed+'/'+name+'.zip'
  assert name+'.zip · %.2f MB'%(len(allfiles[zz])/1e6) in region
  assert f'{name}.zip · {len(allfiles[zz]):,} bytes' in region
  digests=re.findall('<strong>([^<]*)</strong><code>([0-9a-f]{64})</code>',region)
  paths={zz if k.startswith('SHA-256 · ') else ed+'/'+k:v for k,v in digests}
  assert len(paths)==len(digests)==84 and all(sha(allfiles[k])==v for k,v in paths.items())
 r['launcherDigests']=252
 r['changed']={k:dict(old=sha(ref[k]),new=sha(v)) for k,v in allfiles.items() if ref[k]!=v}
 assert len(r['changed'])==30 and set(allfiles)==set(ref)
 for k in r['html']:
  def policy(x):
   m=re.search('http-equiv="Content-Security-Policy" content="([^"]+)"',x.decode(),re.I)
   return re.sub("'sha256-[^']+'","'sha256-'",m[1])
  assert policy(allfiles[k])==policy(ref[k])
  assert 'R3' in re.search(r'<title>(.*?)</title>',allfiles[k].decode())[1]
 output.write_bytes((json.dumps(r,indent=2)+'\n').encode())
 print(r['packageHashes'])
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Assertions required')
 run(*(Path(x) for x in sys.argv[1:]))
