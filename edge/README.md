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
