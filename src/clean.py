"""把教育部 103–114 學年原始 CSV 清成 Tableau 好用的整齊資料（tidy data）。

處理的格式差異（各年度不一致）：
- 103–106、108 年度檔案沒有「學年度」欄 → 從檔名補。
- 「日間∕進修別」有時寫成「日間_進修別」。
- 年級欄有時是「一年級男生」、有時是「一年級男」。
- 110、111 年畢業生檔的欄位叫「男生／女生」，其他年叫「上學年畢業生男／女」。
- 107 年以前沒有「總計」欄；113 年起多了「華語先修生」欄。
- 專任教師職級欄位在 105、106 年改版兩次。
- 科系代碼在 106 年從第 4 次改成第 5 次學科分類，105 年以前的舊分類不能對到領域。
- 陽明交大 110 年由陽明＋交大合併、清大 105 年併新竹教育大學 → 舊學校代碼併入新學校。
"""
from pathlib import Path
import re

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "tableau"

NCKU = "0005"
# 舊學校代碼 → 合併後的學校代碼
MERGED = {"0016": "0007", "0038": "0002"}
# 比較組：國內研究型綜合大學
PEERS = {
    "0003": "臺大", "0002": "清大", "0007": "陽明交大", "0005": "成大",
    "0001": "政大", "0006": "中興", "0008": "中央", "0009": "中山",
}
# 臺灣學科標準分類（第 5 次修正）領域，科系代碼前 2 碼
FIELDS = {
    "00": "通識", "01": "教育", "02": "藝術及人文", "03": "社會科學、新聞學及圖書資訊",
    "04": "商業、管理及法律", "05": "自然科學、數學及統計", "06": "資訊通訊科技",
    "07": "工程、製造及營建", "08": "農業、林業、漁業及獸醫", "09": "醫藥衛生及社會福利",
    "10": "服務", "99": "其他",
}
GRADES = ["華語先修生", "一年級", "二年級", "三年級", "四年級", "五年級", "六年級", "七年級", "延修生"]
GRAD_LEVELS = {"博士", "碩士"}


def read_raw(year: int, name: str) -> pd.DataFrame | None:
    path = RAW / f"{year}_{name}.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path, encoding="utf-8-sig", dtype=str)
    df.columns = [c.strip().replace("日間_進修別", "日間∕進修別") for c in df.columns]
    df = df.apply(lambda s: s.str.strip())
    if "學年度" not in df.columns:
        df.insert(0, "學年度", str(year))
    df["學年度"] = df["學年度"].astype(int)
    return df


def to_num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.str.replace(",", "", regex=False).replace({"-": "0", "": "0"}), errors="coerce").fillna(0).astype(int)


def school_code(s: pd.Series) -> pd.Series:
    return s.str.zfill(4).replace(MERGED)


def division(s: pd.Series) -> pd.Series:
    """「D 日」→ 日間、「N 職」→ 在職專班、「P 進」「N 進」「N 修」→ 進修部。"""
    def one(v: str) -> str:
        if "日" in v:
            return "日間"
        if "職" in v:
            return "在職專班"
        return "進修部"
    return s.map(one)


def level(s: pd.Series) -> pd.Series:
    """「D 博士」→ 博士。"""
    return s.str.split(" ", n=1).str[-1]


def normalize_grade_cols(df: pd.DataFrame) -> pd.DataFrame:
    rename = {}
    for c in df.columns:
        m = re.fullmatch(r"(.+?)(男|女)生?", c)
        if m and m.group(1) in GRADES:
            rename[c] = f"{m.group(1)}{m.group(2)}"
    return df.rename(columns=rename)


def add_common(df: pd.DataFrame) -> pd.DataFrame:
    df["學校代碼"] = school_code(df["學校代碼"])
    df["部別"] = division(df["日間∕進修別"])
    df["等級別"] = level(df["等級別"])
    df["學制"] = df["等級別"].map(lambda v: "研究所" if v in GRAD_LEVELS else "大學部及專科")
    df["比較組"] = df["學校代碼"].isin(PEERS)
    df["學校簡稱"] = df["學校代碼"].map(PEERS)
    return df


def latest_names(frames: list[pd.DataFrame]) -> dict[str, str]:
    allrows = pd.concat([f[["學年度", "學校代碼", "學校名稱"]] for f in frames])
    allrows = allrows.sort_values("學年度")
    return allrows.groupby("學校代碼")["學校名稱"].last().to_dict()


