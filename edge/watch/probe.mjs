// On-demand, read-only check through Wrangler's remote bindings. No changes
// to the deployed schedules. The GitHub dispatch secret is not available here.
import {getPlatformProxy} from 'wrangler'
import {writeFileSync, readFileSync, rmSync} from 'node:fs'
import {verifyBindings} from './watch.mjs'

const config = JSON.parse(readFileSync('wrangler.json', 'utf8'))
const services = config.services.map(s => ({...s, remote:true}))
const path = 'read-probe.json'
writeFileSync(path, JSON.stringify({
  name:'holiday-alarm-read-probe', compatibility_date:config.compatibility_date, services
}))
let proxy
try {
  proxy = await getPlatformProxy({configPath:path,remoteBindings:true,persist:false,envFiles:[]})
  const inspect = name => ({fetch:async (url, init) => {
    if (init.method || init.headers.Authorization) throw new Error('Only public reads are allowed')
    const response = await proxy.env[name].fetch(url, init)
    console.log(name, 'marker HTTP', response.status)
    return response
  }})
  await verifyBindings(Date.now(), {MESH:inspect('MESH'), DATA:inspect('DATA')})
  console.log('Live mesh issue and four feed deadlines verified')
} finally {
  rmSync(path,{force:true})
  await proxy?.dispose()
}
