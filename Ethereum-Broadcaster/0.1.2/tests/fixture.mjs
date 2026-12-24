// In-memory parser fixtures. Invented scalars and repeated-byte placeholders.
// No keys, signer, wallet, user data, live provider or transaction file.
import {RLP} from '@ethereumjs/rlp';
import {bytesToHex,hexToBytes} from '@ethereumjs/util';
import {keccak_256} from '@noble/hashes/sha3.js';
export const target='0x'+'ab'.repeat(20);
export const contracts={
 USDC:'0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48',
 USDT:'0xdac17f958d2ee523a2206206994597c13d831ec7',
 DAI:'0x6b175474e89094c44da98b954eedeac495271d0f'
};
export const call=(q=1000010n)=>'0xa9059cbb'+'0'.repeat(24)+target.slice(2)+q.toString(16).padStart(64,'0');
export function fixture({type=2,chain=11155111,to=target,price=20000000000n,tip=1n,gas=21000n,nonce=7n,
  value=123456789012345678n,input='0x',v=type?0n:BigInt(35+2*chain),r=1n,s=2n,access=[],unsigned=false}={}) {
  const opaque=hexToBytes(input),address=hexToBytes(to);
  const fields=type?[chain,nonce,tip,price,gas,address,value,opaque,access]:[nonce,price,gas,address,value,opaque];
  if(!unsigned)fields.push(v,r,s);
  const encoded=RLP.encode(fields);
  const bytes=type?Uint8Array.of(type,...encoded):encoded;
  const num=x=>'0x'+x.toString(16);
  return {rawTransaction:bytesToHex(bytes),tx:{nonce:num(nonce),gasPrice:num(price),maxFeePerGas:type?num(price):null,
    maxPriorityFeePerGas:type?num(tip):null,gas:num(gas),to,value:num(value),input,
    v:num(v),r:num(r),s:num(s),hash:bytesToHex(keccak_256(bytes))}};
}
