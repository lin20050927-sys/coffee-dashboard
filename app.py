# -*- coding: utf-8 -*-
"""
Spyder Editor

This is a temporary script file.
"""
import warnings
import matplotlib.pyplot as plt
import pandas as pd
import os

warnings.filterwarnings("ignore", category=UserWarning)

# 指定 Windows 中文字型（若微軟正黑體無效，可改試 'PMingLiU' 或 'DFKai-SB'）
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "PMingLiU", "DFKai-SB"]
plt.rcParams["axes.unicode_minus"] = False

# 檔案直接放在 C 槽
df_cust = pd.read_csv(r"C:\customer.csv")
df_gen = pd.read_csv(r"C:\generations.csv")
df_tx = pd.read_csv(r"C:\sales receipts.csv")

# 將 home_store 轉為字串，避免被當成數值做區間分箱
df_cust["home_store"] = df_cust["home_store"].astype(str)

store_counts = df_cust["home_store"].value_counts()
print(store_counts)

plt.figure(figsize=(6, 4))
store_counts.plot(kind="bar", color="#4C72B0")
plt.title("各常去門市（home_store）顧客數")
plt.xlabel("門市代號")
plt.ylabel("顧客數")
plt.xticks(rotation=0)
plt.tight_layout()
plt.show()

gender_counts = df_cust["gender"].value_counts(dropna=False)
gender_pct = (df_cust["gender"].value_counts(normalize=True, dropna=False) * 100).round(2)

gender_table = pd.DataFrame({
    "人數": gender_counts,
    "佔比(%)": gender_pct
})
print(gender_table)

plt.figure(figsize=(6, 4))
gender_counts.plot(kind="bar", color=["#4C72B0", "#DD8452", "#55A868"])
plt.title("顧客性別分布")
plt.xlabel("性別")
plt.ylabel("顧客數")
plt.xticks(rotation=0)
plt.tight_layout()
plt.show()

ref_date = pd.Timestamp("2019-04-30")
df_cust["age"] = ((ref_date - pd.to_datetime(df_cust["birthdate"])).dt.days / 365.25).astype(int)

age_bins = [0, 19, 29, 39, 49, 59, 69, 120]
age_labels = ["19歲以下", "20-29歲", "30-39歲", "40-49歲", "50-59歲", "60-69歲", "70歲以上"]

df_cust["age_group"] = pd.cut(df_cust["age"], bins=age_bins, labels=age_labels)

# 合併世代資料表（依 birth_year）
df_cust = df_cust.merge(df_gen, on="birth_year", how="left")

age_counts = df_cust["age_group"].value_counts().sort_index()
print("=== 各年齡層顧客數 ===")
print(age_counts)

gen_order = ["Gen Z", "Younger Millennials", "Older Millennials", "Gen X", "Baby Boomers"]
gen_counts = df_cust["generation"].value_counts().reindex(gen_order)
print("\n=== 各世代顧客數 ===")
print(gen_counts)

plt.figure(figsize=(8, 4))
age_counts.plot(kind="bar", color="#2A9D8F")
plt.title("顧客年齡層分布")
plt.xlabel("年齡層")
plt.ylabel("顧客數")
plt.xticks(rotation=0)
plt.tight_layout()
plt.show()


import numpy as np

df_merged = df_tx.merge(df_cust, on="customer_id", how="left")
member_ids = set(df_cust["customer_id"].dropna())
df_merged["member_type"] = np.where(
    df_merged["customer_id"].isin(member_ids),
    "已綁定會員",
    "未綁定／非會員"
)

member_ratio = df_merged.groupby("member_type").agg(
    交易筆數=("line_item_id", "count"),
    總銷售金額=("line_item_amount", "sum"),
    平均明細金額=("line_item_amount", "mean")
)

total_tx = member_ratio["交易筆數"].sum()
total_rev = member_ratio["總銷售金額"].sum()

member_ratio["筆數佔比(%)"] = (member_ratio["交易筆數"] / total_tx * 100).round(2)
member_ratio["金額佔比(%)"] = (member_ratio["總銷售金額"] / total_rev * 100).round(2)
member_ratio["平均明細金額"] = member_ratio["平均明細金額"].round(2)

print("=== 是否為會員比例摘要 ===")
print(member_ratio[["交易筆數", "筆數佔比(%)", "總銷售金額", "金額佔比(%)", "平均明細金額"]])

# 畫出「交易筆數佔比」與「總銷售金額佔比」對比圖
fig, axes = plt.subplots(1, 2, figsize=(9, 3.8))

member_ratio["筆數佔比(%)"].plot(kind="bar", ax=axes[0], color=["#4C72B0", "#DD8452"])
axes[0].set_title("交易筆數佔比（%）")
axes[0].set_ylabel("佔比 (%)")
axes[0].set_ylim(0, 100)
axes[0].tick_params(axis="x", rotation=0)

member_ratio["金額佔比(%)"].plot(kind="bar", ax=axes[1], color=["#2A9D8F", "#E9C46A"])
axes[1].set_title("總銷售金額佔比（%）")
axes[1].set_ylabel("佔比 (%)")
axes[1].set_ylim(0, 100)
axes[1].tick_params(axis="x", rotation=0)

plt.tight_layout()
plt.show()
output_dir = r"C:\output"
output_dir = r"C:\output"
os.makedirs(output_dir, exist_ok=True)

# 匯出會員比例表（供後續或 Streamlit 網站使用）
member_ratio.to_csv(os.path.join(output_dir, "summary_member_ratio.csv"), encoding="utf-8-sig")

df_sales = pd.read_csv(r"C:\sales receipts.csv")

df_merged = pd.merge(
    df_sales,
    df_cust[["customer_id", "gender", "home_store", "age", "age_group", "generation"]],
    on="customer_id",
    how="left"
)

df_merged["is_member"] = df_merged["age_group"].notnull().map({
    True: "已綁定會員",
    False: "未綁定／非會員"
})

member_summary = (
    df_merged.groupby("is_member")["line_item_amount"]
    .agg(總消費金額="sum", 交易筆數="count", 平均客單價="mean")
    .round(2)
)

print("總銷售筆數：", len(df_merged), "｜成功對到會員分層筆數：", df_merged["age_group"].notnull().sum())
print("\n=== 會員 vs. 非會員消費表現 ===")
print(member_summary)

import os

output_dir = r"C:\coffee_project"
os.makedirs(output_dir, exist_ok=True)

df_mem = df_merged[df_merged["age_group"].notnull()].copy()

# 1. 年齡層（10年區隔）消費表現
age_sales = (
    df_mem.groupby("age_group", observed=False)["line_item_amount"]
    .agg(總消費金額="sum", 交易筆數="count", 平均客單價="mean")
    .round(2)
)

# 2. 世代消費表現
gen_order = ["Gen Z", "Younger Millennials", "Older Millennials", "Gen X", "Baby Boomers"]
gen_sales = (
    df_mem.groupby("generation", observed=False)["line_item_amount"]
    .agg(總消費金額="sum", 交易筆數="count", 平均客單價="mean")
    .reindex(gen_order)
    .round(2)
)

# 3. 主力門市（3, 5, 8）× 年齡層 總消費金額交叉表
top_stores = ["3", "5", "8"]
df_top_store = df_mem[df_mem["home_store"].isin(top_stores)].copy()

pivot_store_age = pd.pivot_table(
    df_top_store,
    values="line_item_amount",
    index="age_group",
    columns="home_store",
    aggfunc="sum",
    fill_value=0,
    observed=False
).round(2)

