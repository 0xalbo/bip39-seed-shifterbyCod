import test from 'node:test'
import assert from 'node:assert/strict'
import { submit } from '../src/transport.js'

// Dummy byte and digest for the transport boundary. No signer or provider.
const raw = '0xff'
const hash = '0x' + 'ab'.repeat(32)
const networks = [
  [1, '0x1', 'https://ethereum-rpc.publicnode.com'],
  [11155111, '0xaa36a7', 'https://ethereum-sepolia-rpc.publicnode.com']
]

test('incomplete or unsupported review cannot contact any node', async t => {
  const denied = t.mock.method(globalThis, 'fetch', () => { throw Error('Offline test') })
  for (const entry of [{chain: 5, raw, hash}, {chain: 1, raw: '', hash}, {chain: 1, raw, hash: '0x01'}]) {
    assert.equal(await submit(Object.freeze(entry), denied, () => true), 'blocked')
  }
  assert.equal(denied.mock.callCount(), 0)
})

for (const [chain, chainId, endpoint] of networks) {
  // The page can go to the background while the network check is running.
  for (const [name, allowed] of [['hidden page', () => false], ['no answer', () => undefined], ['error', () => { throw Error('test') }]]) {
    test(`${chain} · ${name} after the network check withholds the signed bytes`, async () => {
      const methods = [], tx = Object.freeze({chain, raw, hash})
      const state = await submit(tx, async (url, options) => {
        assert.equal(String(url), endpoint)
        const { id, method } = JSON.parse(options.body)
        assert(!options.body.includes(raw))
        methods.push(method)
        return Response.json({ jsonrpc: '2.0', id, result: chainId })
      }, allowed)
      assert.equal(state, name === 'error' ? 'blocked' : 'stopped')
      assert.deepEqual(methods, ['eth_chainId'])
    })
  }
  const tx = Object.freeze({ chain, raw, hash })
  const check = (name, expected, mutate = () => {}) => {
    test(`${chain} · ${name}`, async t => {
      const calls = []
      const unexpected = t.mock.method(globalThis, 'fetch', () => { throw Error('Offline test') })
      const request = async (url, options) => {
        calls.push({ url, options })
        const { id } = JSON.parse(options.body)
        const reply = { jsonrpc: '2.0', id, result: calls.length === 1 ? chainId : hash }
        if (calls.length === (expected === 'blocked' ? 1 : 2)) {
          const special = mutate(reply)
          if (special instanceof Response) return special
        }
        return Response.json(reply)
      }
      assert.equal(await submit(tx, request, () => true), expected)
      assert.equal(unexpected.mock.callCount(), 0)
      assert.equal(calls.length, expected === 'blocked' ? 1 : 2)
      for (const [i, { url, options }] of calls.entries()) {
        assert.equal(String(url), endpoint)
        assert.equal(options.method, 'POST')
        assert.equal(options.redirect, 'error')
        assert.equal(options.credentials, 'omit')
        assert.equal(options.cache, 'no-store')
        assert.equal(options.referrerPolicy, 'no-referrer')
        assert.equal(new Headers(options.headers).get('content-type'), 'application/json')
        assert(options.signal instanceof AbortSignal)
        const body = JSON.parse(options.body)
        assert(['string', 'number'].includes(typeof body.id))
        assert.deepEqual(body, {
          jsonrpc: '2.0', id: body.id,
          method: i === 0 ? 'eth_chainId' : 'eth_sendRawTransaction',
          params: i === 0 ? [] : [raw]
        })
      }
    })
  }
  check('matching chain and hash', 'submitted')
  check('wrong network', 'blocked', r => { r.result = chain === 1 ? '0xaa36a7' : '0x1' })
  check('wrong hash', 'unknown', r => { r.result = '0x' + 'cd'.repeat(32) })
  for (const status of ['blocked', 'unknown']) {
    const phase = status === 'blocked' ? 'network check' : 'submission'
    for (const [name, change] of Object.entries({
      'missing ID': r => delete r.id,
      'incorrect ID': r => { r.id = String(r.id) + '-wrong' },
      'incorrect version': r => { r.jsonrpc = '1.0' },
      'absent result': r => delete r.result,
      'null result': r => { r.result = null },
      'RPC rejection': r => { delete r.result; r.error = { code: -32000, message: 'test' } },
      'conflicting error and result': r => { r.error = { code: -32000, message: 'test' } },
      'invalid JSON': () => new Response('{'),
      'empty response': () => new Response(null, { status: 204 }),
      'oversized success': r => new Response(' '.repeat(16384) + JSON.stringify(r)),
      'invalid UTF-8': () => new Response(Uint8Array.of(0xff)),
      'HTTP error with success payload': r => Response.json(r, { status: 503 }),
      'redirect': () => Response.redirect('https://example.invalid/'),
      'network failure': () => { throw new TypeError('offline') },
      'timeout': () => { throw new DOMException('test', 'AbortError') }
    })) check(phase + ' · ' + name, status, change)
  }
}
