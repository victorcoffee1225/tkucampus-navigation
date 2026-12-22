
import pandas as pd

# =====================================
# 1. 讀取兩份資料
# =====================================

old_df = pd.read_csv("data/buildings.csv")

new_df = pd.read_csv("campus_buildings_v1.csv")

# 複製舊資料，避免修改原始檔
merged_df = old_df.copy()

# =====================================
# 2. 新增知識資料欄位
# =====================================

new_columns = [
    "keywords",
    "description",
    "building",
    "floor",
    "address_or_location",
    "source_url",
    "verified_date"
]

for col in new_columns:
    if col not in merged_df.columns:
        merged_df[col] = ""

# =====================================
# 3. 依照建築代號整合
# =====================================

matched_count = 0
unmatched = []

for _, new_row in new_df.iterrows():

    # 從 keywords 取得建築代號
    keyword_list = str(new_row["keywords"]).split(",")

    code = keyword_list[1].strip()

    # 找出舊資料中相同代號的建築
    mask = merged_df["building_code"].astype(str) == code

    if not mask.any():
        unmatched.append((new_row["entity_name"], code))
        continue

    index = merged_df.index[mask][0]

    # 合併搜尋關鍵字
    old_keywords = str(merged_df.loc[index, "keywords"])

    combined_keywords = []

    if old_keywords and old_keywords != "nan":
        combined_keywords.extend(old_keywords.split(","))

    combined_keywords.extend(keyword_list)

    # 去除重複關鍵字
    combined_keywords = list(dict.fromkeys(
        word.strip()
        for word in combined_keywords
        if word.strip()
    ))

    merged_df.loc[index, "keywords"] = ",".join(
        combined_keywords
    )

    # 保留舊版建築名稱與地圖資料
    merged_df.loc[index, "building"] = merged_df.loc[index, "name"]

    # 補充來源資料
    merged_df.loc[index, "source_url"] = new_row["source_url"]

    # 尚未實際核對樓層與位置，因此先留空
    merged_df.loc[index, "verified_date"] = ""

    matched_count += 1

# =====================================
# 4. 儲存整合資料
# =====================================

output_path = "data/buildings_enriched_v1.csv"

merged_df.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

# =====================================
# 5. 顯示檢查結果
# =====================================

print("========== 整合結果 ==========")

print("舊版資料筆數：", len(old_df))
print("新版資料筆數：", len(new_df))
print("成功對應筆數：", matched_count)
print("無法對應筆數：", len(unmatched))

if unmatched:
    print("\n無法對應的資料：")
    for name, code in unmatched:
        print(name, code)

print("\n整合後資料筆數：", len(merged_df))

print("\n新增搜尋關鍵字的建築：")
print(
    merged_df[
        merged_df["keywords"].astype(str).str.len() > 0
    ][["building_code", "name", "keywords"]]
    .to_string(index=False)
)

print("\n整合檔案建立成功！")
print("位置：", output_path)
