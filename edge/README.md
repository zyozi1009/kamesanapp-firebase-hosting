# Holiday Alarm public feeds and place lookup

The **Holiday feeds** workflow collects and validates the published inputs. The
**Holiday Alarm Cloudflare** workflow always reads the trusted main branch.
Only the five datasets allowed by feeds/stage.py are published at
https://holiday-alarm-data.ike147359.workers.dev/holiday-alarm/ as static files.
Keep the Firebase mirror for existing apps and failed connections. No changes to
the shared website, developer links, DNS or other projects are required.

Search runs separately at https://holiday-alarm-places.ike147359.workers.dev/v1/places
and rebuilds on the 3rd of each month at 01:41 JST. POST JSON with a country hint
and 2–64 searchable characters, e.g. `{"cc":"JP","q":"Disney"}`. The country
affects ordering, never exclusion. Do not send account identifiers, coordinates
or labels. Queries are not logged by the handler, cached or included in URLs.
The API serves at most ten candidates. The application keeps native and offline
search available if the endpoint is unreachable. The index is never included
in the app or checked into the repository.

Sources: [GeoNames](https://www.geonames.org/) cities500, allCountries and
alternate names ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)),
[Wikidata](https://www.wikidata.org/wiki/Wikidata:Licensing) structured data
(CC0). Feature classes and aliases are selected, names normalized, and
coordinates rounded. Coverage varies by country. Existing weather and holiday
licences are documented with the individual collectors.

For a manual verification, run **Holiday Alarm Cloudflare** on main, selecting
feeds or search. The default only builds and tests. Publishing requires repository
variable HOLIDAY_CF_ACCOUNT_ID and secret HOLIDAY_CF_WORKERS (Workers Scripts:
Edit only for the selected account). Set HOLIDAY_CF_ACTIVE to yes after verifying the first manual publication to enable the scheduled jobs. A failed collection or test leaves the
previous version in service. Each target has its own deployment history.
For local tests, use Python 3.11+, Node 24 and pnpm 11.25.0. Run the staging
or index steps from edge.yml, then use Wrangler with the respective config.

## Japan 5 km forecasts

The separate static deployment at
https://holiday-alarm-mesh.ike147359.workers.dev/source.txt reorders
[JMA gridded forecasts](https://www.jma.go.jp/bosai/wdist/) by mesh cell.
Use the Holiday Alarm Cloudflare workflow with target `mesh`. It is scheduled
six minutes after the 05:00, 11:00 and 17:00 JST releases. Scheduled jobs
check for a successful publication again 30 minutes later and alongside other
feed jobs. A matching ready marker skips the build. Android and iOS check the matching
regional bulletin and try the mirrored JMA index before the original. They can
retrieve missing readings directly without depending on either scheduler.

Each issue has 128 tab-separated shards per version. Cloudflare sends text/plain
for HTTP compression. Paths include the UTC issue yyyyMMddHHmmss and the same
shard number used for Japan temperature averages. No coordinates or account
identifiers are sent by the app to request a shard.

- `/v2/{issue}/targetTimes.json` contains the validated UTC index for that
  issue, limited to the app's four elements. Clients reject incomplete or
  mismatched editions and fall back to JMA.
- `/v1/{issue}/{shard}.txt` retains the JMT1 temperature-only format.
- `/v2/{issue}/{shard}.txt` uses the JMX1 format. The header contains JMX1,
  issue, shard number and ascending valid timestamps in UTC. Each row contains
  cell number, integer temperatures in Celsius, then three strings (sky,
  three-hour precipitation, three-hour snowfall). Each string has one character
  per valid time. Temperature is instantaneous. The three other fields describe
  the preceding three hours ending at that timestamp. A dash means missing.
  A first timestamp with only temperature has three dashes in the corresponding
  positions. The first three-hour period ends at the second timestamp.
- Sky 1–5 means clear, cloudy, rain, rain or snow, snow. Rain 0–5 represents
  the JMA classes starting at 0, 1, 5, 10, 15 and 20 mm. Snow 0–3 represents
  classes starting at 0, 1, 3 and 6 cm. Coverage is checked before assigning 0.
- If an individual layer fails validation, other data is still published.
  A complete build adds `/v2/{issue}/ready.txt` containing that issue. A
  missing marker allows future scheduled retries. A failed temperature
  collection or change of issue during collection stops publication. The
  workflow checks both sets of 128 files, the index, the marker when present,
  and attribution after publication.


## Independent recovery for Japan weather updates

The scheduled-only Worker in `edge/watch` runs at minutes 18 and 48 of each
hour (48 invocations/day). It computes the expected scheduled issue without
depending on JMA's index. When the ready marker is unavailable or mismatched,
the Worker dispatches `edge.yml` on main with target `mesh`, `check_only=false`
and `only_if_missing=true`. The job rechecks the JMA issue and deployment
under the existing per-target concurrency lock before starting a collection.
Both checks use private service bindings to the static Workers. The monitor
never handles client requests or location data.

On each tick it also checks one entry of `/holiday-alarm/weather-status.json`,
rotating through the four weather feeds every two hours. This file holds
recovery deadlines in UTC seconds, derived from the underlying observations
and forecasts. Redeploying the same data never extends these deadlines.

- Hourly bars: 9 hours after the first hour.
- Three-hour outlook: 18 hours after the model cycle.
- Coastal supplement: at least 95% of points should have been fetched in
  the last 9 hours and come from a forecast issued in the last 14 hours.
- Daily averages: 08:00 JST on the day after the published date.

An overdue or unreachable entry dispatches `holidays.yml` with only the
specific `recover_weather` selection and `check_only=false`. The workflow
queues updates and checks main again after acquiring the lock. It skips a
healthy feed, republishes an already current snapshot if the live marker
differs, and collects only if the committed data is overdue. The holiday
calendar is never a recovery target. Every job in the same collection uses
the same revision. The existing guard rejects concurrent changes to main.

The Worker has no HTTP route and never returns a GitHub response body.

To check both service bindings on demand, run Holiday Alarm Cloudflare
with target `probe`. This reads the current mesh marker and the four recovery
deadlines via Wrangler's remote bindings, without deploying any Worker or
using the GitHub dispatch token. Run after the expected issue is published.

Store a fine-grained repository token (Actions read/write, Metadata read)
only in the monitor's encrypted Worker secret `MESH_DISPATCH_TOKEN`.
Do not put it in the app, repository, build logs or deployment configuration.
Renew before expiry. Deploy with target `watch` and `check_only=false`.
After rotation, also enable `test_monitor` for a bounded end-to-end exercise.
It checks both live service bindings on a temporary cron, simulates a missing marker,
checks that a recovery run starts and restores the normal configuration.
The existing scheduled checks stay active during the test. If the job is interrupted,
redeploy `watch` with `test_monitor=false`. The simulated event stops making
requests after 18 minutes even if the restore step could not run.
A GitHub Actions outage can delay collection until a later check. Devices
continue to use direct JMA fetches if the requested edition is unavailable.
