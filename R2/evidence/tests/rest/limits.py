"""Disposable BIP39 test-only endpoint references. Pipe directly to limits.cjs."""
import json,sys
from pathlib import Path
if sys.argv != [sys.argv[0], '--pipe-to-test'] or sys.stdout.isatty():
    raise SystemExit('Only use with the test harness')
sys.path.insert(0,str(Path(__file__).resolve().parent))
from vectors import Mnemonic, public_rows
from importlib.metadata import version
public = Mnemonic('english').to_mnemonic(bytes(16))
limit = 2**31 - 1
start = limit - 19
print(json.dumps(dict(versions={n:version(n) for n in ('mnemonic','embit','eth-keys')},
    taproot=public_rows(public,'','86',network='test',change=1,account=limit,start=start,count=20),
    standard=public_rows(public,'','evm',account=limit,start=start,count=20),
    accounts=public_rows(public,'','evm-account',account=start,count=20))))
