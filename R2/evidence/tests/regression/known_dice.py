"""In-memory reference conversion for invented practice cases. No test secrets printed."""
import hashlib,json
from mnemonic import Mnemonic
m=Mnemonic('english')
cases=[]
for bits,n in zip([128,160,192,224,256],[55,67,80,92,105]):
 for rule in ['seed','ian','literal']:
  if rule=='literal' and bits not in [128,256]:continue
  length=n if rule=='seed' else {128:50,160:62,192:75,224:87,256:100}[bits]
  sample=('1234564326513'*10)[:length]
  if rule=='seed':
   value=int(''.join(str(int(x)-1) for x in sample),6)
   assert value<6**length//(1<<bits)*(1<<bits)
   entropy=(value%(1<<bits)).to_bytes(bits//8,'big')
  else:entropy=hashlib.sha256((sample if rule=='literal' else sample.replace('6','0')).encode('ascii')).digest()[:bits//8]
  cases.append([bits,rule,sample,m.to_mnemonic(entropy)])
import sys
if not sys.stdout.isatty() and sys.argv[1:]==['--test-pipe']:print(json.dumps(cases))
