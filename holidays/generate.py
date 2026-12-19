"""Run only in the unprivileged generation job."""
import json
from pathlib import Path
from importlib.metadata import distribution
import holidays

out = Path("candidate")
out.mkdir(exist_ok=True)
years = list(range(2020, 2036))
languages = json.loads(Path("holidays/languages.json").read_text())
for code, lang in languages.items():
    if code == "SE":
        rules = holidays.SE(years=years, language=lang, include_sundays=True)
    else:
        rules = holidays.country_holidays(code, years=years, language=lang, observed=True)
    if code != "AQ" and lang not in rules.supported_languages and rules.default_language != lang:
        raise ValueError((code, lang, rules.supported_languages))
    rows = [{"date": day.isoformat(), "local": " ".join(name.split())}
            for day, name in sorted(rules.items())]
    data = {"country": code, "years": years, "holidays": rows}
    (out / (code.lower()+".json")).write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"))+"\n")
package = distribution("holidays")
license_file = next(f for f in package.files if str(f).endswith("/licenses/LICENSE"))
(out / "license.txt").write_text(
    "Holiday Alarm | National holidays 2020-2035\nGenerated with Vacanza holidays "
    + package.version + ". Local names adapted by Holiday Alarm. Future dates may change.\n"
    "https://github.com/vacanza/holidays\n\n" + license_file.read_text().strip() + "\n")
