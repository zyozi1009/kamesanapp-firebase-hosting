# Holiday Alarm coastal display data

These public files supplement unclassified Japanese pins with temperature, wind and weather symbols. Alarm rules and precipitation probabilities use their original sources.

Forecasts from [MET Norway Locationforecast](https://api.met.no/weatherapi/locationforecast/2.0/documentation), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We extract up to 48 hourly samples and convert the instantaneous temperature and wind speed to tenths of °C and m/s. Each weather code represents the following hour. A dash means no code. No missing symbols are inferred. The global forecast resolution is about 9 km.

Version 1 uses 1,256 fixed locations in points.tsv, sorted by latitude and longitude. We sample the outer edges of the Japan Meteorological Agency's [forecast districts](https://www.jma.go.jp/bosai/common/const/geojson/class10s.json) and [subdistricts](https://www.jma.go.jp/bosai/common/const/geojson/class15s.json), including small islands. We include public airport/bay test points and isolated [AMeDAS locations](https://www.jma.go.jp/bosai/amedas/const/amedastable.json) outside these polygons. Coordinates are rounded to four decimals. No user location is collected. Changing the index requires a new feed version.

Each point is stored in a fixed shard (zero-based row index modulo 256). The header contains HAC1 and the shard. Each tab-separated row contains the index, latitude, longitude, fetch time, expiry, last modification time, model update time, first forecast hour (all timestamps in Unix seconds) and comma-separated temperature,wind,symbol triples at one-hour steps. The client verifies the point, timestamps and units before display.

The Holiday feeds workflow runs four times per day. It respects Expires and the three-hour minimum, uses conditional requests and limits starts to five per second. A failed point retains its previous timestamps. An incomplete or invalid run cannot replace the live set. The app excludes stale data. Run manually with coastal selected and check_only off to publish.
