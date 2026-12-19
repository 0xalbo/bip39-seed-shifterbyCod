from pathlib import Path
from hashlib import sha256
from base64 import b64encode
import io, zipfile, sys, re
HERE = Path(__file__).resolve().parent
def sha(x):return sha256(x).hexdigest()
def pin(x):return 'sha256-'+b64encode(sha256(x.encode()).digest()).decode()
def scripts(x):return re.findall(br'<script\b[^>]*>(.*?)</script>',x,re.I|re.S)
def once(text,x,y):
    if text.count(x)!=1:raise ValueError('Expected unique source match '+x[:60])
    return text.replace(x,y)

def manifest(fs):
    return ''.join(sha(v)+'  '+n+'\n' for n,v in sorted(fs.items()) if n!='SHA256SUMS').encode()
def archive(fs):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        for n,v in sorted(fs.items()):
            assert not Path(n).is_absolute() and '..' not in Path(n).parts and '\\' not in n
            info=zipfile.ZipInfo(n,(1980,1,1,0,0,0))
            info.external_attr=0o100644<<16
            info.create_system=3
            z.writestr(info,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=7)
    result=buf.getvalue()
    assert unpack(result)==fs
    return result
def unpack(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and len(set(n.lower() for n in z.namelist()))==len(z.namelist())
        fs={n:z.read(n) for n in z.namelist()}
        assert manifest(fs)==fs['SHA256SUMS']
        return fs

def read(name):return (HERE/name).read_text(encoding="utf-8")

BASE = "36a3459efd3afda8130f0e3fc9c4268247f8d28d13b3753e625861f806b80b2e"
TOOLS = ["release/expert.html","release/workbench.html"]
def patch(source, edition, tool):
    assert "function un(e)" in source and "return Pa(t,Le)" in source
    code = read("word-check.js").replace("__B2_CASE__", "true" if edition=="B2" else "false")
    hook="r.focus({preventScroll:!0})}function Zt()"
    changes=[(hook,"r.focus({preventScroll:!0});checkEnglishForm()}function Zt()")]
    if edition != "B3":
        if tool==TOOLS[0]:
            anchor="ee),v(1,ur[T],_)}async function b(T,L)"
            attach='ee),v(1,ur[T],_);if(T==="words")attachEnglishCheck(S,ee,null,W)}async function b(T,L)'
        else:
            anchor="ee),I(1,Pr[N],L)}async function b(N,_)"
            attach='ee),I(1,Pr[N],L);if(N==="words")attachEnglishCheck(k,ee,null,Y)}async function b(N,_)'
        changes.append((anchor,attach))
    last = "zy($v);})();" if tool==TOOLS[0] else "zy();})();"
    assert source.rstrip().endswith(last)
    changes.append((last,"\n"+code+"\n"+last))
    js=source
    for old,new in changes:js=once(js,old,new)
    restored=js
    for old,new in reversed(changes):restored=once(restored,new,old)
    assert restored==source
    return js
def update(raw,edition,tool):
    doc=raw.decode()
    assert len(scripts(raw))==2
    js=scripts(raw)[1].decode()
    css=doc.split('<style>')[1].split('</style>')[0]
    for before,after in ((js,patch(js,edition,tool)),(css,css+'\n'+read('word-check.css'))):
        doc=once(once(doc,before,after),pin(before),pin(after))
    result=doc.encode()
    assert scripts(raw)[0]==scripts(result)[0] and len(scripts(result))==2
    csp=doc.split('http-equiv="Content-Security-Policy" content="')[1].split('"')[0]
    assert "connect-src 'none'" in csp and "default-src 'none'" in csp and "unsafe-" not in csp
    assert all("'"+pin(i.decode())+"'" in csp for i in scripts(result))
    assert "'"+pin(doc.split('<style>')[1].split('</style>')[0])+"'" in csp
    return result
def build(raw):
    assert sha(raw)==BASE
    old=unpack(raw)
    tree=old.copy()
    doc=tree['index.html'].decode()
    changed={'TESTS.txt','SHA256SUMS','index.html'}
    packages={}
    for ed,label in [('B2','Classic'),('B3','Lite'),('B4','Pro')]:
        nested=f"{ed}/{label}.zip"
        files=unpack(old[nested])
        assert all(old[ed+"/"+k]==v for k,v in files.items())
        for tool in TOOLS:files[tool]=update(files[tool],ed,tool)
        files["SHA256SUMS"]=manifest(files)
        for k,v in files.items():tree[ed+"/"+k]=v
        z=tree[nested]=archive(files)
        packages[f"Seed-Shifter-{ed}-{label}-Word-Check.zip"]=z
        for name in [nested]+[ed+'/'+tool for tool in TOOLS]:
            doc=once(doc,sha(old[name]),sha(tree[name]))
            changed.add(name)
        changed.add(ed+"/SHA256SUMS")
        doc=once(doc,f"{len(old[nested]):,} bytes",f"{len(z):,} bytes")
        before,after=[f"{len(x)/1e6:.2f} MB" for x in (old[nested],z)]
        for prefix,count in ((f'Download {label}.zip</span><small class="web">',2 if ed=="B3" else 1),(f"{label}.zip · ",1)):
            assert doc.count(prefix+before)==count
            doc=doc.replace(prefix+before,prefix+after)
        assert all(sha(v) in doc for k,v in files.items() if k!='SHA256SUMS')
    notice='This experimental copy has no independent review.'
    doc=once(doc,notice,'All three editions now check English seed words while you type or paste. A valid checksum cannot confirm wallet identity. '+notice)
    tree['index.html']=doc.encode()
    assert scripts(tree['index.html'])==scripts(old['index.html'])
    tree['TESTS.txt']=(read("WORD-CHECK.txt")+"\n\nEarlier Dice Replay package notes\n\n").encode()+old['TESTS.txt']
    tree['SHA256SUMS']=manifest(tree)
    assert {k for k,v in tree.items() if old[k]!=v}==changed
    packages['Seed-Shifter-Word-Check-All.zip']=archive(tree)
    return packages,tree

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use Python without -O')
    source,output=map(lambda name:Path(name).resolve(),sys.argv[1:3])
    packages,tree=build(source.read_bytes())
    packages['SHA256SUMS.txt']=manifest(packages)
    for directory,items in [('packages',packages),('app',tree)]:
        for key,body in items.items():
            target=output/directory/key
            target.parent.mkdir(exist_ok=True,parents=True)
            target.write_bytes(body)
    print(packages['SHA256SUMS.txt'].decode())
