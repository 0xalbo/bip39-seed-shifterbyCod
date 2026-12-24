# Every ZIP: checksum file, internal manifests, and byte comparison with the unpacked folders. Run from the build's parent folder.
import zipfile,hashlib,glob,re,os,sys
O=sys.argv[1];h=lambda b:hashlib.sha256(b).hexdigest();ent=lines=bad=man=0
for p in sorted(glob.glob(O+'/downloads/*.zip')):
  z=zipfile.ZipFile(p);assert z.testzip() is None;N=[n for n in z.namelist() if not n.endswith('/')];ent+=len(N)
  for n in N:
    f=O+'/'+os.path.basename(p)[:-4]+'/'+n
    if not os.path.exists(f) or open(f,'rb').read()!=z.read(n):bad+=1;print('folder differs',n)
    if re.search(r'SHA256SUMS[^/]*$',n):
      man+=1;base=n.rpartition('/')[0]
      for l in z.read(n).decode().splitlines():
        q=re.match(r'([0-9a-f]{64})\s+\*?(?:\./)?(.+)$',l)
        if q:
          lines+=1;t=(base+'/' if base else '')+q[2]
          if t not in N or h(z.read(t))!=q[1]:bad+=1;print('MISMATCH',n,t)
print('ZIP entries',ent,'manifests',man,'lines',lines,'problems',bad)
sys.exit(1 if bad or not lines else 0)