# ---------- 學生數 ----------

def build_students(years: range, dataset: str) -> pd.DataFrame:
    """回傳寬表：每列＝學年度×學校×（科系）×部別×等級，含各年級男女與合計。"""
    frames = []
    for y in years:
        df = read_raw(y, dataset)
        if df is None:
            continue
        df = normalize_grade_cols(df)
        for g in GRADES:
            for sex in "男女":
                col = f"{g}{sex}"
                df[col] = to_num(df[col]) if col in df.columns else 0
        df["男"] = df[[f"{g}男" for g in GRADES]].sum(axis=1)
        df["女"] = df[[f"{g}女" for g in GRADES]].sum(axis=1)
        df["學生數"] = df["男"] + df["女"]
        df["一年級學生數"] = df["一年級男"] + df["一年級女"]
        if "總計" in df.columns:  # 有官方總計的年度，順便驗算
            official = to_num(df["總計"])
            bad = (official != df["學生數"]).sum()
            if bad:
                raise ValueError(f"{y}_{dataset}: {bad} 列年級加總 ≠ 官方總計")
        frames.append(df)
    df = add_common(pd.concat(frames, ignore_index=True))
    keep = ["學年度", "學校代碼", "學校名稱", "學校簡稱", "比較組", "縣市名稱", "體系別"]
    if dataset == "students":
        keep += ["科系代碼", "科系名稱"]
    keep += ["部別", "等級別", "學制", "學生數", "男", "女", "一年級學生數"]
    keep += [f"{g}{s}" for g in GRADES for s in "男女"]
    return df[keep]


def students_long(wide: pd.DataFrame) -> pd.DataFrame:
    """年級×性別攤平成長表，Tableau 拖性別／年級當 Dimension 最方便。"""
    id_cols = ["學年度", "學校代碼", "學校名稱", "學校簡稱", "比較組", "部別", "等級別", "學制"]
    value_cols = [f"{g}{s}" for g in GRADES for s in "男女"]
    long = wide[id_cols + value_cols].melt(id_vars=id_cols, var_name="年級性別", value_name="人數")
    long = long[long["人數"] > 0].copy()
    long["年級"] = long["年級性別"].str[:-1]
    long["性別"] = long["年級性別"].str[-1]
    long["年級排序"] = long["年級"].map({g: i for i, g in enumerate(GRADES)})
    return long.drop(columns="年級性別")


# ---------- 畢業生 ----------

def build_graduates(years: range) -> pd.DataFrame:
    frames = []
    for y in years:
        df = read_raw(y, "graduate")
        if df is None:
            continue
        df = df.rename(columns={"男生": "上學年畢業生男", "女生": "上學年畢業生女"})
        df["男"] = to_num(df["上學年畢業生男"])
        df["女"] = to_num(df["上學年畢業生女"])
        frames.append(df)
    df = add_common(pd.concat(frames, ignore_index=True))
    df["畢業生數"] = df["男"] + df["女"]
    # 檔案的「上學年畢業生」：114 年檔＝113 學年畢業
    df["畢業學年度"] = df["學年度"] - 1
    keep = ["畢業學年度", "學校代碼", "學校名稱", "學校簡稱", "比較組", "部別", "等級別", "學制", "畢業生數", "男", "女"]
    return df[keep]


# ---------- 專任教師 ----------

def teacher_rank(col: str) -> str | None:
    if any(k in col for k in ("助教", "其他", "教官", "護理")):
        return None
    for rank in ("助理教授", "副教授", "教授", "講師"):
        if rank in col:
            return rank
    if "專業技術人員" in col or "專案教學人員" in col:  # 105 年欄位沒分職級
        return "未分職級"
    return None


def build_teachers(years: range) -> pd.DataFrame:
    rows = []
    for y in years:
        df = read_raw(y, "teacher")
        if df is None:
            continue
        df["學校代碼"] = school_code(df["學校代碼"])
        for col in df.columns:
            rank = teacher_rank(col)
            sex = col.rstrip("*")[-1:]
            if rank is None or sex not in "男女":
                continue
            part = df[["學年度", "學校代碼"]].copy()
            part["職級"], part["性別"], part["人數"] = rank, sex, to_num(df[col])
            rows.append(part)
    t = pd.concat(rows, ignore_index=True)
    return t.groupby(["學年度", "學校代碼", "職級", "性別"], as_index=False)["人數"].sum()


