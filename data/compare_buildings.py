
import pandas as pd

# 讀取兩份資料
old_df = pd.read_csv("data/buildings.csv")
new_df = pd.read_csv("campus_buildings_v1.csv")

print("=" * 60)
print("一、舊版建築資料（41筆）")
print("=" * 60)

print(
    old_df[
        ["building_code", "name", "category",
         "latitude", "longitude"]
    ].to_string(index=False)
)

print("\n舊版資料總筆數：", len(old_df))

print("\n" + "=" * 60)
print("二、新版建築資料（10筆）")
print("=" * 60)

print(
    new_df[
        ["entity_name", "keywords", "building"]
    ].to_string(index=False)
)

print("\n新版資料總筆數：", len(new_df))

# =====================================
# 三、比對兩份資料的建築名稱
# =====================================

old_names = set(old_df["name"].astype(str).str.strip())
new_names = set(new_df["entity_name"].astype(str).str.strip())

same_names = old_names & new_names

print("\n" + "=" * 60)
print("三、兩份資料完全相同的建築名稱")
print("=" * 60)

for name in sorted(same_names):
    print(name)

print("重複建築名稱數：", len(same_names))

# =====================================
# 四、檢查新版資料的代號
# =====================================

print("\n" + "=" * 60)
print("四、新版資料中的建築代號")
print("=" * 60)

for _, row in new_df.iterrows():

    name = row["entity_name"]
    keywords = str(row["keywords"]).split(",")

    code = keywords[1] if len(keywords) > 1 else ""

    print(f"{name}：{code}")

print("\n比對完成！")
