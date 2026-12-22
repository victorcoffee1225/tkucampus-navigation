
import json
from pathlib import Path

import streamlit as st
import networkx as nx
import osmnx as ox
import folium

from streamlit_folium import st_folium


# =====================================
# 1. 網頁設定
# =====================================

st.set_page_config(
    page_title="淡江大學智慧校園導航",
    page_icon="🧭",
    layout="wide"
)


# =====================================
# 2. 初始化 Session State
# =====================================

if "navigation_submitted" not in st.session_state:
    st.session_state.navigation_submitted = False

if "start_code" not in st.session_state:
    st.session_state.start_code = "U"

if "end_code" not in st.session_state:
    st.session_state.end_code = "G"


# =====================================
# 3. 頁面標題
# =====================================

st.title("🧭 淡江大學智慧校園導航")
st.caption("選擇校園建築物，規劃步行最短路徑")

st.divider()


# =====================================
# 4. 資料路徑
# =====================================

DATA_DIR = Path("data")

GRAPH_PATH = DATA_DIR / "campus_walk_network.graphml"
BUILDING_PATH = DATA_DIR / "building_entrances.json"


# =====================================
# 5. 載入道路網路
# =====================================

@st.cache_resource
def load_graph():

    return ox.load_graphml(GRAPH_PATH)


# =====================================
# 6. 載入建築物資料
# =====================================

@st.cache_data
def load_buildings():

    with open(
        BUILDING_PATH,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)


try:

    G = load_graph()
    buildings = load_buildings()

except Exception as e:

    st.error(f"資料讀取失敗：{e}")
    st.stop()


# =====================================
# 7. 整理可導航建築物
# =====================================

available_buildings = {}

for building in buildings:

    code = building["building_code"]

    if (
        building.get("status") == "connected"
        and building.get("nearest_node_id") is not None
        and building.get("latitude") is not None
        and building.get("longitude") is not None
    ):

        available_buildings[code] = building


if not available_buildings:

    st.error("目前沒有可供導航的建築物。")
    st.stop()


building_codes = list(available_buildings.keys())


# =====================================
# 8. 確認預設起點與終點有效
# =====================================

if st.session_state.start_code not in building_codes:
    st.session_state.start_code = building_codes[0]

if st.session_state.end_code not in building_codes:
    st.session_state.end_code = building_codes[-1]


# =====================================
# 9. 選擇起點與終點
# =====================================

st.subheader("📍 選擇導航地點")

with st.form("navigation_form"):

    col1, col2 = st.columns(2)

    with col1:

        start_code = st.selectbox(
            "出發地點",
            building_codes,
            index=building_codes.index(
                st.session_state.start_code
            ),
            format_func=lambda code:
                f"{available_buildings[code]['name']}（{code}）"
        )

    with col2:

        end_code = st.selectbox(
            "目的地點",
            building_codes,
            index=building_codes.index(
                st.session_state.end_code
            ),
            format_func=lambda code:
                f"{available_buildings[code]['name']}（{code}）"
        )

    submitted = st.form_submit_button(
        "🔍 開始導航",
        use_container_width=True
    )


# =====================================
# 10. 記錄使用者選擇
# =====================================

if submitted:

    if start_code == end_code:

        st.session_state.navigation_submitted = False

        st.warning("起點與終點不能相同。")

    else:

        st.session_state.start_code = start_code
        st.session_state.end_code = end_code

        st.session_state.navigation_submitted = True


# =====================================
# 11. 計算最短路徑
# =====================================

if st.session_state.navigation_submitted:

    start_code = st.session_state.start_code
    end_code = st.session_state.end_code

    start = available_buildings[start_code]
    end = available_buildings[end_code]

    start_node = int(start["nearest_node_id"])
    end_node = int(end["nearest_node_id"])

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

    except (nx.NetworkXNoPath, nx.NodeNotFound):

        st.error("目前找不到可行路線，請嘗試其他地點。")
        st.stop()

    except Exception as e:

        st.error(f"路線計算發生錯誤：{e}")
        st.stop()


    # =================================
    # 12. 計算步行時間
    # =================================

    walking_speed = 1.2

    walking_minutes = distance / walking_speed / 60


    # =================================
    # 13. 顯示導航資訊
    # =================================

    st.divider()

    st.subheader("🚶 導航結果")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "最短道路距離",
        f"{distance:.2f} 公尺"
    )

    col2.metric(
        "預估步行時間",
        f"{walking_minutes:.1f} 分鐘"
    )

    col3.metric(
        "經過道路節點",
        f"{len(route)} 個"
    )

    st.write(
        f"**{start['name']}** → **{end['name']}**"
    )

    st.caption(
        "步行時間以每秒 1.2 公尺估算，"
        "實際時間會受到路況、坡度及行走速度影響。"
    )


    # =================================
    # 14. 建立導航地圖
    # =================================

    route_nodes = [
        G.nodes[node]
        for node in route
    ]

    center_lat = sum(
        float(node["y"])
        for node in route_nodes
    ) / len(route_nodes)

    center_lon = sum(
        float(node["x"])
        for node in route_nodes
    ) / len(route_nodes)

    route_map = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=17,
        tiles="OpenStreetMap"
    )


    # 起點標記

    folium.Marker(
        location=[
            start["latitude"],
            start["longitude"]
        ],
        popup=f"起點：{start['name']}",
        tooltip="出發地點",
        icon=folium.Icon(
            color="green",
            icon="play"
        )
    ).add_to(route_map)


    # 終點標記

    folium.Marker(
        location=[
            end["latitude"],
            end["longitude"]
        ],
        popup=f"終點：{end['name']}",
        tooltip="目的地點",
        icon=folium.Icon(
            color="red",
            icon="flag"
        )
    ).add_to(route_map)


    # 道路路線

    route_coordinates = [
        [
            float(G.nodes[node]["y"]),
            float(G.nodes[node]["x"])
        ]
        for node in route
    ]

    folium.PolyLine(
        route_coordinates,
        color="blue",
        weight=6,
        opacity=0.8,
        tooltip=f"最短路徑：{distance:.2f} 公尺"
    ).add_to(route_map)


    # 自動調整地圖範圍

    route_map.fit_bounds(route_coordinates)


    # =================================
    # 15. 顯示地圖
    # =================================

    st.divider()

    st.subheader("🗺️ 校園步行路線")

    st_folium(
        route_map,
        width=None,
        height=600,
        key=f"navigation_{start_code}_{end_code}",
        returned_objects=[]
    )


# =====================================
# 16. 側邊欄
# =====================================

with st.sidebar:

    st.header("🏫 校園導航系統")

    st.metric(
        "可導航建築物",
        f"{len(available_buildings)} 棟"
    )

    st.divider()

    st.subheader("使用技術")

    st.write("📍 OpenStreetMap")
    st.write("🗺️ Folium")
    st.write("🧮 NetworkX")
    st.write("🚶 Dijkstra 演算法")

    st.divider()

    st.caption(
        "淡江大學 AI 智慧校園導覽系統"
    )