print("=== 各年齡層消費表現 ===")
print(age_sales)
print("\n=== 各世代消費表現 ===")
print(gen_sales)
print("\n=== 主力門市（3, 5, 8）× 年齡層 總消費金額 ===")
print(pivot_store_age)

# 4. 堆疊長條圖
pivot_store_age.plot(kind="bar", stacked=True, figsize=(8, 4))
plt.title("主力門市（3, 5, 8）各年齡層總消費金額分布")
plt.xlabel("年齡層（10年區隔）")
plt.ylabel("總消費金額")
plt.xticks(rotation=0)
plt.legend(title="常去門市 (home_store)")
plt.tight_layout()
plt.show()

# 5. 匯出彙總表到 C:\coffee_project
age_sales.to_csv(os.path.join(output_dir, "summary_age_sales.csv"), encoding="utf-8-sig")
gen_sales.to_csv(os.path.join(output_dir, "summary_generation_sales.csv"), encoding="utf-8-sig")
pivot_store_age.to_csv(os.path.join(output_dir, "pivot_store_age_sales.csv"), encoding="utf-8-sig")
print("已成功匯出至：", output_dir)

df_outlet = pd.read_csv(r"C:\sales_outlet.csv")

# 1. 依實際交易門市（sales_outlet_id）彙總訂單表現
store_tx = (
    df_sales.groupby("sales_outlet_id")
    .agg(
        交易明細數=("line_item_id", "count"),
        訂單數=("transaction_id", "nunique"),
        總銷售數量=("quantity", "sum"),
        總銷售金額=("line_item_amount", "sum")
    )
    .reset_index()
)

# 2. 計算各門市「平均每張訂單金額」
order_totals = (
    df_sales.groupby(["sales_outlet_id", "transaction_id"])["line_item_amount"]
    .sum()
    .reset_index()
)
store_avg_order = (
    order_totals.groupby("sales_outlet_id")["line_item_amount"]
    .mean()
    .reset_index()
    .rename(columns={"line_item_amount": "平均每單金額"})
)

# 3. 統計各門市常去會員數（home_store）
cust_store_cnt = (
    df_cust.groupby("home_store")["customer_id"]
    .count()
    .reset_index()
    .rename(columns={"home_store": "sales_outlet_id", "customer_id": "常去顧客數"})
)
cust_store_cnt["sales_outlet_id"] = cust_store_cnt["sales_outlet_id"].astype(int)

# 4. 合併門市主檔並計算「每平方英尺營收」
df_store_perf = (
    df_outlet.merge(store_tx, on="sales_outlet_id", how="left")
    .merge(store_avg_order, on="sales_outlet_id", how="left")
    .merge(cust_store_cnt, on="sales_outlet_id", how="left")
)

df_store_active = df_store_perf[df_store_perf["總銷售金額"].notna()].copy()
df_store_active["每平方英尺營收"] = df_store_active["總銷售金額"] / df_store_active["store_square_feet"]

cols_show = [
    "sales_outlet_id", "Neighorhood", "store_square_feet",
    "常去顧客數", "訂單數", "交易明細數", "總銷售金額", "平均每單金額", "每平方英尺營收"
]
print("=== 各營業門市規模、商圈與訂單營收表現 ===")
print(df_store_active[cols_show].round(2).to_string(index=False))

# 5. 畫出「總銷售金額」與「每平方英尺營收」對比圖
plot_store = df_store_active.sort_values("store_square_feet")
x_labels = [
    f"門市 {int(r.sales_outlet_id)} ({int(r.store_square_feet)} sq ft)\n{r.Neighorhood}"
    for _, r in plot_store.iterrows()
]

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
axes[0].bar(x_labels, plot_store["總銷售金額"], color="#4C72B0")
axes[0].set_title("各營業門市面積與總銷售金額")
axes[0].set_ylabel("總銷售金額")
axes[0].tick_params(axis="x", rotation=10)

axes[1].bar(x_labels, plot_store["每平方英尺營收"], color="#2A9D8F")
axes[1].set_title("各營業門市「每平方英尺營收」")
axes[1].set_ylabel("每平方英尺營收")
axes[1].tick_params(axis="x", rotation=10)

plt.tight_layout()
plt.show()

# 6. 匯出門市表現表
df_store_active[cols_show].round(2).to_csv(
    os.path.join(output_dir, "summary_store_size_sales.csv"),
    index=False,
    encoding="utf-8-sig"
)

import os
import warnings
import matplotlib.pyplot as plt
import pandas as pd

warnings.filterwarnings("ignore", category=UserWarning)
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "PMingLiU", "DFKai-SB"]
plt.rcParams["axes.unicode_minus"] = False

output_dir = r"C:\coffee_project"
os.makedirs(output_dir, exist_ok=True)

# 1. 從 C:\ 根目錄讀取 product.csv（若在子資料夾則自動搜尋）
prod_path = r"C:\product.csv"
if not os.path.exists(prod_path):
    for root, _, files in os.walk(r"C:\\"):
        if "product.csv" in files:
            prod_path = os.path.join(root, "product.csv")
            break

df_prod = pd.read_csv(prod_path)

df = df_merged.copy()
if "product_category" not in df.columns and "category" not in df.columns:
    cols_to_add = [c for c in df_prod.columns if c not in df.columns or c == "product_id"]
    df = df.merge(df_prod[cols_to_add], on="product_id", how="left")

# 自動辨識銷量與品類欄位
qty_col = "quantity" if "quantity" in df.columns else "_qty"
if qty_col == "_qty":
    df["_qty"] = 1
else:
    df[qty_col] = pd.to_numeric(df[qty_col], errors="coerce").fillna(1)

cat_col = next((c for c in ["product_category", "category", "product_type"] if c in df.columns), None)
if cat_col is None:
    print("目前可用欄位：", df.columns.tolist())
    raise ValueError("請確認上方欄位清單中哪一個是品類欄位。")

df_merged = df.copy()

total_rev = df["line_item_amount"].sum()
total_qty = df[qty_col].sum()

# 2. 品類結構彙總
cat_summary = (
    df.groupby(cat_col, dropna=False)
    .agg(
        明細筆數=("line_item_id", "count"),
        訂單數=("transaction_id", "nunique"),
        總銷量=(qty_col, "sum"),
        總營收=("line_item_amount", "sum"),
    )
    .sort_values("總營收", ascending=False)
)
cat_summary["平均單價"] = (cat_summary["總營收"] / cat_summary["總銷量"].replace(0, pd.NA)).astype(float).round(2)
cat_summary["營收佔比(%)"] = (cat_summary["總營收"] / total_rev * 100).round(2)
cat_summary["銷量佔比(%)"] = (cat_summary["總銷量"] / total_qty * 100).round(2)
cat_summary["營收vs銷量佔比差(pp)"] = (cat_summary["營收佔比(%)"] - cat_summary["銷量佔比(%)"]).round(2)
cat_summary["總營收"] = cat_summary["總營收"].round(2)

print("=== 1. 品類結構摘要 ===")
print(cat_summary)
cat_summary.to_csv(os.path.join(output_dir, "01_category_structure.csv"), encoding="utf-8-sig")

# 3. 視覺化：營收佔比 vs. 銷量佔比
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
cat_summary["營收佔比(%)"].sort_values().plot(kind="barh", ax=axes[0], color="#2A9D8F")
axes[0].set_title("各品類營收佔比（%）")
axes[0].set_xlabel("佔比 (%)")

cat_summary["銷量佔比(%)"].sort_values().plot(kind="barh", ax=axes[1], color="#4C72B0")
axes[1].set_title("各品類銷量佔比（%）")
axes[1].set_xlabel("佔比 (%)")

