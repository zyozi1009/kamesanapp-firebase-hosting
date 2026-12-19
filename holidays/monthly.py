"""Record the first successful production verification of each month in Japan."""
import json
import os
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


def record(now, feeds, reports, run):
    month = now.strftime("%Y-%m")
    report = reports / f"{month}.md"
    if report.exists():
        print(f"Already recorded {month}")
        return
    files = sorted(feeds.glob("*.json"))
    calendars = [json.loads(path.read_text()) for path in files]
    rows = sum(len(c["holidays"]) for c in calendars)
    years = calendars[0]["years"]
    version = re.search(r"Vacanza holidays ([0-9.]+)\. ", (feeds / "license.txt").read_text())[1]
    reports.mkdir(parents=True, exist_ok=True)
    with report.open("x", encoding="utf-8") as f:
        f.write(f"""# 海外祝日データの検証結果（{month}）

{now:%Y年%m月%d日 %H時%M分}（日本時間）に検証を完了しました。

| 項目 | 結果 |
| --- | --- |
| Vacanza | {version} |
| 対象期間 | {years[0]}〜{years[-1]}年 |
| 国・地域コード | {len(files)}件 |
| 祝日データ | {rows:,}件 |
| 対象年の欠落、日付の重複、名称の空欄 | なし |
| 前回版との変更量・ライセンスの検査 | 合格 |
| Firebase Hostingとの照合 | JSONとライセンスの計{len(files)+1}ファイルが一致 |

[GitHub Actionsの実行記録]({run})
""")
    print(f"Recorded {report}")


if __name__ == "__main__":
    url = f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    record(datetime.now(ZoneInfo("Asia/Tokyo")), Path("candidate"), Path("holidays/reports"), url)
