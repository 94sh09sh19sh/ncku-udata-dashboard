"""產生 README 用的靜態預覽圖（docs/preview.png），內容和 Tableau 儀表板規劃的 4 張圖相同。"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "tableau"
BLUE, ORANGE, GRAY, TEXT, MUTED, GRID = "#257de0", "#f47230", "#b8b8b8", "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.family": ["Microsoft JhengHei", "Noto Sans CJK TC", "sans-serif"],
    "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlecolor": TEXT, "axes.titlelocation": "left",
})


def main() -> None:
    s = pd.read_csv(DATA / "各校年度摘要.csv", dtype={"學校代碼": str})
    d = pd.read_csv(DATA / "成大系所學生數.csv", dtype={"科系代碼": str})
    ncku = s[s["是否成大"]].set_index("學年度")
    fig, ax = plt.subplots(2, 2, figsize=(14, 9), dpi=120)

    a = ax[0, 0]
    a.plot(ncku.index, ncku["大學部及專科學生數"], color=BLUE, lw=2, marker="o", ms=4)
    a.plot(ncku.index, ncku["研究生數"], color=ORANGE, lw=2, marker="o", ms=4)
    for col, c, lab in (("大學部及專科學生數", BLUE, "大學部"), ("研究生數", ORANGE, "研究所")):
        a.annotate(f"{lab} {ncku[col].iloc[-1]:,.0f}", (113, ncku[col].iloc[-1]), xytext=(6, 0),
                   textcoords="offset points", va="center", color=TEXT, fontsize=10)
    a.set_title("成大學生數：大學部 vs 研究所（103–113 學年）")
    a.set_xlim(102.5, 115)
    a.legend(["大學部", "研究所"], frameon=False, loc="upper left")

    a = ax[0, 1]
    base = ncku.loc[103]
    a.plot(ncku.index, ncku["學生數"] / base["學生數"] * 100, color=BLUE, lw=2, marker="o", ms=4)
    a.plot(ncku.index, ncku["專任教師數"] / base["專任教師數"] * 100, color=ORANGE, lw=2, marker="o", ms=4)
    a.axhline(100, color=MUTED, lw=1, ls="--")
    a.annotate(f"學生 +{ncku['學生數'].iloc[-1] / base['學生數'] * 100 - 100:.1f}%",
               (113, ncku["學生數"].iloc[-1] / base["學生數"] * 100), xytext=(6, 0), textcoords="offset points", va="center", fontsize=10)
    a.annotate(f"專任教師 {ncku['專任教師數'].iloc[-1] / base['專任教師數'] * 100 - 100:.1f}%",
               (113, ncku["專任教師數"].iloc[-1] / base["專任教師數"] * 100), xytext=(6, 0), textcoords="offset points", va="center", fontsize=10)
    a.set_title("學生變多、專任教師變少（103 學年＝100）")
    a.set_xlim(102.5, 115.5)
    a.legend(["學生數", "專任教師數"], frameon=False, loc="upper left")

    a = ax[1, 0]
    p = s[(s["學年度"] == 113) & s["比較組"]].sort_values("學生數每位專任教師")
    colors = [BLUE if x else GRAY for x in p["是否成大"]]
    a.barh(p["學校簡稱"], p["學生數每位專任教師"], color=colors, height=0.6)
    for y, v in enumerate(p["學生數每位專任教師"]):
        a.text(v + 0.2, y, f"{v:.1f}", va="center", fontsize=10, color=TEXT)
    a.set_title("每位專任教師對應學生數（113 學年，研究型大學）")
    a.grid(axis="y", visible=False)

    a = ax[1, 1]
    f = d[d["學年度"] == 113].groupby("領域")["學生數"].sum().sort_values()
    a.barh(f.index, f.values, color=BLUE, height=0.6)
    for y, v in enumerate(f.values):
        a.text(v + 100, y, f"{v:,}", va="center", fontsize=10, color=TEXT)
    a.set_title("成大學生的學科領域分布（113 學年）")
    a.grid(axis="y", visible=False)

    for a in (ax[0, 0], ax[0, 1]):
        a.set_xticks(range(103, 114, 2))
    fig.suptitle("成大校務公開資料儀表板（預覽）", fontsize=17, fontweight="bold", x=0.01, ha="left", color=TEXT)
    fig.text(0.01, 0.005, "資料來源：教育部統計處大專校院校別／科系別公開資料，103–113 學年。陽明交大、清大以合併後學校計算。",
             fontsize=9, color=MUTED)
    fig.tight_layout(rect=(0, 0.02, 1, 0.96))
    out = ROOT / "docs" / "preview.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out)
    print(out)


if __name__ == "__main__":
    main()