plt.tight_layout()
plt.show()

import os
import pandas as pd

output_dir = r"C:\coffee_project"
os.makedirs(output_dir, exist_ok=True)

df = df_merged.copy()

qty_col = "quantity" if "quantity" in df.columns else "_qty"
if qty_col == "_qty":
    df["_qty"] = 1
else:
    df[qty_col] = pd.to_numeric(df[qty_col], errors="coerce").fillna(1)

cat_col = next((c for c in ["product_category", "category", "product_type"] if c in df.columns), None)
prod_col = next((c for c in ["product", "product_name", "item_name", "product_type"] if c in df.columns), None)

# 避免 prod_col 與 cat_col 剛好抓到同一個欄位
group_cols = [c for c in [cat_col, prod_col] if c is not None]
group_cols = list(dict.fromkeys(group_cols))

total_rev = df["line_item_amount"].sum()
total_qty = df[qty_col].sum()

# 單品層級彙總
item_perf = (
    df.groupby(group_cols, dropna=False)
    .agg(
        總營收=("line_item_amount", "sum"),
        總銷量=(qty_col, "sum"),
        訂單數=("transaction_id", "nunique"),
    )
    .reset_index()
)
item_perf["平均成交單價"] = (item_perf["總營收"] / item_perf["總銷量"].replace(0, pd.NA)).astype(float).round(2)
item_perf["營收佔比(%)"] = (item_perf["總營收"] / total_rev * 100).round(2)
item_perf["銷量佔比(%)"] = (item_perf["總銷量"] / total_qty * 100).round(2)
item_perf["總營收"] = item_perf["總營收"].round(2)

# 營收冠軍 TOP 10 vs. 銷量冠軍 TOP 10
top_rev = item_perf.sort_values("總營收", ascending=False).head(10).reset_index(drop=True)
top_rev.index = top_rev.index + 1

top_qty = item_perf.sort_values("總銷量", ascending=False).head(10).reset_index(drop=True)
top_qty.index = top_qty.index + 1

print("=== 2A. 營收冠軍 TOP 10 ===")
print(top_rev)

print("\n=== 2B. 銷量冠軍 TOP 10 ===")
print(top_qty)

# 榜單交集與差異
target_col = prod_col if prod_col is not None else cat_col
rev_top_items = set(top_rev[target_col])
qty_top_items = set(top_qty[target_col])

print("\n=== 2C. 榜單比對 ===")
print("同時進營收 & 銷量 TOP 10：", sorted(rev_top_items & qty_top_items))
print("營收 TOP 10 但未進銷量 TOP 10（高單價／高貢獻）：", sorted(rev_top_items - qty_top_items))
print("銷量 TOP 10 但未進營收 TOP 10（高週轉／低單價）：", sorted(qty_top_items - rev_top_items))

top_rev.to_csv(os.path.join(output_dir, "02_top10_revenue.csv"), encoding="utf-8-sig")
top_qty.to_csv(os.path.join(output_dir, "02_top10_quantity.csv"), encoding="utf-8-sig")

import os
from itertools import combinations
import numpy as np
import pandas as pd

output_dir = r"C:\coffee_project"
os.makedirs(output_dir, exist_ok=True)

df = df_merged.copy()
cat_col = next((c for c in ["product_category", "category", "product_type"] if c in df.columns), None)
if cat_col is None:
    raise ValueError("找不到品類欄位，請檢查 df.columns。")

# 1. 每張訂單購買了哪些不重複品類
tx_cats = (
    df.groupby("transaction_id")[cat_col]
    .apply(lambda s: sorted(set(s.dropna())))
)
total_tx_count = len(tx_cats)
multi_tx_cats = tx_cats[tx_cats.str.len() >= 2]

# 2. 計算品類兩兩共現次數
pair_counts = {}
for cats_in_tx in multi_tx_cats:
    for c1, c2 in combinations(cats_in_tx, 2):
        pair_counts[(c1, c2)] = pair_counts.get((c1, c2), 0) + 1

# 3. 計算各品類出現在多少張訂單中
cat_tx_freq = {
    c: int((tx_cats.apply(lambda s: c in s)).sum())
    for c in sorted(df[cat_col].dropna().unique())
}

# 4. 計算支持度（Support）、條件機率（Confidence）、提升度（Lift）
basket_rows = []
for (c1, c2), co_cnt in pair_counts.items():
    sup = co_cnt / total_tx_count
    sup_c1 = cat_tx_freq[c1] / total_tx_count
    sup_c2 = cat_tx_freq[c2] / total_tx_count
    lift = sup / (sup_c1 * sup_c2) if (sup_c1 * sup_c2) > 0 else np.nan
    basket_rows.append({
        "品類A": c1,
        "品類B": c2,
        "共同出現訂單數": co_cnt,
        "整單支持度(%)": round(sup * 100, 2),
        "A→B 購買機率(%)": round(co_cnt / cat_tx_freq[c1] * 100, 2),
        "B→A 購買機率(%)": round(co_cnt / cat_tx_freq[c2] * 100, 2),
        "提升度 (Lift)": round(lift, 2),
    })

df_basket = pd.DataFrame(basket_rows).sort_values("共同出現訂單數", ascending=False).reset_index(drop=True)

print(f"=== 3. 整單購物籃組合（總訂單數：{total_tx_count}，多品類訂單數：{len(multi_tx_cats)}，佔比：{len(multi_tx_cats)/total_tx_count*100:.2f}%）===")
print(df_basket.head(15))
df_basket.to_csv(os.path.join(output_dir, "03_basket_category_pairs.csv"), encoding="utf-8-sig", index=False)

import os
import warnings
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=UserWarning)
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "PMingLiU", "DFKai-SB"]
plt.rcParams["axes.unicode_minus"] = False

output_dir = r"C:\coffee_project"
os.makedirs(output_dir, exist_ok=True)

df = df_merged.copy()

qty_col = "quantity" if "quantity" in df.columns else "_qty"
if qty_col == "_qty":
    df["_qty"] = 1
else:
    df[qty_col] = pd.to_numeric(df[qty_col], errors="coerce").fillna(1)

cat_col = next((c for c in ["product_category", "category", "product_type"] if c in df.columns), None)
prod_col = next((c for c in ["product", "product_name", "item_name", "product_type"] if c in df.columns), None)

def classify_cup_size(row):
    # 1. 若有獨立杯型／單位欄位，優先判斷
    for col in ["size", "cup_size", "unit_of_measure"]:
        if col in row.index and pd.notnull(row[col]):
            val = str(row[col]).strip().lower()
            if val in ["lg", "large", "l", "大杯"]:
                return "大杯 (Lg)"
            if val in ["rg", "regular", "r", "一般杯", "中杯"]:
                return "一般杯 (Rg)"

    # 2. 從商品名稱或描述文字中辨識尾碼／標記 Lg 或 Rg
    text = " ".join(
        str(row[c]) for c in [prod_col, "product_type", "description"]
        if c is not None and c in row.index and pd.notnull(row[c])
    ).strip().lower()

    tokens = text.replace("(", " ").replace(")", " ").split()
    if "lg" in tokens or "large" in tokens or "大杯" in text:
        return "大杯 (Lg)"
    if "rg" in tokens or "regular" in tokens or "一般杯" in text:
        return "一般杯 (Rg)"
    return "未標示"

df["cup_type"] = df.apply(classify_cup_size, axis=1)
df_merged["cup_type"] = df["cup_type"]

total_rev = df["line_item_amount"].sum()
total_qty = df[qty_col].sum()

