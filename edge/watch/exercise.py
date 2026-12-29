"""Optional post-rotation check. Never remove production data or expose a fetch handler."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import time

config = json.loads(Path("wrangler.json").read_text())
config["triggers"]["crons"].append("* * * * *")
config["main"] = "exercise.mjs"
Path("exercise.json").write_text(json.dumps(config))
# No synthetic event can cause a re-publish of an already complete edition.
# Cloudflare allows up to 15 minutes for new schedules to propagate.
# Keep the test bounded even if the runner cannot restore the trigger.
window = 18 * 60
Path("exercise.mjs").write_text("""
import regular, {watch} from './watch.mjs'
export default {
  async scheduled(event, env) {
    if (event.cron === '* * * * *' && [18,48].includes(new Date(event.scheduledTime).getUTCMinutes())) return
    if (event.scheduledTime > DEADLINE) {
      if (event.cron !== '* * * * *') return regular.scheduled(event, env)
      return
    }
    if (event.cron !== '* * * * *') {
      const status = await watch(event.scheduledTime, env)
      console.log(status)
      if (status.state !== 'current') return
    }
    const missing = (url, init) => init.method === 'POST' ? fetch(url, init) : Promise.resolve(new Response(null, {status:404}))
    console.log(await watch(event.scheduledTime, env, missing))
  }
}
""".replace("DEADLINE", str(int(time.time()+window)*1000)))


def deploy(name):
    subprocess.run(["../node_modules/.bin/wrangler", "deploy", "--config", name],
                   env={k:v for k,v in os.environ.items() if k != "GH_TOKEN"}, check=True)


try:
    since = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    deploy("exercise.json")
    until = time.monotonic() + window
    while time.monotonic() < until:
        time.sleep(15)
        try:
            runs = subprocess.check_output(["gh", "run", "list", "--workflow", "edge.yml",
                "--branch", "main", "--event", "workflow_dispatch", "--limit", "10",
                "--json", "createdAt,displayTitle,url"], text=True, timeout=15,
                env={k:v for k,v in os.environ.items() if not k.startswith("CLOUDFLARE_")})
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            continue
        match = next((r for r in json.loads(runs) if r["displayTitle"] == "Check missing JMA issue"
                      and r["createdAt"] >= since), None)
        if match:
            print("Recovery workflow started", match["url"], flush=True)
            break
    else:
        raise TimeoutError("No recovery dispatch detected. Check cron propagation and token.")
finally:
    deploy("wrangler.json")
