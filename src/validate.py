"""清理結果的檢查。跑法：python src/validate.py，全部通過才會印「全部通過」。"""
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent.parent / "data" / "tableau"


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(OUT / f"{name}.csv", dtype={"學校代碼": str, "科系代碼": str})


def main() -> None:
    summary = load("各校年度摘要")
    long = load("學生數_長表")
    dept = load("成大系所學生數")
    grad = load("畢業生數")
    teach = load("專任教師數")
    checks = []

    def check(desc: str, ok: bool) -> None:
        checks.append((desc, bool(ok)))

    years = set(range(103, 114))
    check("摘要涵蓋 103–113 學年", set(summary["學年度"]) == years)
    check("畢業學年度涵蓋 102–113", set(grad["畢業學年度"]) == set(range(102, 114)))
    check("一校一年只有一列", not summary.duplicated(["學年度", "學校代碼"]).any())
    check("比較組 8 校每年都有資料", (summary[summary["比較組"]].groupby("學年度").size() == 8).all())
    check("合併前舊學校代碼已不存在", not summary["學校代碼"].isin(["0016", "0038"]).any())

    # 長表加總要等於摘要學生數
    by_long = long.groupby(["學年度", "學校代碼"])["人數"].sum()
    by_sum = summary.set_index(["學年度", "學校代碼"])["學生數"]
    check("長表人數加總＝摘要學生數", (by_long.reindex(by_sum.index).fillna(0) == by_sum).all())

    # 成大系所加總要等於成大校級學生數（106 學年起）
    ncku = summary[summary["是否成大"] & (summary["學年度"] >= 106)].set_index("學年度")["學生數"]
    check("成大系所加總＝成大校級學生數", (dept.groupby("學年度")["學生數"].sum() == ncku).all())
    check("成大系所都對到領域", dept["領域"].notna().all())

    check("學生數＝男＋女", (dept["學生數"] == dept["男"] + dept["女"]).all())
    check("沒有負數", (long["人數"] >= 0).all() and (teach["人數"] >= 0).all())
    check("比例欄位介於 0–1", summary[["研究生占比", "女性比例"]].dropna().apply(lambda s: s.between(0, 1)).all().all())
    check("成大每年專任教師 1,000–1,600 人", summary[summary["是否成大"]]["專任教師數"].between(1000, 1600).all())

    for desc, ok in checks:
        print(("通過  " if ok else "失敗  ") + desc)
    failed = [d for d, ok in checks if not ok]
    if failed:
        raise SystemExit(f"{len(failed)} 項失敗")
    print("全部通過")


if __name__ == "__main__":
    main()