# 4A. 杯型整體點單偏好
cup_order = ["大杯 (Lg)", "一般杯 (Rg)", "未標示"]
cup_summary = (
    df.groupby("cup_type")
    .agg(
        明細筆數=("line_item_id", "count"),
        訂單數=("transaction_id", "nunique"),
        總銷量=(qty_col, "sum"),
        總營收=("line_item_amount", "sum"),
        平均明細金額=("line_item_amount", "mean"),
    )
    .reindex(cup_order)
    .dropna(how="all")
)
cup_summary["銷量佔比(%)"] = (cup_summary["總銷量"] / total_qty * 100).round(2)
cup_summary["營收佔比(%)"] = (cup_summary["總營收"] / total_rev * 100).round(2)
cup_summary["平均單價"] = (cup_summary["總營收"] / cup_summary["總銷量"].replace(0, np.nan)).round(2)
cup_summary[["總營收", "平均明細金額"]] = cup_summary[["總營收", "平均明細金額"]].round(2)

print("=== 4A. 杯型整體點單偏好 ===")
print(cup_summary)

# 4B. 各品類的杯型銷量佔比（%）
if cat_col is not None:
    cup_cat_qty = pd.pivot_table(
        df,
        values=qty_col,
        index=cat_col,
        columns="cup_type",
        aggfunc="sum",
        fill_value=0,
    )
    existing_cols = [c for c in cup_order if c in cup_cat_qty.columns]
    cup_cat_qty = cup_cat_qty[existing_cols]
    cup_cat_qty_pct = (cup_cat_qty.div(cup_cat_qty.sum(axis=1).replace(0, np.nan), axis=0) * 100).round(2)

    print("\n=== 4B. 各品類杯型銷量佔比（%）===")
    print(cup_cat_qty_pct)
    cup_cat_qty_pct.to_csv(os.path.join(output_dir, "04_cup_by_category_pct.csv"), encoding="utf-8-sig")

    # 視覺化：各品類杯型佔比堆疊長條圖
    ax = cup_cat_qty_pct.sort_values(by=existing_cols[0], ascending=True).plot(
        kind="barh",
        stacked=True,
        figsize=(9.5, 4.8),
        color=["#2A9D8F", "#4C72B0", "#BDBDBD"][: len(existing_cols)],
    )
    ax.set_title("各品類杯型銷量佔比（%）")
    ax.set_xlabel("銷量佔比 (%)")
    ax.set_ylabel("品類")
    plt.tight_layout()
    plt.show()

cup_summary.to_csv(os.path.join(output_dir, "04_cup_preference_summary.csv"), encoding="utf-8-sig")

import os
import warnings
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=UserWarning)
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "PMingLiU", "DFKai-SB"]
plt.rcParams["axes.unicode_minus"] = False

output_dir = r"C:\coffee_project"
os.makedirs(output_dir, exist_ok=True)

df = df_merged.copy()
qty_col = "quantity" if "quantity" in df.columns else "_qty"
if qty_col == "_qty":
    df["_qty"] = 1
else:
    df[qty_col] = pd.to_numeric(df[qty_col], errors="coerce").fillna(1)

# 自動辨識日期時間欄位
if "transaction_datetime" in df.columns:
    dt = pd.to_datetime(df["transaction_datetime"], errors="coerce")
elif "transaction_date" in df.columns and "transaction_time" in df.columns:
    dt = pd.to_datetime(
        df["transaction_date"].astype(str) + " " + df["transaction_time"].astype(str),
        errors="coerce",
    )
elif "transaction_time" in df.columns:
    dt = pd.to_datetime(df["transaction_time"], errors="coerce")
else:
    dt = pd.Series(pd.NaT, index=df.index)

df["hour"] = dt.dt.hour
total_rev = df["line_item_amount"].sum()

hourly_pace = (
    df.dropna(subset=["hour"])
    .groupby("hour")
    .agg(
        訂單數=("transaction_id", "nunique"),
        銷量=(qty_col, "sum"),
        營收=("line_item_amount", "sum"),
    )
)
hourly_pace["營收佔比(%)"] = (hourly_pace["營收"] / total_rev * 100).round(2)
hourly_pace["平均每單金額"] = (hourly_pace["營收"] / hourly_pace["訂單數"].replace(0, np.nan)).round(2)
hourly_pace["營收"] = hourly_pace["營收"].round(2)

print("=== 5A. 小時營運節奏 ===")
print(hourly_pace)
hourly_pace.to_csv(os.path.join(output_dir, "05a_hourly_rhythm.csv"), encoding="utf-8-sig")

fig, ax = plt.subplots(figsize=(9, 4))
hourly_pace["營收"].plot(kind="bar", ax=ax, color="#E76F51")
ax.set_title("各小時營收節奏")
ax.set_xlabel("小時 (Hour)")
ax.set_ylabel("總營收")
ax.tick_params(axis="x", rotation=0)
plt.tight_layout()
plt.show()

import matplotlib.pyplot as plt
import pandas as pd

# 1. 讀取 C 槽的交易明細檔（若你的檔案放在 C:\期末報告\sales receipts.csv，請把路徑改成 r"C:\期末報告\sales receipts.csv"）
csv_path = r"C:\sales receipts.csv"
df_receipts = pd.read_csv(csv_path)

print("實際欄位名稱：", list(df_receipts.columns))

# --- 欄位對應設定（若執行後提示找不到欄位，請依上面印出的名稱修改這 4 個變數） ---
time_col = "transaction_time"  # 交易時間欄位
store_col = "sales_outlet_id"  # 門市編號欄位（若你的表叫 store_id 或 home_store，請改這裡）
amount_col = "line_item_amount"  # 金額欄位（若叫 total_amount 或 amount，請改這裡）
order_col = None  # 若有唯一訂單編號欄位（如 transaction_id），可填字串；若為 None 則以明細筆數計算

# 檢查欄位是否存在，若不存在就提示實際欄位並中止該段
missing_cols = [c for c in [time_col, store_col, amount_col] if c not in df_receipts.columns]
if missing_cols:
  raise ValueError(
      f"找不到欄位 {missing_cols}，請將上方變數改為實際欄位名稱：{list(df_receipts.columns)}"
  )

# 2. 萃取小時（0~23）與門市字串
df_hour = df_receipts.copy()
df_hour["dt"] = pd.to_datetime(df_hour[time_col], format="mixed", errors="coerce")
df_hour["hour"] = df_hour["dt"].dt.hour
df_hour["store_str"] = df_hour[store_col].astype(str)

# 3. 依「門市 × 小時」彙總交易數與銷售金額
if order_col and order_col in df_hour.columns:
  tx_agg = (order_col, "nunique")
else:
  tx_agg = ("dt", "count")

hourly_summary = (
    df_hour.dropna(subset=["hour"])
    .groupby(["store_str", "hour"], observed=False)
    .agg(tx_count=tx_agg, total_sales=(amount_col, "sum"))
    .reset_index()
)

# 4. 印出各門市「有紀錄時段」與「熱銷時段（前 3 名）」
print("\n=== 各門市營運時段與熱銷時段摘要 ===")
for store, grp in hourly_summary.groupby("store_str"):
  active_hours = sorted(grp["hour"].astype(int).unique().tolist())
  late_night_hours = [h for h in active_hours if 1 <= h <= 5]

  top3_sales = grp.sort_values("total_sales", ascending=False).head(3)
  top3_sales_str = "、".join(
      [f"{int(r.hour)}:00 (${r.total_sales:,.2f})" for _, r in top3_sales.iterrows()]
  )

  top3_tx = grp.sort_values("tx_count", ascending=False).head(3)
  top3_tx_str = "、".join(
      [f"{int(r.hour)}:00 ({int(r.tx_count)} 筆)" for _, r in top3_tx.iterrows()]
  )

  print(f"【門市 {store}】")
  print(
      f"  有交易紀錄的小時：{active_hours[0]}～{active_hours[-1]} 點（1～5 點有紀錄的小時：{late_night_hours if late_night_hours else '無'}）"
  )
  print(f"  銷售金額 Top 3 時段：{top3_sales_str}")
  print(f"  交易筆數 Top 3 時段：{top3_tx_str}")

