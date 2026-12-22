
import sqlite3
import pandas as pd
from pathlib import Path

# =====================================
# 1. 設定檔案路徑
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_PATH = BASE_DIR / "data" / "buildings_enriched_v1.csv"

DB_DIR = BASE_DIR / "database"
DB_DIR.mkdir(exist_ok=True)

DB_PATH = DB_DIR / "campus_knowledge_v1.db"

# =====================================
# 2. 讀取 CSV
# =====================================

df = pd.read_csv(CSV_PATH)

print("CSV 資料筆數：", len(df))

# =====================================
# 3. 建立 SQLite 連線
# =====================================

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# =====================================
# 4. 建立建築資料表
# =====================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS buildings (

    building_code TEXT PRIMARY KEY,

    name TEXT NOT NULL,

    category TEXT,

    latitude REAL,

    longitude REAL,

    coordinate_source_status TEXT,

    keywords TEXT,

    description TEXT,

    building TEXT,

    floor TEXT,

    address_or_location TEXT,

    source_url TEXT,

    verified_date TEXT

)
""")

# =====================================
# 5. 將 CSV 資料匯入 SQLite
# =====================================

sql = """
INSERT OR REPLACE INTO buildings (
    building_code,
    name,
    category,
    latitude,
    longitude,
    coordinate_source_status,
    keywords,
    description,
    building,
    floor,
    address_or_location,
    source_url,
    verified_date
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""

for _, row in df.iterrows():

    values = []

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

    for col in columns:

        value = row[col]

        # 將 pandas 的空值轉成 SQLite 的 NULL
        if pd.isna(value):
            value = None

        values.append(value)

    cursor.execute(sql, values)

# =====================================
# 6. 儲存資料
# =====================================

conn.commit()

# =====================================
# 7. 檢查匯入結果
# =====================================

cursor.execute("SELECT COUNT(*) FROM buildings")

count = cursor.fetchone()[0]

print("\n========== SQLite 匯入結果 ==========")
print("資料庫位置：", DB_PATH)
print("成功匯入資料筆數：", count)

print("\n前五筆資料：")

cursor.execute("""
SELECT building_code, name, category
FROM buildings
LIMIT 5
""")

for row in cursor.fetchall():
    print(row)

# 檢查座標完整度
cursor.execute("""
SELECT COUNT(*)
FROM buildings
WHERE latitude IS NOT NULL
AND longitude IS NOT NULL
""")

coordinate_count = cursor.fetchone()[0]

print("\n具有完整座標的建築：", coordinate_count)

# 關閉連線
conn.close()

print("\nSQLite 建築知識資料庫建立完成！")
