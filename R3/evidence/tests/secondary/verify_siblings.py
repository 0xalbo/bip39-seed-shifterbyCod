"""Compare each standalone ZIP byte-for-byte to the bundled one before checking the trees."""
import sys
from zipfile import ZipFile
from pathlib import Path
from replay import sha, save, validate, editions

archive,root,output=map(lambda p:Path(p).resolve(),sys.argv[1:])
assert not output.exists()
pins=validate(archive,root)
result={"collection":pins["combined"],"editions":{}}
with ZipFile(archive) as z:
    for ed,name in editions.items():
        member=ed+"/"+name+".zip"
        standalone="Seed-Shifter-"+ed+"-"+name+"-R3.zip"
        data=(archive.parent/standalone).read_bytes()
        assert data==z.read(member)
        assert pins['editions'][ed]==sha(data)
        result['editions'][ed]={"filename":standalone,"nested":member,"identical":True,"sha256":sha(data),"members":84}
save(output,result)