# 5. 畫出 0~23 點銷售金額走勢（特別標出 1~5 點僅第 5 家店有資料）
plt.figure(figsize=(12, 5.5))
for store, grp in hourly_summary.groupby("store_str"):
  grp_sorted = grp.sort_values("hour")
  plt.plot(
      grp_sorted["hour"],
      grp_sorted["total_sales"],
      marker="o",
      linewidth=2,
      label=f"Store {store}",
  )

plt.axvspan(1, 5, alpha=0.14, label="1:00 - 5:00 (Store 5 only)")
plt.xticks(range(0, 24))
plt.xlabel("Hour of Day (0 - 23)")
plt.ylabel("Total Sales")
plt.title("Hourly Sales by Store (1:00-5:00 Only in Store 5)")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.4)
plt.tight_layout()
plt.show()

import os
import warnings
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=UserWarning)
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "PMingLiU", "DFKai-SB"]
plt.rcParams["axes.unicode_minus"] = False

output_dir = r"C:\coffee_project"
os.makedirs(output_dir, exist_ok=True)

df = df_merged.copy()
qty_col = "quantity" if "quantity" in df.columns else "_qty"
if qty_col == "_qty":
    df["_qty"] = 1
else:
    df[qty_col] = pd.to_numeric(df[qty_col], errors="coerce").fillna(1)

# 自動辨識日期欄位（若無日期欄，嘗試從 C:\Dates.csv 透過 transaction_date 對應）
if "transaction_date" in df.columns:
    d_series = pd.to_datetime(df["transaction_date"], errors="coerce")
elif "transaction_datetime" in df.columns:
    d_series = pd.to_datetime(df["transaction_datetime"], errors="coerce")
else:
    d_series = pd.Series(pd.NaT, index=df.index)

df["weekday_num"] = d_series.dt.dayofweek
weekday_map = {0: "週一", 1: "週二", 2: "週三", 3: "週四", 4: "週五", 5: "週六", 6: "週日"}
df["weekday"] = df["weekday_num"].map(weekday_map)
df["day_type"] = np.where(df["weekday_num"] >= 5, "週末", "平日")

weekly_pace = (
    df.dropna(subset=["weekday_num"])
    .groupby(["weekday_num", "weekday", "day_type"])
    .agg(
        訂單數=("transaction_id", "nunique"),
        銷量=(qty_col, "sum"),
        營收=("line_item_amount", "sum"),
    )
    .reset_index()
    .sort_values("weekday_num")
    .set_index("weekday")
)
weekly_pace["平均每單金額"] = (weekly_pace["營收"] / weekly_pace["訂單數"].replace(0, np.nan)).round(2)
weekly_pace["營收"] = weekly_pace["營收"].round(2)

print("=== 5B. 星期營運節奏 ===")
print(weekly_pace[["day_type", "訂單數", "銷量", "營收", "平均每單金額"]])
weekly_pace.to_csv(os.path.join(output_dir, "05b_weekly_rhythm.csv"), encoding="utf-8-sig")

fig, ax = plt.subplots(figsize=(8.5, 4))
weekly_pace["營收"].plot(kind="bar", ax=ax, color="#2A9D8F")
ax.set_title("各星期營收節奏")
ax.set_xlabel("星期")
ax.set_ylabel("總營收")
ax.tick_params(axis="x", rotation=0)
plt.tight_layout()
plt.show()

import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "PMingLiU", "DFKai-SB"]
plt.rcParams["axes.unicode_minus"] = False

df_sales = pd.read_csv(r"C:\sales receipts.csv")

# 1. 統一門市代號為字串，並篩選主力門市 3, 5, 8
df_sales["sales_outlet_id"] = df_sales["sales_outlet_id"].astype(str)
top_stores = ["3", "5", "8"]
df_sub = df_sales[df_sales["sales_outlet_id"].isin(top_stores)].copy()

# 2. 偵測日期欄位並轉為 datetime（若欄位名稱不同，可手動指定）
date_candidates = [
    "transaction_date",
    "date",
    "order_date",
    "receipt_date",
]
date_col = next((c for c in date_candidates if c in df_sub.columns), None)
if date_col is None:
  raise ValueError(
      f"找不到日期欄位，請確認欄位名稱：{df_sub.columns.tolist()}"
  )

df_sub["dt"] = pd.to_datetime(df_sub[date_col], errors="coerce")

# 3. 取得星期幾（0=週一 ... 6=週日）
weekday_map = {
    0: "週一",
    1: "週二",
    2: "週三",
    3: "週四",
    4: "週五",
    5: "週六",
    6: "週日",
}
weekday_order = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"]
df_sub["weekday"] = df_sub["dt"].dt.dayofweek.map(weekday_map)
df_sub["weekday"] = pd.Categorical(
    df_sub["weekday"], categories=weekday_order, ordered=True
)

# 4. 偵測訂單編號欄位（若無則改用明細筆數）
order_candidates = ["transaction_id", "order_id", "receipt_id", "invoice_id"]
order_col = next((c for c in order_candidates if c in df_sub.columns), None)

if order_col:
  daily_store = (
      df_sub.groupby(["sales_outlet_id", "weekday"], observed=False)
      .agg(
          總銷售金額=("line_item_amount", "sum"),
          訂單數=(order_col, "nunique"),
          交易明細數=("line_item_amount", "count"),
      )
      .reset_index()
  )
  daily_store["平均每單金額"] = (
      daily_store["總銷售金額"] / daily_store["訂單數"]
  ).round(2)
else:
  daily_store = (
      df_sub.groupby(["sales_outlet_id", "weekday"], observed=False)
      .agg(
          總銷售金額=("line_item_amount", "sum"),
          交易明細數=("line_item_amount", "count"),
      )
      .reset_index()
  )
  daily_store["平均每筆明細金額"] = (
      daily_store["總銷售金額"] / daily_store["交易明細數"]
  ).round(2)

# 5. 樞紐表：各門市 × 星期幾 總銷售金額
pivot_rev = daily_store.pivot(
    index="weekday", columns="sales_outlet_id", values="總銷售金額"
).round(2)
print("=== 各門市 × 星期幾 總銷售金額 ===")
print(pivot_rev)

# 6. 各門市星期營收佔比（%）檢視每家店自己的「節奏曲線」
pivot_share = pivot_rev.div(pivot_rev.sum(axis=0), axis=1).mul(100).round(2)
print("\n=== 各門市星期營收佔比（%） ===")
print(pivot_share)

# 7. 繪製三家店星期營收節奏折線圖
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

pivot_rev.plot(kind="line", marker="o", ax=axes[0])
axes[0].set_title("三家門市各星期總銷售金額節奏")
axes[0].set_xlabel("星期")
axes[0].set_ylabel("總銷售金額")
axes[0].grid(True, linestyle="--", alpha=0.4)
axes[0].legend(title="門市 (sales_outlet_id)")

