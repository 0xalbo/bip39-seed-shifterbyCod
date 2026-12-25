import {Common, Mainnet, Sepolia} from '@ethereumjs/common';
import {createLegacyTxFromRLP, createFeeMarket1559TxFromRLP} from '@ethereumjs/tx';
import {RLP} from '@ethereumjs/rlp';
import {hexToBytes, bytesToHex, bytesToBigInt, toChecksumAddress} from '@ethereumjs/util';

const tokens = new Map([
  ['0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48', ['USDC',6]],
  ['0xdac17f958d2ee523a2206206994597c13d831ec7', ['USDT',6]],
  ['0x6b175474e89094c44da98b954eedeac495271d0f', ['DAI',18]]
]);
export class InputError extends Error {}
function requireInput(ok,message) { if (!ok) throw new InputError(message); }
export function decimal(n,precision=18) {
  const s = n.toString().padStart(precision+1,'0');
  const tail = s.slice(-precision).replace(/0+$/,'');
  return s.slice(0,-precision) + (tail ? '.'+tail : '');
}
const validHex = s => typeof s==='string' && /^0x(?:[a-fA-F0-9]{2})+$/.test(s);
const unsupported = 'Use a B2 or B4 transfer of ETH, USDC, USDT or DAI. Other contract calls are unsupported.';
const malformed = 'Could not verify these bytes. Use the full raw signed transaction from the final offline screen.';
const wrongData = 'This looks like a hash, key or signature. Only enter the full signed transaction.';

function unpack(text) {
  requireInput(typeof text === 'string' && text.length <= 8192, 'Use an export up to 8 KB.');
  const input = text.trim();
  requireInput(input.length, 'Paste signed hex or open a signed export first.');
  if (!input.startsWith('{')) return [input,null];
  let json;
  try { json = JSON.parse(input); } catch { throw new InputError('This JSON is incomplete. Open the original signed JSON file.'); }
  // B2 and B4 export only a flat tx object plus rawTransaction. Forbid ambiguous names.
  requireInput(Object.keys(json).sort().join() === 'rawTransaction,tx' && json.tx &&
    typeof json.tx === 'object' && !Array.isArray(json.tx) &&
    (input.match(/"\w+"\s*:/g)||[]).length===14 &&
    !input.includes('\\') && (input.match(/"rawTransaction"\s*:/g)||[]).length===1 &&
    (input.match(/"tx"\s*:/g)||[]).length===1 &&
    (input.match(/"hash"\s*:/g)||[]).length===1 &&
    typeof json.tx.hash === 'string' && /^0x[\da-f]{64}$/i.test(json.tx.hash),
    'Choose “Save signed JSON” on the final offline screen. Unsigned helper files cannot be used.');
  return [json.rawTransaction,json.tx];
}

function checkMetadata(meta,tx,typed,hash) {
  if (!meta) return;
  const match = 'The JSON details disagree with the signed bytes. Stop and check the offline original.';
  requireInput(meta.hash.toLowerCase()===hash,match);
  const numberFields={nonce:tx.nonce,gasPrice:typed?tx.maxFeePerGas:tx.gasPrice,
    maxFeePerGas:typed?tx.maxFeePerGas:null,maxPriorityFeePerGas:typed?tx.maxPriorityFeePerGas:null,
    gas:tx.gasLimit,value:tx.value,v:tx.v,r:tx.r,s:tx.s};
  requireInput(Object.keys(meta).length===12 && typeof meta.to==='string' && meta.to.toLowerCase()===tx.to.toString() &&
    typeof meta.input==='string' && meta.input.toLowerCase()===bytesToHex(tx.data),match);
  for (const [k,x] of Object.entries(numberFields)) {
    requireInput(x===null?meta[k]===null:typeof meta[k]==='string'&&/^0x[0-9a-f]{1,64}$/i.test(meta[k])&&BigInt(meta[k])===x,match);
  }
}

function read(text) {
  const [rawInput,metadata] = unpack(text);
  requireInput(validHex(rawInput), 'Use 0x followed by the complete hex data. Never paste recovery words or a private key.');
  const raw = rawInput.toLowerCase();
  requireInput(![66,130,132].includes(raw.length),wrongData);
  requireInput(raw.length<=1026,unsupported);
  const bytes=hexToBytes(raw), typed=bytes[0]===2;
  requireInput(typed || bytes[0]>=192, 'Only signed EIP-155 and EIP-1559 transfers are supported.');
  const fields = RLP.decode(typed?bytes.slice(1):bytes);
  requireInput(Array.isArray(fields) && fields.length === (typed?12:9) &&
    fields.every((f,i)=>typed&&i===8 ? Array.isArray(f)&&!f.length : f instanceof Uint8Array),
    'Use the final signed transfer with an empty access list.');
  const selector = fields[typed?0:6];
  requireInput(selector.length<=4,'Unsupported network.');
  const v = bytesToBigInt(selector);
  const id = typed?v:(v-35n)/2n;
  requireInput(id===1n || id===11155111n, 'Use a chain-protected transaction for Ethereum mainnet or Sepolia.');
  const chain=Number(id);
  const common=new Common({chain:chain===1?Mainnet:Sepolia});
  const tx=(typed?createFeeMarket1559TxFromRLP:createLegacyTxFromRLP)(bytes,{common});
  requireInput(tx.isSigned() && tx.isValid() && tx.verifySignature() &&
    bytesToHex(tx.serialize())===raw && tx.common.chainId()===id,malformed);
  const fee = typed?tx.maxFeePerGas:tx.gasPrice;
  requireInput(tx.nonce<=4294967295n && fee>0n && fee<=100000000000n,'This nonce or gas price is outside the limits of B2 and B4.');
  requireInput(!!tx.to,unsupported);
  const hash=bytesToHex(tx.hash());
  checkMetadata(metadata,tx,typed,hash);
  const to=tx.to.toString(), gas=tx.gasLimit;
  let recipient=to, symbol='ETH', decimals=18, amount=tx.value, contract=null;
  if (tx.data.length) {
    const data=bytesToHex(tx.data);
    requireInput(chain===1 && typed && tokens.has(to) && amount===0n && gas>=35000n && gas<=250000n &&
      /^0xa9059cbb0{24}[a-f0-9]{104}$/.test(data),unsupported);
    [symbol,decimals]=tokens.get(to);
    contract=toChecksumAddress(to);
    recipient='0x'+data.slice(34,74);
    amount=BigInt('0x'+data.slice(74));
    requireInput(amount>0n,unsupported);
  } else {
    requireInput(gas===21000n && amount>=1n && amount<=10n**18n,
      'ETH transfers from B2 and B4 require 21,000 gas and a positive amount up to 1 ETH.');
  }
  requireInput(BigInt(recipient)>=65536n && !(chain===1 && tokens.has(recipient)),
    'B2 and B4 do not support this recipient. Check the offline address.');
  const max=fee*gas;
  return Object.freeze({raw,hash,chain,from:toChecksumAddress(tx.getSenderAddress().toString()),
    to:toChecksumAddress(recipient),contract,symbol,amount:decimal(amount,decimals),gas:String(gas),
    fee:decimal(fee,9),tip:typed?decimal(tx.maxPriorityFeePerGas,9):null, max:decimal(max),
    total:contract?null:decimal(max+amount),nonce:String(tx.nonce),type:typed?'EIP-1559':'EIP-155'});
}
export function decode(text) {
  try { return read(text); }
  catch (error) { throw error instanceof InputError ? error : new InputError(malformed); }
}
