// One-off connection test after secret rotation. No public route or preview URL.
// All GitHub authentication and outbound requests stay inside the monitor.
import {getPlatformProxy} from 'wrangler'
import {execFileSync} from 'node:child_process'
import {writeFileSync, readFileSync} from 'node:fs'
import {randomUUID} from 'node:crypto'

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
    try {
      const now = Date.now()
      const check = await watch(now, env)
      if (check.state === 'requested') return new Response('Recovery requested on real probe')
      const simulate = (url, init) => init.method === 'POST' ? fetch(url, init) : Promise.resolve(new Response(null,{status:404}))
      await watch(now, env, simulate)
      return new Response('Current edition verified and simulated recovery requested')
    } catch (e) {
      const status = /failed: HTTP ([0-9]{3})/.exec(e.message)?.[1]
      return new Response('Recovery test failed', {status: status ? Number(status) : 502})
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
  const response = await proxy.env.MONITOR.fetch('https://monitor.internal/check',{
    method:'POST',headers:{'x-recovery-test':key},redirect:'error'
  })
  console.log('Private monitor test status',response.status)
  if (!response.ok) throw new Error('Could not verify GitHub dispatch')
  const message = await response.text()
  if (!['Current edition verified and simulated recovery requested','Recovery requested on real probe'].includes(message)) {
    throw new Error('Unexpected probe result')
  }
  console.log(message)
} finally {
  try { deploy('wrangler.json') } finally { if (proxy) await proxy.dispose() }
}
