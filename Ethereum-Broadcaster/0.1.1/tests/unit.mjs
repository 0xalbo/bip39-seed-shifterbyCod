import test from 'node:test';
import assert from 'node:assert/strict';
import {fixture,contracts,call,target} from './fixture.mjs';
import {decode,InputError} from '../src/decode.js';
for(const chain of [1,11155111]) for(const type of [0,2]) for(const nonce of [0n,7n,4294967295n]){
 test('ETH '+chain+' type '+type+' nonce '+nonce,()=>{
  const f=fixture({chain,type,nonce});
  const d=decode(f.rawTransaction);
  assert.deepEqual(decode('  '+JSON.stringify(f,null,2)+'\n'),d);
  assert.equal(d.chain,chain);assert.equal(d.nonce,String(nonce));assert.equal(d.type,type?'EIP-1559':'EIP-155');
  assert.equal(d.hash,f.tx.hash);assert.ok(Object.isFrozen(d));
  assert.match(d.from,/^0x[0-9a-f]{40}$/i);assert.equal(d.to.toLowerCase(),target);
  assert.equal(d.amount,'0.123456789012345678');assert.equal(d.max,'0.00042');assert.equal(d.total,'0.123876789012345678');
 });
}
const token={chain:1,to:contracts.USDC,gas:50000n,value:0n,input:call()};
for (const [symbol,to] of Object.entries(contracts)){
 test(symbol+' contract, beneficiary and exact decimals',()=>{
  const f=fixture({...token,to});
  const d=decode(JSON.stringify(f));assert.deepEqual(d,decode(f.rawTransaction));assert.equal(d.symbol,symbol);
  assert.equal(d.to.toLowerCase(),target);assert.equal(d.contract.toLowerCase(),to);
  assert.equal(d.total,null);assert.equal(d.max,'0.001');assert.equal(d.amount,symbol==='DAI'?'0.00000000000100001':'1.00001');
 });
}
test('no floating point rounding at one wei',()=>assert.equal(decode(fixture({value:1n}).rawTransaction).amount,'0.000000000000000001'));
const bad={unsigned:{unsigned:true},unprotected:{type:0,v:27n},legacyUnsigned:{type:0,unsigned:true},oldType:{type:1},chain:{chain:10},
 wrongLegacy:{type:0,chain:10},nonce:{nonce:4294967296n},r:{r:0n},s:{s:0n},highS:{s:1n<<255n},parity:{v:3n},
 shortGas:{gas:20000n},price:{price:100000000001n},priority:{tip:20000000001n},zero:{value:0n},large:{value:1000000000000000001n},
 noTo:{to:'0x'},reserved:{to:'0x'+'00'.repeat(20)},arbitrary:{input:'0xaabb'},knownToken:{chain:1,to:contracts.USDT},access:{access:[[new Uint8Array(20),[]]]},
 unknown:{...token,to:target},approval:{...token,input:call().replace('a9059cbb','095ea7b3')},padded:{...token,input:call()+'00'},
 wrongTokenChain:{...token,chain:11155111},legacyToken:{...token,type:0},tokenPlusValue:{...token,value:1n},
 gasCap:{...token,gas:250001n},noTokens:{...token,input:call(0n)},reservedTokenTo:{...token,input:call().replace('ab'.repeat(20),'00'.repeat(20))}};
for(const [n,o] of Object.entries(bad)) test('reject '+n,()=>assert.throws(()=>decode(fixture(o).rawTransaction),InputError));
for(const key of Object.keys(fixture().tx))test('reject changed JSON '+key,()=>{
 const f=fixture();f.tx[key]=key==='hash'?'0x'+'00'.repeat(32):'0xff';assert.throws(()=>decode(JSON.stringify(f)),InputError);
});
const f=fixture(), json=JSON.stringify(f);
for(const [name,s] of Object.entries({short:'0x12',sig:'0x'+'ab'.repeat(65),hash:f.tx.hash,huge:'0x'+'ab'.repeat(1024),
 trailing:f.rawTransaction+'00',missing:json.slice(0,-1),duplicate:json.replace('"gas":','"gas":"0x0","gas":'),
 unknown:JSON.stringify({...f,other:true}),phrase:'these are not any wallet words',qr:'UR:ETH-SIGNATURE/invalid',unsigned:'{}',
 tooLong:' '.repeat(8193)+json,odd:f.rawTransaction+'a'}))test('reject '+name,()=>assert.throws(()=>decode(s),InputError));