pivot_share.plot(kind="line", marker="s", ax=axes[1])
axes[1].set_title("三家門市各星期營收佔比節奏（%）")
axes[1].set_xlabel("星期")
axes[1].set_ylabel("佔各店總營收比例 (%)")
axes[1].grid(True, linestyle="--", alpha=0.4)
axes[1].legend(title="門市 (sales_outlet_id)")

plt.tight_layout()
plt.show()

import os
import warnings
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=UserWarning)
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "PMingLiU", "DFKai-SB"]
plt.rcParams["axes.unicode_minus"] = False

output_dir = r"C:\coffee_project"
os.makedirs(output_dir, exist_ok=True)

df = df_merged.copy()

# 若尚未有 promo_item_yn，嘗試從 C:\product.csv 透過 product_id 補齊
if "promo_item_yn" not in df.columns:
    prod_path = r"C:\product.csv"
    if os.path.exists(prod_path):
        df_prod = pd.read_csv(prod_path)
        if "promo_item_yn" in df_prod.columns:
            df = df.merge(df_prod[["product_id", "promo_item_yn"]].drop_duplicates(), on="product_id", how="left")

if "promo_item_yn" not in df.columns:
    print("目前可用欄位：", df.columns.tolist())
    raise ValueError("找不到 promo_item_yn 欄位，請檢查資料表欄位名稱。")

qty_col = "quantity" if "quantity" in df.columns else "_qty"
if qty_col == "_qty":
    df["_qty"] = 1
else:
    df[qty_col] = pd.to_numeric(df[qty_col], errors="coerce").fillna(1)

cat_col = next((c for c in ["product_category", "category", "product_type"] if c in df.columns), None)

df["promo_flag"] = df["promo_item_yn"].fillna("未標示").astype(str).str.strip()
df_merged["promo_flag"] = df["promo_flag"]

total_rows = len(df)
total_qty = df[qty_col].sum()
total_rev = df["line_item_amount"].sum()

# 6A. 促銷旗標整體結構
promo_summary = df.groupby("promo_flag").agg(
    明細筆數=("line_item_id", "count"),
    涉及訂單數=("transaction_id", "nunique"),
    總銷量=(qty_col, "sum"),
    總營收=("line_item_amount", "sum"),
    平均明細金額=("line_item_amount", "mean"),
)
promo_summary["明細佔比(%)"] = (promo_summary["明細筆數"] / total_rows * 100).round(2)
promo_summary["銷量佔比(%)"] = (promo_summary["總銷量"] / total_qty * 100).round(2)
promo_summary["營收佔比(%)"] = (promo_summary["總營收"] / total_rev * 100).round(2)
promo_summary[["總營收", "平均明細金額"]] = promo_summary[["總營收", "平均明細金額"]].round(2)

print("=== 6A. 促銷旗標（promo_item_yn）整體結構 ===")
print(promo_summary)
promo_summary.to_csv(os.path.join(output_dir, "06a_promo_structure.csv"), encoding="utf-8-sig")

# 6B. 各品類的促銷營收佔比（%）
if cat_col is not None:
    promo_by_cat_rev = pd.pivot_table(
        df,
        values="line_item_amount",
        index=cat_col,
        columns="promo_flag",
        aggfunc="sum",
        fill_value=0,
    ).round(2)
    promo_by_cat_pct = (
        promo_by_cat_rev.div(promo_by_cat_rev.sum(axis=1).replace(0, np.nan), axis=0) * 100
    ).round(2)

    print("\n=== 6B. 各品類促銷營收佔比（%）===")
    print(promo_by_cat_pct)
    promo_by_cat_pct.to_csv(os.path.join(output_dir, "06b_promo_by_category_pct.csv"), encoding="utf-8-sig")

    ax = promo_by_cat_pct.sort_values(by=promo_by_cat_pct.columns[0], ascending=True).plot(
        kind="barh",
        stacked=True,
        figsize=(9.5, 4.6),
        color=["#E76F51", "#4C72B0", "#BDBDBD"][: len(promo_by_cat_pct.columns)],
    )
    ax.set_title("各品類促銷旗標營收佔比（%）")
    ax.set_xlabel("營收佔比 (%)")
    ax.set_ylabel("品類")
    plt.tight_layout()
    plt.show()
    
    import os
import warnings
import pandas as pd

warnings.filterwarnings("ignore", category=UserWarning)

output_dir = r"C:\coffee_project"
os.makedirs(output_dir, exist_ok=True)

df = df_merged.copy()

qty_col = "quantity" if "quantity" in df.columns else "_qty"
if qty_col == "_qty":
    df["_qty"] = 1
else:
    df[qty_col] = pd.to_numeric(df[qty_col], errors="coerce").fillna(1)

cat_col = next((c for c in ["product_category", "category", "product_type"] if c in df.columns), None)
if cat_col is None:
    raise ValueError("找不到品類欄位，請檢查 df.columns。")

# 確保 is_member 存在
if "is_member" not in df.columns:
    group_key = "age_group" if "age_group" in df.columns else "generation"
    df["is_member"] = df[group_key].notnull().map({
        True: "已綁定會員",
        False: "未綁定／非會員",
    })

df_mem = df[df["is_member"] == "已綁定會員"].copy()
gen_order = ["Gen Z", "Younger Millennials", "Older Millennials", "Gen X", "Baby Boomers"]

# 7A. 已綁定會員：世代 × 品類 總消費金額交叉表
if "generation" in df_mem.columns:
    gen_cat_rev = pd.pivot_table(
        df_mem,
        values="line_item_amount",
        index="generation",
        columns=cat_col,
        aggfunc="sum",
        fill_value=0,
        observed=False,
    ).reindex(gen_order).round(2)

    print("=== 7A. 已綁定會員：世代 × 品類 總消費金額 ===")
    print(gen_cat_rev)
    gen_cat_rev.to_csv(os.path.join(output_dir, "07a_member_gen_by_category.csv"), encoding="utf-8-sig")

# 7B. 已綁定會員：性別 × 品類 平均明細金額交叉表
if "gender" in df_mem.columns:
    gender_cat_mean = pd.pivot_table(
        df_mem,
        values="line_item_amount",
        index="gender",
        columns=cat_col,
        aggfunc="mean",
        fill_value=0,
        observed=False,
    ).round(2)

    print("\n=== 7B. 已綁定會員：性別 × 品類 平均明細金額 ===")
    print(gender_cat_mean)
    gender_cat_mean.to_csv(os.path.join(output_dir, "07b_member_gender_by_category_mean.csv"), encoding="utf-8-sig")

# 7C. 已綁定會員：世代 × 杯型 銷量分布
if "generation" in df_mem.columns and "cup_type" in df_mem.columns:
    gen_cup_qty = pd.pivot_table(
        df_mem,
        values=qty_col,
        index="generation",
        columns="cup_type",
        aggfunc="sum",
        fill_value=0,
        observed=False,
    ).reindex(gen_order)

    print("\n=== 7C. 已綁定會員：世代 × 杯型 銷量 ===")
    print(gen_cup_qty)
    gen_cup_qty.to_csv(os.path.join(output_dir, "07c_member_gen_by_cup.csv"), encoding="utf-8-sig")

# 7D. 會員 vs. 非會員 × 品類 總消費金額對比
mem_cat_rev = pd.pivot_table(
    df,
    values="line_item_amount",
    index="is_member",
    columns=cat_col,
    aggfunc="sum",
    fill_value=0,
).round(2)

print("\n=== 7D. 會員 vs. 非會員 × 品類 總消費金額 ===")
print(mem_cat_rev)
mem_cat_rev.to_csv(os.path.join(output_dir, "07d_member_vs_nonmember_category.csv"), encoding="utf-8-sig")

