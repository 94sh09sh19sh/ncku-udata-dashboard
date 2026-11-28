"""下載教育部統計處「大專校院校別／科系別」公開資料 CSV。

來源：https://stats.moe.gov.tw/files/detail/{學年度}/{學年度}_{資料集}.csv
"""
from pathlib import Path
import time

import requests

BASE = "https://stats.moe.gov.tw/files/detail/{y}/{y}_{name}.csv"
DATASETS = {
    "student": "校別學生數",
    "students": "科系別學生數",
    "graduate": "校別畢業生數",
    "teacher": "校別專任教師數",
}
YEARS = range(103, 115)
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name in DATASETS:
        for y in YEARS:
            out = RAW / f"{y}_{name}.csv"
            if out.exists():
                continue
            r = requests.get(BASE.format(y=y, name=name), timeout=60)
            if r.status_code != 200:
                print(f"略過 {y}_{name}（HTTP {r.status_code}）")
                continue
            out.write_bytes(r.content)
            print(f"已下載 {out.name}（{len(r.content):,} bytes）")
            time.sleep(0.3)


if __name__ == "__main__":
    main()
