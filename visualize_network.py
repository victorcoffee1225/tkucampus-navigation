
import osmnx as ox
import folium

# 1. 讀取剛才下載的道路網路
G = ox.io.load_graphml(
    "data/campus_walk_network.graphml"
)

# 2. 轉換成節點與道路資料
nodes, edges = ox.convert.graph_to_gdfs(G)

# 3. 計算地圖中心
center_lat = nodes["y"].mean()
center_lon = nodes["x"].mean()

# 4. 建立地圖
campus_map = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=17,
    tiles="OpenStreetMap"
)

# 5. 將道路畫在地圖上
for _, edge in edges.iterrows():

    geometry = edge.geometry

    if geometry is None:
        continue

    # 一般道路線段
    if geometry.geom_type == "LineString":
        coordinates = [
            (lat, lon)
            for lon, lat in geometry.coords
        ]

        folium.PolyLine(
            coordinates,
            color="blue",
            weight=3,
            opacity=0.7
        ).add_to(campus_map)

    # 多線段道路
    elif geometry.geom_type == "MultiLineString":
        for line in geometry.geoms:

            coordinates = [
                (lat, lon)
                for lon, lat in line.coords
            ]

            folium.PolyLine(
                coordinates,
                color="blue",
                weight=3,
                opacity=0.7
            ).add_to(campus_map)

# 6. 儲存地圖
campus_map.save("data/campus_road_map.html")

print("道路地圖建立完成！")
print("請開啟 data/campus_road_map.html")


# 7. 檢查道路網路
import networkx as nx

print("\n===== 道路網路檢查 =====")

print("節點數量：", len(nodes))
print("道路連線數量：", len(edges))

# 檢查道路網路有幾個連通區域
components = list(nx.weakly_connected_components(G))

print("連通區域數量：", len(components))

# 最大連通區域
largest = max(components, key=len)

print("最大連通區域節點數：", len(largest))
print("最大連通區域比例：",
      round(len(largest) / len(nodes) * 100, 2), "%")

print("========================")