# 7E. 若有 promo_flag 且有世代欄位，加做 世代 × 促銷旗標 總消費金額
if "generation" in df_mem.columns and "promo_flag" in df_mem.columns:
    gen_promo_rev = pd.pivot_table(
        df_mem,
        values="line_item_amount",
        index="generation",
        columns="promo_flag",
        aggfunc="sum",
        fill_value=0,
        observed=False,
    ).reindex(gen_order).round(2)

    print("\n=== 7E. 已綁定會員：世代 × 促銷旗標 總消費金額 ===")
    print(gen_promo_rev)
    gen_promo_rev.to_csv(os.path.join(output_dir, "07e_member_gen_by_promo.csv"), encoding="utf-8-sig")
    
    import pandas as pd

# 1. 欄位防呆對應（依你的實際資料表欄位調整候選名稱）
sales_col = next(
    (c for c in ["line_total", "total_amount", "sales_amount", "amount", "revenue"] if c in df_sales.columns),
    None,
)
qty_col = next(
    (c for c in ["quantity", "qty", "units_sold", "item_qty"] if c in df_sales.columns),
    None,
)
item_col = next(
    (c for c in ["product_name", "item_name", "product_id", "sku", "product"] if c in df_sales.columns),
    None,
)
cat_col = next(
    (c for c in ["category", "product_category", "item_type", "cat_name"] if c in df_sales.columns),
    None,
)
store_col = next(
    (c for c in ["sales_outlet_id", "store_id", "outlet_id"] if c in df_sales.columns),
    None,
)

df_prod = df_sales.copy()
if sales_col is None and qty_col is not None and "unit_price" in df_prod.columns:
  df_prod["calc_sales"] = df_prod[qty_col] * df_prod["unit_price"]
  sales_col = "calc_sales"

# 2. 全館熱銷品項排行（依營收與銷量）
item_agg_dict = {}
if sales_col:
  item_agg_dict["total_sales"] = (sales_col, "sum")
if qty_col:
  item_agg_dict["total_qty"] = (qty_col, "sum")
item_agg_dict["tx_count"] = (df_prod.columns[0], "count")

top_items = (
    df_prod.groupby(item_col, dropna=False)
    .agg(**item_agg_dict)
    .sort_values(
        by="total_sales" if "total_sales" in item_agg_dict else "total_qty",
        ascending=False,
    )
    .reset_index()
)
if "total_sales" in top_items.columns:
  top_items["sales_share_pct"] = (
      top_items["total_sales"] / top_items["total_sales"].sum() * 100
  ).round(2)

print("=== 全館 Top 10 商品排行 ===")
print(top_items.head(10))

# 3. 品類貢獻度
if cat_col:
  cat_agg = {k: v for k, v in item_agg_dict.items()}
  cat_summary = (
      df_prod.groupby(cat_col, dropna=False)
      .agg(**cat_agg)
      .sort_values(
          by="total_sales" if "total_sales" in cat_agg else "total_qty",
          ascending=False,
      )
      .reset_index()
  )
  if "total_sales" in cat_summary.columns:
    cat_summary["revenue_share_pct"] = (
        cat_summary["total_sales"] / cat_summary["total_sales"].sum() * 100
    ).round(2)
  print("=== 品類貢獻摘要 ===")
  print(cat_summary)
  cat_summary.to_csv(
      f"{output_dir}/summary_category_contribution.csv",
      index=False,
      encoding="utf-8-sig",
  )

# 4. 主力門市（3, 5, 8）各自的 Top 5 商品
if store_col and item_col:
  df_main_store = df_prod[df_prod[store_col].astype(str).isin(["3", "5", "8"])]
  store_top_items = (
      df_main_store.groupby([store_col, item_col], dropna=False)
      .agg(**item_agg_dict)
      .reset_index()
  )
  sort_key = "total_sales" if "total_sales" in item_agg_dict else "total_qty"
  store_top_items["rank_in_store"] = store_top_items.groupby(store_col)[
      sort_key
  ].rank(ascending=False, method="first")
  top5_by_store = store_top_items[store_top_items["rank_in_store"] <= 5].sort_values(
      [store_col, "rank_in_store"]
  )
  print("=== 主力門市（3, 5, 8）Top 5 商品 ===")
  print(top5_by_store)
  top5_by_store.to_csv(
      f"{output_dir}/summary_top5_items_main_stores.csv",
      index=False,
      encoding="utf-8-sig",
  )

top_items.to_csv(
    f"{output_dir}/summary_top_items.csv", index=False, encoding="utf-8-sig"
)

# === 促銷與折扣效益分析（排除 sales_outlet_id 誤判並改用 unstack 轉樞紐） ===
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

output_dir = r"C:\coffee_project"
os.makedirs(output_dir, exist_ok=True)

if "df_merged" not in globals():
    df_sales = pd.read_csv(r"C:\sales receipts.csv")
    df_merged = pd.merge(
        df_sales,
        df_cust[["customer_id", "gender", "home_store", "age", "age_group", "generation"]],
        on="customer_id",
        how="left"
    )

df_work = df_merged.loc[:, ~df_merged.columns.duplicated()].copy()

store_col = "sales_outlet_id" if "sales_outlet_id" in df_work.columns else "home_store"
numeric_cols = df_work.select_dtypes(include=[np.number]).columns.tolist()
amount_col = "line_item_amount" if "line_item_amount" in df_work.columns else numeric_cols[0]

# 優先挑選真正的促銷旗標欄位，排除 store_col 與批發價
preferred_promo = ["promo_item_yn", "promo_yn", "promo_flag"]
other_promo = [
    c for c in df_work.columns
    if c != store_col
    and "price" not in c.lower()
    and any(k in c.lower() for k in ["promo", "discount", "coupon"])
]
promo_cols = [c for c in preferred_promo if c in df_work.columns] + [
    c for c in other_promo if c not in preferred_promo
]

print("可用的促銷／折扣旗標欄位：", promo_cols if promo_cols else "無")

if len(promo_cols) > 0:
    p_col = promo_cols[0]
    print(f"本次使用的促銷欄位：{p_col}（門市欄位：{store_col}，金額欄位：{amount_col}）")

    s_vec = df_work[store_col].iloc[:, 0] if isinstance(df_work[store_col], pd.DataFrame) else df_work[store_col]
    p_vec = df_work[p_col].iloc[:, 0] if isinstance(df_work[p_col], pd.DataFrame) else df_work[p_col]
    a_vec = pd.to_numeric(
        df_work[amount_col].iloc[:, 0] if isinstance(df_work[amount_col], pd.DataFrame) else df_work[amount_col],
        errors="coerce"
    )

    df_calc = pd.DataFrame({
        "store": s_vec,
        "promo": p_vec.fillna("未知").astype(str),
        "amount": a_vec
    })

    promo_summary = (
        df_calc.groupby(["store", "promo"], dropna=False)["amount"]
        .agg(
            交易明細數="count",
            總銷售金額="sum",
            平均明細金額="mean"
        )
        .round(2)
    )
    promo_summary.index.names = [store_col, p_col]

    print("\n=== 各門市 × 促銷／折扣狀態 銷售表現 ===")
    print(promo_summary)

    # 用 unstack 直接由 promo_summary 轉出樞紐表，避開 pivot_table 的 Grouper 問題
    promo_pivot = promo_summary["總銷售金額"].unstack(fill_value=0).round(2)

    promo_pivot.plot(kind="bar", figsize=(8, 4))
    plt.title(f"各門市 × {p_col} 總銷售金額對比")
    plt.xlabel("營業門市代號")
    plt.ylabel("總銷售金額")
    plt.xticks(rotation=0)
    plt.legend(title=p_col)
    plt.tight_layout()
    plt.show()

    promo_summary.to_csv(os.path.join(output_dir, "summary_promo_benefit.csv"), encoding="utf-8-sig")
    print("已匯出：", os.path.join(output_dir, "summary_promo_benefit.csv"))
