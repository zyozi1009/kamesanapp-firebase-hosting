// Scheduled only. No HTTP handler, caller-controlled URLs or incoming payload.
const origin = 'https://holiday-alarm-mesh.ike147359.workers.dev/v2/'
const dispatch = 'https://api.github.com/repos/zyozi1009/kamesanapp-firebase-hosting/actions/workflows/edge.yml/dispatches'
const agent = 'HolidayAlarmMeshWatch/1.0 (https://kamesanapp.com)'

// 05, 11, 17 JST are 20 (previous day), 02 and 08 UTC.
export function issueAt(clock) {
  const date = new Date(clock)
  const hour = date.getUTCHours()
  date.setUTCHours(hour < 2 ? -4 : hour < 8 ? 2 : hour < 20 ? 8 : 20, 0, 0, 0)
  return date.toISOString().replace(/\D/g, '').slice(0, 14)
}

export async function watch(clock, env, request = fetch) {
  const issue = issueAt(clock)
  // Workers with our compatibility date reject redirect:'error'. Never
  // follow a redirect with credentials. Treat every 3xx as a failed probe.
  const options = () => ({redirect: 'manual', signal: AbortSignal.timeout(8000)})
  // A failed probe is inconclusive. The workflow rechecks under the deployment
  // lock, so it is safe to request recovery even during an edge outage.
  try {
    const response = await request(origin + issue + '/ready.txt', {
      ...options(), headers: {'User-Agent': agent, 'Cache-Control': 'no-cache'}
    })
    if (response.status === 200 && (await response.text()).trim() === issue) {
      return {issue, state: 'current'}
    }
  } catch { /* confirm independently from the runner */ }
  if (!env.MESH_DISPATCH_TOKEN) throw new Error('Missing mesh dispatch secret')
  const response = await request(dispatch, {
    ...options(), method: 'POST',
    headers: {
      'User-Agent': agent, 'Accept': 'application/vnd.github+json',
      'Content-Type': 'application/json', 'X-GitHub-Api-Version': '2022-11-28',
      Authorization: 'Bearer ' + env.MESH_DISPATCH_TOKEN
    },
    body: JSON.stringify({ref: 'main', inputs: {target: 'mesh', check_only: 'false', only_if_missing: 'true'}})
  })
  if (!response.ok) throw new Error('Mesh dispatch failed: HTTP ' + response.status)
  return {issue, state: 'requested'}
}

export default {
  async scheduled(event, env) {
    console.log(await watch(event.scheduledTime, env))
  }
}
