// One-off connection test after secret rotation. No public route or preview URL.
// All GitHub authentication and outbound requests stay inside the monitor.
import {getPlatformProxy} from 'wrangler'
import {execFileSync} from 'node:child_process'
import {writeFileSync, readFileSync} from 'node:fs'
import {randomUUID} from 'node:crypto'
import {setTimeout as delay} from 'node:timers/promises'

const normal = JSON.parse(readFileSync('wrangler.json','utf8'))
if (normal.workers_dev !== false || normal.preview_urls !== false || normal.routes || normal.route) {
  throw new Error('Only run on the private monitor')
}
const key = randomUUID()
writeFileSync('binding-test.json', JSON.stringify({...normal, main:'binding-test.mjs'}))
writeFileSync('binding-test.mjs', `
import regular, {watch} from './watch.mjs'
export default {
  scheduled: regular.scheduled,
  async fetch(request, env) {
    if (Date.now() >= ${Date.now()+180000} || request.method !== 'POST' ||
        request.headers.get('x-recovery-test') !== '${key}') return new Response(null,{status:404})
    if (request.headers.get('x-check-only') === 'yes') return new Response('Ready')
    try {
      const now = Date.now()
      const check = await watch(now, env)
      if (check.state === 'requested') return new Response('Recovery requested on real probe')
      const simulate = (url, init) => init.method === 'POST' ? fetch(url, init) : Promise.resolve(new Response(null,{status:404}))
      await watch(now, env, simulate)
      return new Response('Current edition verified and simulated recovery requested')
    } catch (e) {
      const status = /failed: HTTP ([0-9]{3})/.exec(e.message)?.[1]
      return new Response(status ? 'GitHub status '+status : 'Recovery test failed', {status: status ? Number(status) : 502})
    }
  }
}
`)
writeFileSync('client.json', JSON.stringify({
  name:'holiday-alarm-local-connection-test', compatibility_date:normal.compatibility_date,
  services: [{binding:'MONITOR',service:normal.name,remote:true}]
}))
const deploy = file => execFileSync('../node_modules/.bin/wrangler', ['deploy','--config',file],{stdio:'inherit',timeout:80000})
let proxy
try {
  deploy('binding-test.json')
  proxy = await getPlatformProxy({configPath:'client.json',remoteBindings:true,persist:false,envFiles:[]})
  const call = (probe) => proxy.env.MONITOR.fetch('https://monitor.internal/check',{
    method:'POST',headers:{'x-recovery-test':key,'x-check-only':probe},redirect:'error'
  })
  let ready = false
  for (let seconds of [3, 6, 12, 22, 30]) {
    await delay(seconds*1000)
    const check = await call('yes')
    const content = await check.text()
    if (check.ok && content === 'Ready') { ready = true; break }
    const types = ['no fetch','no handler','does not export','does not exist','Internal Server Error','No such','is not a function','error code: 1101','exceeded','preview','not found','binding','not registered','not authorized','Service Unavailable','proxy']
    console.log('Private route status', check.status, types.filter(t=>content.toLowerCase().includes(t.toLowerCase())))
  }
  if (!ready) throw new Error('Remote service did not become ready')
  const response = await call('no')
  console.log('Private monitor test status',response.status)
  const message = await response.text()
  if (!response.ok) throw new Error(/^GitHub status [0-9]{3}$/.test(message) ? message : 'Could not verify GitHub dispatch')
  if (!['Current edition verified and simulated recovery requested','Recovery requested on real probe'].includes(message)) {
    throw new Error('Unexpected probe result')
  }
  console.log(message)
} finally {
  try { deploy('wrangler.json') } finally { if (proxy) await proxy.dispose() }
}
