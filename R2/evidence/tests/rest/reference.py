"""Test-only public fixtures. Uses existing embit, mnemonic and eth-keys libraries."""
import json, sys
from pathlib import Path
if sys.argv != [sys.argv[0], '--pipe-to-test'] or sys.stdout.isatty():
    raise SystemExit('Only use with the test harness')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vectors import Mnemonic, public_rows, bip32, PublicKey, script, networks
from embit.descriptor.checksum import add_checksum
from importlib.metadata import version

dictionary = Mnemonic("english")
sample = dictionary.to_mnemonic(bytes(16))
root = bip32.HDKey.from_seed(dictionary.to_seed(sample))
profiles={}
for typ in ('44','49','84','86'):
    profiles[typ] = dict(main=public_rows(sample,'',typ),test=public_rows(sample,'',typ,network='test',count=5,change=1,account=2,start=3))
for typ in ('evm','evm-account','evm-legacy'):
    profiles[typ] = dict(main=public_rows(sample,'',typ,count=5))
phrases = ['caf\u00e9','cafe\u0301','Caf\u00e9',' caf\u00e9','caf\u00e9 ']
passchecks = [dict(test=s, rows=public_rows(sample,s,'84')) for s in phrases]
assert passchecks[0]['rows']==passchecks[1]['rows']
assert len({r['rows'][0]['address'] for r in passchecks})==4

def custom(typ, net, stem, initial=0, hard=False, size=2):
    rows=[]
    for n in range(initial,initial+size):
        path=f"{stem}/{n}"+("'" if hard else "")
        p=root.derive(path).to_public()
        if typ=='evm':
            addr=PublicKey.from_compressed_bytes(p.sec()).to_checksum_address()
        else:
            addr={"44":script.p2pkh,"84":script.p2wpkh,"86":script.p2tr}[typ](p).address(networks.NETWORKS[net])
        rows.append(dict(path=path,address=addr))
    return dict(kind=typ,network=net+'net',rows=rows)

exact=[custom('84','main','m'),custom('84','test',"m/84'/1'/3'/1",2),custom('44','main',"m/44'/0'",9,True),custom('86','main','m/1/2/3/4/5/6/7/8/9',0,True),custom('evm','main',"m/44'/60'/0'/0",9),custom('84','main',"m/0",2147483647,True,1)]
accounts=[]
for typ in ('49','84'):
    for coin,net in enumerate(('main','test')):
        stem=f"m/{typ}'/{coin}'/0'"
        acct=root.derive(stem).to_public()
        vs=networks.NETWORKS[net]
        neutral=acct.to_base58(vs['xpub'])
        alt=acct.to_base58(vs['ypub' if typ=='49' else 'zpub'])
        body=f"[{root.my_fingerprint.hex()}{stem[1:]}]{neutral}/0/*"
        desc=add_checksum(f'sh(wpkh({body}))' if typ=='49' else f'wpkh({body})')
        accounts.append(dict(kind=typ,network=net+'net',inputs=[neutral,alt,desc],rows=public_rows(sample,'',typ,network=net,count=2)))
print(json.dumps(dict(
    versions={n:version(n) for n in ['mnemonic','embit','eth-keys']},
    profiles=profiles, exact=exact, accounts=accounts, passes=passchecks,
    last=public_rows(sample,'','84',start=2147483647,count=1),
    receive=public_rows(sample,'','84',count=10), change=public_rows(sample,'','84',change=1,count=10),
    branch=public_rows(sample,'','84',change=1,account=1,start=5,count=2),
    samples=[dict(text=dictionary.to_mnemonic(bytes(n)),hex='00'*n,binary='0'*n*8,
                  rows=public_rows(dictionary.to_mnemonic(bytes(n)),'','84')) for n in range(16,33,4)]
)))
