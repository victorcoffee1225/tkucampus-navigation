
import sqlite3
import pandas as pd
import os
import csv

# CSV 檔案位置
csv_path = "data/buildings_enriched_v1.csv"

# 資料庫儲存位置
os.makedirs("database", exist_ok=True)
db_path = "database/campus_knowledge_v1.db"

# 正確的 13 個欄位
columns = [
    "building_code",
    "name",
    "category",
    "latitude",
    "longitude",
    "coordinate_source_status",
    "keywords",
    "description",
    "building",
    "floor",
    "address_or_location",
    "source_url",
    "verified_date"
]

# 讀取並修正 CSV 欄位
rows = []

with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
    reader = csv.reader(f)

    for row in reader:
        # 跳過空白行
        if not row:
            continue

        # 跳過標題列
        if row[0] == "building_code":
            continue

        # 多出的尾端空欄位只在超出 13 欄時移除
        if len(row) > 13:
            extra = len(row) - 13

            # 只有多出的欄位全部為空，才安全移除
            if all(value == "" for value in row[-extra:]):
                row = row[:-extra]
            else:
                raise ValueError(f"發現非空白的多餘欄位：{row}")

        # 檢查欄位數量
        if len(row) != 13:
            raise ValueError(
                f"資料欄位錯誤：{row[1]}，目前有 {len(row)} 欄"
            )

        rows.append(row)

# 建立 DataFrame
df = pd.DataFrame(rows, columns=columns)

# 將空白座標轉成 None
for col in ["latitude", "longitude"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 建立 SQLite 資料庫
conn = sqlite3.connect(db_path)

df.to_sql("buildings", conn, if_exists="replace", index=False)

# 檢查資料
cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM buildings")
count = cursor.fetchone()[0]

cursor.execute("""
    SELECT building_code, name, latitude, longitude
    FROM buildings
    LIMIT 5
""")

print("資料庫建立成功！")
print("建築資料筆數：", count)
print("\n前五筆資料：")

for row in cursor.fetchall():
    print(row)

conn.close()