# ---------- 系所（成大） ----------

def build_departments(students_dept: pd.DataFrame) -> pd.DataFrame:
    d = students_dept[(students_dept["學校代碼"] == NCKU) & (students_dept["學年度"] >= 106)].copy()
    d["領域編號"] = d["科系代碼"].str[:2]
    d["領域"] = d["領域編號"].map(FIELDS).fillna("其他")
    # 同一科系代碼底下有多個專班，取最短名稱當系所名稱（通常就是本系）
    main = d.groupby("科系代碼")["科系名稱"].agg(lambda s: min(s, key=len))
    d["系所名稱"] = d["科系代碼"].map(main)
    keep = ["學年度", "科系代碼", "系所名稱", "科系名稱", "領域編號", "領域", "部別", "等級別", "學制", "學生數", "男", "女", "一年級學生數"]
    return d[keep]


# ---------- 各校年度摘要 ----------

def build_summary(stu: pd.DataFrame, grad: pd.DataFrame, teach: pd.DataFrame, names: dict) -> pd.DataFrame:
    key = ["學年度", "學校代碼"]
    s = stu.groupby(key)[["學生數", "女", "一年級學生數"]].sum()
    for lv in ("博士", "碩士"):
        s[f"{lv}生數"] = stu[stu["等級別"] == lv].groupby(key)["學生數"].sum()
    s["大學部及專科學生數"] = stu[stu["學制"] == "大學部及專科"].groupby(key)["學生數"].sum()
    s["日間學生數"] = stu[stu["部別"] == "日間"].groupby(key)["學生數"].sum()
    s = s.fillna(0)
    s["專任教師數"] = teach.groupby(key)["人數"].sum()
    gr = grad.groupby(["畢業學年度", "學校代碼"])["畢業生數"].sum()
    gr.index = gr.index.set_names(key)
    s["畢業生數"] = gr
    s = s.reset_index().rename(columns={"女": "女學生數"})
    s["研究生數"] = s["博士生數"] + s["碩士生數"]
    s["研究生占比"] = (s["研究生數"] / s["學生數"]).round(4)
    s["女性比例"] = (s["女學生數"] / s["學生數"]).round(4)
    s["學生數每位專任教師"] = (s["學生數"] / s["專任教師數"]).round(2)
    s["學校名稱"] = s["學校代碼"].map(names)
    s["學校簡稱"] = s["學校代碼"].map(PEERS)
    s["比較組"] = s["學校代碼"].isin(PEERS)
    s["是否成大"] = s["學校代碼"] == NCKU
    s["全國學生數排名"] = s.groupby("學年度")["學生數"].rank(ascending=False, method="min").astype(int)
    cols = ["學年度", "學校代碼", "學校名稱", "學校簡稱", "比較組", "是否成大", "學生數", "全國學生數排名",
            "大學部及專科學生數", "碩士生數", "博士生數", "研究生數", "研究生占比", "日間學生數",
            "一年級學生數", "女學生數", "女性比例", "專任教師數", "學生數每位專任教師", "畢業生數"]
    return s[cols]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    years = range(103, 115)
    stu = build_students(years, "student")
    stu_dept = build_students(years, "students")
    grad = build_graduates(years)
    teach = build_teachers(years)
    names = latest_names([stu, grad.rename(columns={"畢業學年度": "學年度"})])
    for df in (stu, grad):
        df["學校名稱"] = df["學校代碼"].map(names)
    teach["學校名稱"] = teach["學校代碼"].map(names)
    teach["學校簡稱"] = teach["學校代碼"].map(PEERS)
    teach["比較組"] = teach["學校代碼"].isin(PEERS)

    tables = {
        "各校年度摘要": build_summary(stu, grad, teach, names),
        "學生數_長表": students_long(stu),
        "成大系所學生數": build_departments(stu_dept),
        "畢業生數": grad,
        "專任教師數": teach,
    }
    for name, df in tables.items():
        df.to_csv(OUT / f"{name}.csv", index=False, encoding="utf-8-sig")
        print(f"{name}: {len(df):,} 列")
    # Tableau Public 網頁版可直接上傳 xlsx；長表較大，只放 CSV
    with pd.ExcelWriter(OUT / "ncku_dashboard.xlsx") as xw:
        for name, df in tables.items():
            if name != "學生數_長表":
                df.to_excel(xw, sheet_name=name, index=False)


if __name__ == "__main__":
    main()