else:
    print("找不到促銷旗標欄位，請確認欄位名稱。")
    
    # === 檢查 pastry inventory.csv 完整日期範圍與彙總報廢率 ===
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

output_dir = r"C:\coffee_project"
os.makedirs(output_dir, exist_ok=True)

df_waste = pd.read_csv(r"C:\pastry inventory.csv")

# 清理 % waste 欄位（例如把 "56%" 轉成數值 56.0，若沒有則自行計算）
if "% waste" in df_waste.columns:
    waste_pct_num = pd.to_numeric(
        df_waste["% waste"].astype(str).str.replace("%", "", regex=False).str.strip(),
        errors="coerce"
    )
else:
    waste_pct_num = (df_waste["waste"] / df_waste["start_of_day"].replace(0, np.nan) * 100)

df_waste = df_waste.copy()
df_waste["waste_pct_num"] = waste_pct_num
df_waste["date_parsed"] = pd.to_datetime(df_waste["transaction_date"], errors="coerce")

print("總筆數：", len(df_waste))
print("涵蓋日期：", sorted(df_waste["transaction_date"].dropna().unique().tolist()))
print("涵蓋門市：", sorted(df_waste["sales_outlet_id"].dropna().unique().tolist()))
print("日期分布筆數：")
print(df_waste["transaction_date"].value_counts().sort_index())

# 1. 各門市總備貨、總銷量、總報廢與整體報廢率
store_waste = (
    df_waste.groupby("sales_outlet_id", as_index=False)[["start_of_day", "quantity_sold", "waste"]]
    .sum()
)
store_waste["整體報廢率(%)"] = (
    store_waste["waste"] / store_waste["start_of_day"].replace(0, np.nan) * 100
).round(2)

print("\n=== 各門市糕點庫存與報廢彙總 ===")
print(store_waste)

# 2. 各品項總報廢率排行（前 10 高報廢品項）
prod_waste = (
    df_waste.groupby("product_id", as_index=False)[["start_of_day", "quantity_sold", "waste"]]
    .sum()
)
prod_waste["整體報廢率(%)"] = (
    prod_waste["waste"] / prod_waste["start_of_day"].replace(0, np.nan) * 100
).round(2)
prod_waste = prod_waste.sort_values("整體報廢率(%)", ascending=False)

print("\n=== 各糕點品項報廢率排行（前 10） ===")
print(prod_waste.head(10))

# 畫出各門市整體報廢率
fig, ax = plt.subplots(figsize=(7, 3.8))
ax.bar(store_waste["sales_outlet_id"].astype(str), store_waste["整體報廢率(%)"], color="#E76F51", width=0.45)
ax.set_title("各門市糕點整體報廢率（%）")
ax.set_xlabel("營業門市代號")
ax.set_ylabel("整體報廢率 (%)")
plt.tight_layout()
plt.show()

store_waste.to_csv(os.path.join(output_dir, "summary_pastry_waste_by_store.csv"), encoding="utf-8-sig", index=False)
prod_waste.to_csv(os.path.join(output_dir, "summary_pastry_waste_by_product.csv"), encoding="utf-8-sig", index=False)

# === 業績目標達成率比對 ===
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

output_dir = r"C:\coffee_project"
os.makedirs(output_dir, exist_ok=True)

if "df_merged" not in globals():
    df_sales = pd.read_csv(r"C:\sales receipts.csv")
    df_merged = pd.merge(
        df_sales,
        df_cust[["customer_id", "gender", "home_store", "age", "age_group", "generation"]],
        on="customer_id",
        how="left"
    )

df_work = df_merged.loc[:, ~df_merged.columns.duplicated()].copy()
store_col = "sales_outlet_id" if "sales_outlet_id" in df_work.columns else "home_store"
numeric_cols = df_work.select_dtypes(include=[np.number]).columns.tolist()
amount_col = "line_item_amount" if "line_item_amount" in df_work.columns else numeric_cols[0]

s_vec = df_work[store_col].iloc[:, 0] if isinstance(df_work[store_col], pd.DataFrame) else df_work[store_col]
a_vec = pd.to_numeric(
    df_work[amount_col].iloc[:, 0] if isinstance(df_work[amount_col], pd.DataFrame) else df_work[amount_col],
    errors="coerce"
)

store_perf = (
    pd.DataFrame({"store": s_vec, "amount": a_vec})
    .groupby("store", as_index=False)["amount"]
    .agg(
        實際銷售金額="sum",
        交易明細數="count",
        平均明細金額="mean"
    )
    .rename(columns={"store": "門市代號"})
)

# 若有正式各門市目標，可直接替換下方 sales_targets 數值
mean_rev = store_perf["實際銷售金額"].mean()
sales_targets = {
    "3": round(mean_rev * 1.02, 2),
    "5": round(mean_rev * 1.05, 2),
    "8": round(mean_rev * 1.00, 2),
}

store_perf["業績目標"] = store_perf["門市代號"].astype(str).map(
    lambda x: sales_targets.get(x, round(mean_rev, 2))
)
store_perf["目標達成率(%)"] = (
    store_perf["實際銷售金額"] / store_perf["業績目標"] * 100
).round(2)
store_perf["達成差距金額"] = (
    store_perf["實際銷售金額"] - store_perf["業績目標"]
).round(2)
store_perf["達成狀態"] = np.where(
    store_perf["目標達成率(%)"] >= 100, "已達標", "未達標"
)

target_table = store_perf[[
    "門市代號", "實際銷售金額", "業績目標", "目標達成率(%)", "達成差距金額", "達成狀態"
]].round(2)

print("=== 各門市業績目標達成率比對 ===")
print(target_table)

fig, axes = plt.subplots(1, 2, figsize=(10, 4))

x = np.arange(len(target_table))
width = 0.36
axes[0].bar(x - width / 2, target_table["實際銷售金額"], width, label="實際銷售金額", color="#4C72B0")
axes[0].bar(x + width / 2, target_table["業績目標"], width, label="業績目標", color="#A8DADC")
axes[0].set_xticks(x)
axes[0].set_xticklabels(target_table["門市代號"].astype(str))
axes[0].set_title("各門市實際銷售 vs. 業績目標")
axes[0].set_xlabel("營業門市代號")
axes[0].set_ylabel("金額")
axes[0].legend()

colors = ["#2A9D8F" if v >= 100 else "#E9C46A" for v in target_table["目標達成率(%)"]]
axes[1].bar(x, target_table["目標達成率(%)"], width=0.45, color=colors)
axes[1].axhline(100, color="#E76F51", linestyle="--", linewidth=1.2, label="100% 達標線")
axes[1].set_xticks(x)
axes[1].set_xticklabels(target_table["門市代號"].astype(str))
axes[1].set_title("各門市業績目標達成率（%）")
axes[1].set_xlabel("營業門市代號")
axes[1].set_ylabel("達成率 (%)")
axes[1].set_ylim(0, max(120, target_table["目標達成率(%)"].max() * 1.15))
axes[1].legend()

plt.tight_layout()
plt.show()

target_table.to_csv(os.path.join(output_dir, "summary_sales_target_achievement.csv"), encoding="utf-8-sig", index=False)
print("已匯出：", os.path.join(output_dir, "summary_sales_target_achievement.csv"))
