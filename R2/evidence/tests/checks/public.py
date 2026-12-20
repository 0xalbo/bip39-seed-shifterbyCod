"""Isolated public output checks. JSON through an in-memory parent pipe only."""
import io,sys,json,base64,importlib.metadata
import zxingcpp
from PIL import Image
from embit import bip32,script
from mnemonic import Mnemonic
method,data=json.load(sys.stdin)
if method=='card':
 root=bip32.HDKey.from_seed(Mnemonic.to_seed(Mnemonic('english').to_mnemonic(bytes(16)), ''))
 assert len(data)==3
 for (p,a),suffix in zip(data,['0/0','0/1','1/0']):
  assert p=="m/84'/0'/0'/"+suffix and script.p2wpkh(root.derive(p).get_public_key()).address()==a
 print('OK')
elif method=='qr':
 png,expected=data
 img=Image.open(io.BytesIO(base64.b64decode(png)))
 rows=zxingcpp.read_barcodes(img)
 assert len(rows)==1 and rows[0].bytes==expected.encode('ascii')
 print('OK')
else: raise ValueError('unknown check')
