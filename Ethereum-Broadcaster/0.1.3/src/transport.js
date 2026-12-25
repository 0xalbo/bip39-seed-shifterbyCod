// Select the fixed endpoint only from the chain encoded in the signed bytes.
export const networks = Object.freeze({
  1: Object.freeze({label: 'Ethereum mainnet', host: 'ethereum-rpc.publicnode.com'}),
  11155111: Object.freeze({label: 'Sepolia testnet', host: 'ethereum-sepolia-rpc.publicnode.com'})
});

async function rpc(request, host, id, method, params, stop) {
  const ctrl = new AbortController();
  if (stop?.aborted) return null;
  stop?.addEventListener('abort', () => ctrl.abort(), {once:true});
  const timeout = setTimeout(() => ctrl.abort(), 15000);
  try {
    const response = await request('https://' + host, {
      method: 'POST', cache: 'no-store', credentials: 'omit',
      redirect: 'error', referrerPolicy: 'no-referrer', signal: ctrl.signal,
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({jsonrpc: '2.0', id, method, params})
    });
    if (!response.ok || response.redirected || !response.body) return null;
    const reader = response.body.getReader();
    const decoder = new TextDecoder('utf-8', {fatal:true});
    let body = '', received = 0;
    for (;;) {
      const {done,value} = await reader.read();
      if (done) break;
      received += value.length;
      if (received > 16384) { ctrl.abort(); return null; }
      body += decoder.decode(value,{stream:true});
    }
    const reply = JSON.parse(body + decoder.decode());
    if (!reply || reply.jsonrpc !== '2.0' || reply.id !== id ||
        Object.hasOwn(reply, 'error') || typeof reply.result !== 'string') return null;
    return reply.result;
  } finally { clearTimeout(timeout); }
}

// The caller must supply a frozen review and the transport. No automatic retry.
// stop is an AbortSignal that ends the network check. Once it was used, the signed bytes stay here for good.
// allowed() is asked right before the signed bytes would leave. stop has no effect after that.
export async function submit(tx, request, allowed, stop) {
  let sent = false;
  try {
    const {chain,raw,hash} = tx;
    if (![1,11155111].includes(chain) || !raw || !/^0x[0-9a-f]{64}$/i.test(hash)) return 'blocked';
    const {host} = networks[chain];
    const id = await rpc(request, host, 1, 'eth_chainId', [], stop);
    if (stop?.aborted) return 'stopped';
    if (id?.toLowerCase() !== '0x' + chain.toString(16)) return 'blocked';
    if (allowed() !== true) return 'stopped';
    sent = true;
    const response = await rpc(request, host, 2, 'eth_sendRawTransaction', [raw]);
    return response?.toLowerCase() === hash.toLowerCase() ? 'submitted' : 'unknown';
  } catch { return sent ? 'unknown' : stop?.aborted ? 'stopped' : 'blocked'; }
}
