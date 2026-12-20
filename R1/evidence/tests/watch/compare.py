import json,sys,re,importlib.metadata
from embit import bip32,script
from embit.networks import NETWORKS
from embit.descriptor.checksum import add_checksum
xpub=sys.stdin.read()
assert re.fullmatch(r'xpub[1-9A-HJ-NP-Za-km-z]{107,108}', xpub)
key=bip32.HDKey.from_base58(xpub)
assert not key.is_private and key.depth==3 and key.child_number==2**31
def item(b,i):
    child=key.derive([b,i])
    return [script.p2wpkh(child).address(),child.sec().hex()]
rows=[[item(b,i) for i in range(40)] for b in (0,1)]
# BIP84 published account 0, external 0/0.
assert rows[0][0][0]=='bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu'
print(json.dumps(dict(rows=rows,last=item(0,2**31-1),zpub=key.to_base58(NETWORKS['main']['zpub']),desc=[add_checksum(f"wpkh([73c5da0a/84'/0'/0']{xpub}/{b}/*)") for b in [0,1]],version=importlib.metadata.version('embit'))))
