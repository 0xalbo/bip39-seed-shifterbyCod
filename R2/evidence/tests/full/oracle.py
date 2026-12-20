"""Disposable offline fixture comparisons over private process pipes only."""
import base64
import hashlib
import io
import json
import sys
from importlib.metadata import version

import zxingcpp
from PIL import Image
from mnemonic import Mnemonic
from embit import bip32, bip39, networks, script

english = Mnemonic('english')
indices = {word:i for i,word in enumerate(english.wordlist)}

def validate(q):
    if q['op']=='versions':
        return {p:version(p) for p in ('Pillow','zxing-cpp','mnemonic','embit')}
    if q['op']=='vectors':
        return {n:english.to_mnemonic(bytes(range(n//8))) for n in (128,160,192,224,256)}
    phrase=q['words']
    bits=q['bits']
    if not english.check(phrase) or len(phrase.split())!=bits*3//32:
        return {'checksum':False}
    if q['op']=='check':
        answer={'checksum':True}
        if 'rolls' in q:
            rolls=q['rolls']
            assert all(d in '123456' for d in rolls)
            if q['rule']=='seed':
                value=int(''.join(str(int(d)-1) for d in rolls),6)
                limit=6**len(rolls)//(1<<bits)*(1<<bits)
                assert value<limit
                expected=(value%(1<<bits)).to_bytes(bits//8,'big')
            else:
                assert q['rule'] in ('literal','ian')
                text=rolls if q['rule']=='literal' else rolls.replace('6','0')
                expected=hashlib.sha256(text.encode('ascii')).digest()[:bits//8]
            answer['deterministic']=english.to_mnemonic(expected)==phrase
        if 'rows' in q:
            root=bip32.HDKey.from_seed(bip39.mnemonic_to_seed(phrase))
            paths=["m/84'/1'/0'/0/"+str(i) for i in range(2)]
            expected=[[p,script.p2wpkh(root.derive(p).get_public_key()).address(networks.NETWORKS['test'])] for p in paths]
            answer['rows']=expected==q['rows']
        return answer
    positions=[indices[w] for w in phrase.split()]
    if q['op']=='positions':
        return q['display']==[i+q['base'] for i in positions]
    assert q['op']=='decode'
    image=Image.open(io.BytesIO(base64.b64decode(q['png']))).convert('RGB')
    payload={
        'words':phrase.encode('ascii'),
        'standard':''.join(f'{i:04}' for i in positions).encode('ascii'),
        'compact':bytes(english.to_entropy(phrase))
    }[q['type']]
    def matches(pic):
        parsed=zxingcpp.read_barcode(pic,formats=zxingcpp.BarcodeFormat.QRCode)
        return bool(parsed and parsed.valid and parsed.bytes==payload)
    answer={'decoded':matches(image)}
    if q.get('controls'):
        samples={}
        for x,y in [(2048,1024),(2049,1022),(2048,1025)]:
            canvas=Image.new('RGB',(x,y),'white')
            canvas.paste(image.resize((864,864),Image.Resampling.NEAREST),((x-864)//2,(y-864)//2))
            output=io.BytesIO()
            canvas.save(output,format='PNG')
            samples[str(x)+'x'+str(y)]=output.getvalue()
        output=io.BytesIO()
        image.save(output,format='JPEG',quality=95,progressive=False)
        jpeg=output.getvalue()
        samples['jpeg']=jpeg
        samples['metadata']=jpeg[:2]+b'\xff\xe2\x00\x06TEST'+jpeg[2:]
        answer['controlsValid']=all(matches(Image.open(io.BytesIO(data))) for data in samples.values())
        answer['controls']={name:base64.b64encode(data).decode() for name,data in samples.items()}
    return answer

if __name__=='__main__' and sys.argv[1:]==['--test-pipe'] and not sys.stdin.isatty() and not sys.stdout.isatty():
    for line in sys.stdin:
        try:
            out=validate(json.loads(line))
        except Exception as exc:
            out={'failed':type(exc).__name__}
        print(json.dumps(out),flush=True)
