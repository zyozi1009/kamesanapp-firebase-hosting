// Scheduled only. No HTTP handler, caller-controlled URLs or incoming payload.
const origin = 'https://holiday-alarm-mesh.ike147359.workers.dev/v2/'
const statusUrl = 'https://holiday-alarm-data.ike147359.workers.dev/holiday-alarm/weather-status.json'
const workflows = 'https://api.github.com/repos/zyozi1009/kamesanapp-firebase-hosting/actions/workflows/'
const agent = 'HolidayAlarmMeshWatch/1.0 (https://kamesanapp.com)'
const kinds = ['outlook', 'hourly', 'coastal', 'temperature']

// 05, 11, 17 JST are 20 (previous day), 02 and 08 UTC.
export function issueAt(clock) {
  const date = new Date(clock)
  const hour = date.getUTCHours()
  date.setUTCHours(hour < 2 ? -4 : hour < 8 ? 2 : hour < 20 ? 8 : 20, 0, 0, 0)
  return date.toISOString().replace(/\D/g, '').slice(0, 14)
}

// One additional check per tick, one per dataset every two hours.
// Rotation prevents a single broken source from starving the other feeds.
export function kindAt(clock) {
  const date = new Date(clock)
  return kinds[2 * (date.getUTCHours() % 2) + Number(date.getUTCMinutes() >= 30)]
}

// Do not follow redirects with credentials. Workers.dev on the same zone
// requires service bindings. The two static services never get GitHub headers.
const options = () => ({redirect: 'manual', signal: AbortSignal.timeout(8000)})
async function read(binding, url, request) {
  const init = {...options(), headers: {'User-Agent': agent, 'Cache-Control': 'no-cache'}}
  const response = await (request ? request(url, init) : binding.fetch(url, init))
  if (response.status !== 200) throw new Error('Marker HTTP ' + response.status)
  return (await response.text()).trim()
}

async function dispatch(workflow, inputs, env, request = fetch) {
  if (!env.MESH_DISPATCH_TOKEN) throw new Error('Missing mesh dispatch secret')
  const response = await request(workflows + workflow + '/dispatches', {
    ...options(), method: 'POST',
    headers: {
      'User-Agent': agent, 'Accept': 'application/vnd.github+json',
      'Content-Type': 'application/json', 'X-GitHub-Api-Version': '2022-11-28',
      Authorization: 'Bearer ' + env.MESH_DISPATCH_TOKEN
    },
    body: JSON.stringify({ref: 'main', inputs})
  })
  if (!response.ok) throw new Error('Recovery dispatch failed: HTTP ' + response.status)
  await response.body?.cancel()
}

export async function watch(clock, env, request) {
  const issue = issueAt(clock)
  try {
    if (await read(env.MESH, origin + issue + '/ready.txt', request) === issue)
      return {issue, state: 'current'}
  } catch { /* independently recheck on the runner */ }
  await dispatch('edge.yml', {target: 'mesh', check_only: 'false', only_if_missing: 'true'}, env, request)
  return {issue, state: 'requested'}
}

async function feedStatus(env, request) {
  const status = JSON.parse(await read(env.DATA, statusUrl, request))
  if (!kinds.every(k => Number.isSafeInteger(status[k]) && status[k] > 0))
    throw new Error('Invalid weather status')
  return status
}

export async function watchFeeds(clock, env, request) {
  const kind = kindAt(clock)
  try {
    if ((await feedStatus(env, request))[kind] > clock / 1000)
      return {kind, state: 'current'}
  } catch { /* independently recheck on the runner */ }
  await dispatch('holidays.yml', {recover_weather: kind, check_only: 'false'}, env, request)
  return {kind, state: 'requested'}
}

// The rehearsal must read both production markers via the live bindings
// before a simulated 404 is allowed to test the GitHub credential.
export async function verifyBindings(clock, env) {
  const issue = issueAt(clock)
  if (await read(env.MESH, origin + issue + '/ready.txt') !== issue)
    throw new Error('Current mesh issue is not available')
  await feedStatus(env)
}

export default {
  async scheduled(event, env) {
    const outcomes = await Promise.allSettled([watch(event.scheduledTime, env), watchFeeds(event.scheduledTime, env)])
    for (const result of outcomes) if (result.status === 'fulfilled') console.log(result.value)
    const failure = outcomes.find(r => r.status === 'rejected')
    if (failure) throw failure.reason
  }
}
