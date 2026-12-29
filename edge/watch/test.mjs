import assert from 'node:assert/strict'
import {issueAt, watch} from './watch.mjs'
const now = Date.parse('2027-01-01T02:18:00Z')
const expected = '20270101020000'
for (const [time, issue] of [
  ['00:18','20261231200000'], ['01:48','20261231200000'],
  ['02:18',expected], ['07:48',expected], ['08:18','20270101080000'],
  ['19:48','20270101080000'], ['20:18','20270101200000']
]) assert.equal(issueAt(Date.parse('2027-01-01T'+time+':00Z')),issue)
for (const marker of [expected+'\n', '20261231200000', 'bad', 301, 404, 500, null]) {
  let count = 0
  const result = await watch(now, {MESH_DISPATCH_TOKEN: 'fake'}, async (url, init) => {
    count++
    assert.equal(init.redirect,'manual')
    if (count === 1) {
      assert.equal(url, 'https://holiday-alarm-mesh.ike147359.workers.dev/v2/'+expected+'/ready.txt')
      assert.equal(init.headers.Authorization,undefined)
      if (!marker) throw new Error('timeout')
      return typeof marker === 'number' ? new Response('', {status:marker}) : new Response(marker)
    }
    assert.equal(url, 'https://api.github.com/repos/zyozi1009/kamesanapp-firebase-hosting/actions/workflows/edge.yml/dispatches')
    assert.equal(init.method,'POST')
    assert.equal(init.headers.Authorization,'Bearer fake')
    assert.deepEqual(JSON.parse(init.body), {ref:'main',inputs:{target:'mesh',check_only:'false',only_if_missing:'true'}})
    return new Response(null,{status:204})
  })
  const ready = marker === expected+'\n'
  assert.equal(count,ready ? 1 : 2)
  assert.equal(result.state,ready ? 'current' : 'requested')
}
const denied = async () => new Response(null,{status:403})
await assert.rejects(watch(now,{},denied),/Missing mesh/)
await assert.rejects(watch(now,{MESH_DISPATCH_TOKEN:'fake'},denied),/HTTP 403/)
const redirect = async () => new Response(null,{status:307,headers:{Location:'https://example.invalid/'}})
await assert.rejects(watch(now,{MESH_DISPATCH_TOKEN:'fake'},redirect),/HTTP 307/)
console.log('Mesh watchdog checks passed')
