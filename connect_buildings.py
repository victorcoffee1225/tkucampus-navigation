
import os
import json
import pandas as pd
import osmnx as ox

# =====================================
# 1. 設定資料路徑
# =====================================

CSV_PATH = "data/building_enriched_v1_fixed.csv"
GRAPH_PATH = "data/campus_walk_network.graphml"

OUTPUT_JSON = "data/building_entrances.json"
OUTPUT_CSV = "data/building_entrances.csv"


# =====================================
# 2. 讀取建築物資料
# =====================================

print("正在讀取建築物資料...")

buildings = pd.read_csv(CSV_PATH)

# 確保座標欄位可以轉換成數字
buildings["latitude"] = pd.to_numeric(
    buildings["latitude"], errors="coerce"
)

buildings["longitude"] = pd.to_numeric(
    buildings["longitude"], errors="coerce"
)

print("建築物總數：", len(buildings))


# =====================================
# 3. 讀取道路網路
# =====================================

print("正在讀取道路網路...")

G = ox.io.load_graphml(GRAPH_PATH)

print("道路節點數量：", len(G.nodes))


# =====================================
# 4. 尋找最近的道路節點
# =====================================

results = []

print("\n開始連接建築物與道路節點...\n")

for _, building in buildings.iterrows():

    code = building["building_code"]
    name = building["name"]

    lat = building["latitude"]
    lon = building["longitude"]

    # 建築物沒有座標
    if pd.isna(lat) or pd.isna(lon):

        results.append({
            "building_code": code,
            "name": name,
            "latitude": None,
            "longitude": None,
            "nearest_node_id": None,
            "node_latitude": None,
            "node_longitude": None,
            "distance_m": None,
            "status": "missing_coordinates"
        })

        print(f"{code} {name}：缺少座標")
        continue

    # 尋找最近的道路節點
    nearest_node = ox.distance.nearest_nodes(
        G,
        X=float(lon),
        Y=float(lat)
    )

    # 取得道路節點座標
    node_lat = G.nodes[nearest_node]["y"]
    node_lon = G.nodes[nearest_node]["x"]

    # 計算建築物座標到道路節點的直線距離
    distance = ox.distance.great_circle(
        float(lat),
        float(lon),
        float(node_lat),
        float(node_lon)
    )

    results.append({
        "building_code": code,
        "name": name,
        "latitude": float(lat),
        "longitude": float(lon),
        "nearest_node_id": int(nearest_node),
        "node_latitude": float(node_lat),
        "node_longitude": float(node_lon),
        "distance_m": round(float(distance), 2),
        "status": "connected"
    })

    print(
        f"{code} {name}："
        f"節點 {nearest_node}，"
        f"距離 {distance:.2f} 公尺"
    )


# =====================================
# 5. 輸出 JSON 與 CSV
# =====================================

os.makedirs("data", exist_ok=True)

# 輸出 JSON
with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
    json.dump(
        results,
        f,
        ensure_ascii=False,
        indent=4
    )

# 輸出 CSV
result_df = pd.DataFrame(results)

result_df.to_csv(
    OUTPUT_CSV,
    index=False,
    encoding="utf-8-sig"
)


# =====================================
# 6. 顯示統計結果
# =====================================

connected = result_df[
    result_df["status"] == "connected"
]

missing = result_df[
    result_df["status"] == "missing_coordinates"
]

print("\n========== 建築物連接結果 ==========")

print("建築物總數：", len(result_df))
print("成功連接數：", len(connected))
print("缺少座標數：", len(missing))

if len(connected) > 0:
    print(
        "平均直線距離：",
        round(connected["distance_m"].mean(), 2),
        "公尺"
    )

    print(
        "最遠直線距離：",
        round(connected["distance_m"].max(), 2),
        "公尺"
    )

print("JSON 已儲存：", OUTPUT_JSON)
print("CSV 已儲存：", OUTPUT_CSV)

print("====================================")
