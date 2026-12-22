
import os
import json
import osmnx as ox
import networkx as nx
import pandas as pd
import folium

# =========================
# 1. 讀取資料
# =========================

GRAPH_PATH = "data/campus_walk_network.graphml"
BUILDING_PATH = "data/building_entrances.json"

print("正在讀取道路網路...")

G = ox.load_graphml(GRAPH_PATH)

with open(BUILDING_PATH, "r", encoding="utf-8") as f:
    buildings = json.load(f)

# =========================
# 2. 顯示可選擇的建築物
# =========================

print("\n========== 校園建築物 ==========")

available_buildings = {}

for building in buildings:
    code = building["building_code"]
    name = building["name"]

    node = building.get("nearest_node_id")
    status = building.get("status")

    if node is not None and status == "connected":
        available_buildings[code] = building
        print(f"{code}：{name}")

print("================================")

# =========================
# 3. 使用者選擇起點和終點
# =========================

start_code = input("\n請輸入起點代碼：").strip().upper()
end_code = input("請輸入終點代碼：").strip().upper()

if start_code not in available_buildings:
    print("起點代碼不存在，或該建築物尚未連接道路。")
    raise SystemExit

if end_code not in available_buildings:
    print("終點代碼不存在，或該建築物尚未連接道路。")
    raise SystemExit

start = available_buildings[start_code]
end = available_buildings[end_code]

start_node = int(start["nearest_node_id"])
end_node = int(end["nearest_node_id"])

# =========================
# 4. Dijkstra 最短路徑
# =========================

print("\n正在計算最短路徑...")

try:
    route = nx.shortest_path(
        G,
        source=start_node,
        target=end_node,
        weight="length",
        method="dijkstra"
    )

    distance = nx.shortest_path_length(
        G,
        source=start_node,
        target=end_node,
        weight="length",
        method="dijkstra"
    )

except nx.NetworkXNoPath:
    print("找不到可行路線。")
    raise SystemExit

# =========================
# 5. 顯示導航結果
# =========================

print("\n========== 導航結果 ==========")
print(f"起點：{start['name']}")
print(f"終點：{end['name']}")
print(f"道路節點數：{len(route)}")
print(f"最短道路距離：{distance:.2f} 公尺")

# 以 1.2 m/s 作為假設步行速度
walking_speed = 1.2
walking_minutes = distance / walking_speed / 60

print(f"預估步行時間：約 {walking_minutes:.1f} 分鐘")
print("==============================")

# =========================
# 6. 建立路線地圖
# =========================

route_nodes = [G.nodes[node] for node in route]

center_lat = sum(float(n["y"]) for n in route_nodes) / len(route_nodes)
center_lon = sum(float(n["x"]) for n in route_nodes) / len(route_nodes)

m = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=17
)

# 起點
folium.Marker(
    [start["latitude"], start["longitude"]],
    popup=f"起點：{start['name']}",
    tooltip="起點",
    icon=folium.Icon(color="green")
).add_to(m)

# 終點
folium.Marker(
    [end["latitude"], end["longitude"]],
    popup=f"終點：{end['name']}",
    tooltip="終點",
    icon=folium.Icon(color="red")
).add_to(m)

# 道路路線
route_coordinates = [
    [float(G.nodes[node]["y"]), float(G.nodes[node]["x"])]
    for node in route
]

folium.PolyLine(
    route_coordinates,
    color="blue",
    weight=6,
    opacity=0.8,
    tooltip=f"最短路徑：{distance:.2f} 公尺"
).add_to(m)

# 自動調整地圖範圍
m.fit_bounds(route_coordinates)

# 儲存地圖
os.makedirs("data", exist_ok=True)

output_path = "data/shortest_path_map_v2.html"
m.save(output_path)

print(f"\n地圖已儲存：{output_path}")
