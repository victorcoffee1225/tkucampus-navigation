
import osmnx as ox
import networkx as nx
import pandas as pd
import os

# 1. 設定資料夾
os.makedirs("data", exist_ok=True)

# 2. 設定淡江大學校園範圍
north = 25.1770
south = 25.1730
east = 121.4550
west = 121.4460

# 3. 從 OpenStreetMap 取得步行道路網路
print("正在取得淡江大學周邊道路資料...")

G = ox.graph.graph_from_bbox(
    bbox=(west, south, east, north),
    network_type="walk",
    simplify=True
)

# 4. 將道路圖形儲存
ox.io.save_graphml(G, "data/campus_walk_network.graphml")

# 5. 匯出節點資料
nodes, edges = ox.convert.graph_to_gdfs(G)

nodes.reset_index().to_csv(
    "data/nodes.csv",
    index=False,
    encoding="utf-8-sig"
)

# 6. 匯出道路連線資料
edges.reset_index().to_csv(
    "data/edges.csv",
    index=False,
    encoding="utf-8-sig"
)

print("道路資料取得完成！")
print("節點數量：", len(nodes))
print("道路連線數量：", len(edges))
print("資料已儲存至 data 資料夾")
