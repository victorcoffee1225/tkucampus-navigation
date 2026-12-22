
from pathlib import Path
import json
import re
import sqlite3

import joblib
import pandas as pd
import streamlit as st
import folium
import networkx as nx
import osmnx as ox
from streamlit_folium import st_folium
from search_buildings import search_building

# ==================================================
# 1. 基本設定
# ==================================================

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DB_PATH = ROOT / "database" / "campus_knowledge_v1.db"
MODEL_PATH = ROOT / "models" / "intent_model_v4.joblib"

st.set_page_config(
    page_title="TKU 智慧校園",
    page_icon="🧭",
    layout="wide"
)


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;600;700;800&family=Shippori+Mincho:wght@500;600;700;800&display=swap');

/* ==================================================
   🎨 想換顏色，只要改這一區的色碼就好
   ================================================== */
:root {
    --blue-dark:  #1f4a5c;   /* 最深：標題、深色區塊 */
    --blue-deep:  #2c6477;   /* 深：按鈕、重點文字 */
    --blue-main:  #5f98a6;   /* 主色 */
    --blue-soft:  #9ccad1;   /* 淺主色 */
    --blue-light: #c9e2e6;   /* 淡色 */
    --blue-pale:  #eaf4f5;   /* 最淡：底色 */
    --accent:     #f2b66d;   /* 點綴色（金橘）*/
    --accent-2:   #e98f7a;   /* 點綴色 2（珊瑚）*/
    --paper:      #f7fbfa;
    --text:       #3b545c;
    --text-soft:  #6f868c;

    --radius:     20px;
    --shadow-sm:  0 4px 14px rgba(31,74,92,.07);
    --shadow-md:  0 14px 36px rgba(31,74,92,.12);
    --shadow-lg:  0 26px 60px rgba(31,74,92,.20);
}

/* ---------- 基礎 ---------- */
html, body, [class*="css"] {
    font-family: 'Noto Sans TC', sans-serif;
    color: var(--text);
}

.stApp {
    background:
        radial-gradient(900px 500px at 8% -5%,  rgba(156,202,209,.55), transparent 60%),
        radial-gradient(800px 520px at 100% 0%, rgba(242,182,109,.20), transparent 60%),
        radial-gradient(700px 600px at 90% 100%, rgba(95,152,166,.22), transparent 60%),
        linear-gradient(180deg, #f8fbfa, #eaf3f4);
    background-attachment: fixed;
}

header[data-testid="stHeader"] {
    background: transparent;
}

#MainMenu, footer {
    visibility: hidden;
}

.block-container {
    padding-top: 2.4rem;
    padding-bottom: 3rem;
    max-width: 1440px;
    animation: fadeUp .7s ease both;
}

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(18px); }
    to   { opacity: 1; transform: translateY(0); }
}

@keyframes floaty {
    0%, 100% { transform: translateY(0) scale(1); }
    50%      { transform: translateY(-16px) scale(1.04); }
}

@keyframes shine {
    0%   { background-position: 0% 50%; }
    100% { background-position: 200% 50%; }
}

/* 捲軸 */
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-thumb {
    background: var(--blue-soft);
    border-radius: 10px;
}
::-webkit-scrollbar-thumb:hover { background: var(--blue-main); }
::-webkit-scrollbar-track { background: transparent; }

::selection {
    background: var(--accent);
    color: var(--blue-dark);
}

/* ---------- 側邊欄 ---------- */
section[data-testid="stSidebar"] {
    background:
        radial-gradient(400px 300px at 0% 0%, rgba(255,255,255,.7), transparent 70%),
        linear-gradient(180deg, #dcecee, #cfe4e8);
    border-right: 1px solid rgba(255,255,255,.7);
    box-shadow: 8px 0 30px rgba(31,74,92,.08);
}

section[data-testid="stSidebar"] h2 {
    color: var(--blue-dark);
    font-family: 'Shippori Mincho', serif;
    font-weight: 800;
    letter-spacing: 3px;
}

section[data-testid="stSidebar"] label {
    color: var(--blue-dark);
}

/* 選單變成膠囊按鈕 */
section[data-testid="stSidebar"] [role="radiogroup"] {
    gap: .45rem;
}

section[data-testid="stSidebar"] [role="radiogroup"] label {
    background: rgba(255,255,255,.55);
    border: 1px solid rgba(255,255,255,.8);
    border-radius: 14px;
    padding: .7rem 1rem;
    width: 100%;
    cursor: pointer;
    transition: all .25s ease;
}

section[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {
    display: none;
}

section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(255,255,255,.95);
    transform: translateX(6px);
    box-shadow: var(--shadow-sm);
}

section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(120deg, var(--blue-dark), var(--blue-main));
    border-color: transparent;
    box-shadow: 0 10px 24px rgba(31,74,92,.28);
    transform: translateX(6px);
}

section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p,
section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) div {
    color: #fff !important;
    font-weight: 700;
}

/* ---------- 首頁主視覺 ---------- */
.hero {
    position: relative;
    overflow: hidden;
    padding: 3.6rem 3.2rem;
    border-radius: 30px;
    background:
        radial-gradient(rgba(255,255,255,.16) 1.5px, transparent 1.5px) 0 0 / 26px 26px,
        linear-gradient(120deg, var(--blue-dark) 0%, var(--blue-main) 62%, var(--blue-soft) 100%);
    color: white;
    margin-bottom: 2.2rem;
    box-shadow: var(--shadow-lg);
    border: 1px solid rgba(255,255,255,.25);
}

.hero::before {
    content: "";
    position: absolute;
    right: -90px;
    top: -110px;
    width: 380px;
    height: 380px;
    border-radius: 50%;
    background: radial-gradient(circle at 30% 30%, rgba(255,255,255,.55), rgba(255,255,255,.06) 65%);
    animation: floaty 9s ease-in-out infinite;
}

.hero::after {
    content: "";
    position: absolute;
    right: 160px;
    bottom: -120px;
    width: 260px;
    height: 260px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, rgba(242,182,109,.85), rgba(233,143,122,.15) 70%);
    filter: blur(2px);
    animation: floaty 12s ease-in-out infinite reverse;
}

.hero > * {
    position: relative;
    z-index: 2;
}

.hero h1 {
    font-family: 'Shippori Mincho', serif;
    font-size: 3.1rem;
    font-weight: 800;
    letter-spacing: 5px;
    line-height: 1.25;
    margin: .6rem 0 1rem;
    background: linear-gradient(90deg, #ffffff, #fff1d9, #ffffff);
    background-size: 200% auto;
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: shine 6s linear infinite;
}

.hero p {
    color: #eef8f8;
    line-height: 2.1;
    font-size: 1.08rem;
    max-width: 640px;
}

.hero small {
    display: inline-block;
    letter-spacing: 4px;
    font-weight: 600;
    color: #fff;
    padding: .35rem 1rem;
    border-radius: 999px;
    background: rgba(255,255,255,.16);
    border: 1px solid rgba(255,255,255,.35);
    backdrop-filter: blur(6px);
}

/* ---------- 標題 ---------- */
h1, h2, h3, h4 {
    color: var(--blue-dark);
}

h1, h2, h3 {
    font-family: 'Shippori Mincho', serif;
    font-weight: 800;
}

h2 {
    position: relative;
    padding-bottom: .5rem;
}

h2::after {
    content: "";
    display: block;
    width: 64px;
    height: 4px;
    margin-top: .5rem;
    border-radius: 4px;
    background: linear-gradient(90deg, var(--accent), var(--accent-2));
}

/* ---------- 功能卡片 ---------- */
.panel {
    position: relative;
    overflow: hidden;
    padding: 1.8rem 1.6rem;
    border: 1px solid rgba(255,255,255,.9);
    border-radius: var(--radius);
    background: rgba(255,255,255,.72);
    backdrop-filter: blur(14px);
    box-shadow: var(--shadow-sm);
    min-height: 165px;
    transition: transform .35s ease, box-shadow .35s ease;
}

.panel::before {
    content: "";
    position: absolute;
    left: 0; top: 0;
    width: 100%; height: 5px;
    background: linear-gradient(90deg, var(--blue-main), var(--accent));
    transform: scaleX(.25);
    transform-origin: left;
    transition: transform .45s ease;
}

.panel::after {
    content: "";
    position: absolute;
    right: -50px; bottom: -50px;
    width: 140px; height: 140px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(156,202,209,.45), transparent 70%);
}

.panel:hover {
    transform: translateY(-8px);
    box-shadow: var(--shadow-md);
}

.panel:hover::before {
    transform: scaleX(1);
}

.panel h3 {
    color: var(--blue-deep);
}

.panel p {
    color: var(--text-soft);
    line-height: 1.9;
}

/* ---------- 數據卡片 ---------- */
[data-testid="stMetric"] {
    position: relative;
    overflow: hidden;
    background: rgba(255,255,255,.85);
    border: 1px solid rgba(255,255,255,.95);
    border-radius: var(--radius);
    padding: 1.3rem 1.4rem;
    box-shadow: var(--shadow-sm);
    transition: transform .3s ease, box-shadow .3s ease;
}

[data-testid="stMetric"]::before {
    content: "";
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 6px;
    background: linear-gradient(180deg, var(--accent), var(--blue-main));
}

[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    box-shadow: var(--shadow-md);
}

[data-testid="stMetricLabel"] {
    color: var(--text-soft);
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: var(--blue-deep);
    font-family: 'Shippori Mincho', serif;
    font-weight: 800;
}

/* ---------- 按鈕 ---------- */
.stButton > button,
.stLinkButton > a,
[data-testid="stDownloadButton"] button,
[data-testid="stFormSubmitButton"] button {
    border-radius: 14px;
    border: 1px solid var(--blue-soft);
    background: rgba(255,255,255,.85);
    color: var(--blue-dark);
    font-weight: 700;
    letter-spacing: 1px;
    padding: .55rem 1.2rem;
    transition: all .25s ease;
    box-shadow: var(--shadow-sm);
}

.stButton > button:hover,
.stLinkButton > a:hover,
[data-testid="stDownloadButton"] button:hover {
    background: var(--blue-pale);
    border-color: var(--blue-main);
    color: var(--blue-dark);
    transform: translateY(-3px);
    box-shadow: var(--shadow-md);
}

.stButton > button:active,
[data-testid="stFormSubmitButton"] button:active {
    transform: translateY(0);
}

/* 主要按鈕 */
.stButton > button[kind="primary"],
[data-testid="stFormSubmitButton"] button[kind="primary"],
[data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-primaryFormSubmit"] {
    background: linear-gradient(120deg, var(--blue-dark), var(--blue-main));
    color: white;
    border: none;
    box-shadow: 0 10px 24px rgba(31,74,92,.28);
}

.stButton > button[kind="primary"]:hover,
[data-testid="stFormSubmitButton"] button[kind="primary"]:hover,
[data-testid="stBaseButton-primary"]:hover,
[data-testid="stBaseButton-primaryFormSubmit"]:hover {
    background: linear-gradient(120deg, var(--blue-deep), var(--accent));
    color: white;
    box-shadow: 0 14px 30px rgba(31,74,92,.35);
}

/* ---------- 搜尋框與選單 ---------- */
.stTextInput input,
.stSelectbox [data-baseweb="select"] > div,
.stChatInput textarea {
    border-radius: 14px;
    border: 1px solid var(--blue-light);
    background: rgba(255,255,255,.95);
    box-shadow: var(--shadow-sm);
    transition: all .25s ease;
}

.stTextInput input:focus,
.stChatInput textarea:focus {
    border-color: var(--blue-main);
    box-shadow: 0 0 0 4px rgba(95,152,166,.20);
}

[data-testid="stChatInput"] {
    border-radius: 18px;
    border: 1px solid var(--blue-light);
    box-shadow: var(--shadow-md);
    background: rgba(255,255,255,.95);
}

[data-testid="stForm"] {
    border: 1px solid rgba(255,255,255,.95);
    border-radius: var(--radius);
    background: rgba(255,255,255,.65);
    backdrop-filter: blur(12px);
    box-shadow: var(--shadow-sm);
    padding: 1.4rem;
}

/* ---------- AI 對話 ---------- */
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,.82);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255,255,255,.95);
    border-radius: 22px;
    padding: 1.2rem 1.3rem;
    margin-bottom: 1rem;
    box-shadow: var(--shadow-sm);
    animation: fadeUp .5s ease both;
}

/* ---------- 提示框 ---------- */
.stAlert {
    border-radius: 16px;
    border: 1px solid rgba(255,255,255,.9);
    box-shadow: var(--shadow-sm);
}

/* ---------- 表格 ---------- */
[data-testid="stDataFrame"] {
    border: 1px solid var(--blue-light);
    border-radius: 16px;
    overflow: hidden;
    box-shadow: var(--shadow-sm);
}

/* ---------- 地圖 ---------- */
iframe {
    border-radius: 20px;
    box-shadow: var(--shadow-md);
    border: 4px solid rgba(255,255,255,.9);
}

/* ---------- 分隔線 ---------- */
hr {
    border: none;
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--blue-soft), var(--accent), transparent);
    opacity: .7;
}

/* ---------- 說明文字 ---------- */
[data-testid="stCaptionContainer"] {
    color: var(--text-soft);
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 2. 載入資料
# ==================================================

@st.cache_data
def get_buildings():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"找不到 SQLite 資料庫：{DB_PATH}"
        )

    conn = sqlite3.connect(DB_PATH)

    try:
        df = pd.read_sql_query(
            """
            SELECT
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
                source_url
            FROM buildings
            """,
            conn
        )
    finally:
        conn.close()

    df["latitude"] = pd.to_numeric(
        df["latitude"], errors="coerce"
    )

    df["longitude"] = pd.to_numeric(
        df["longitude"], errors="coerce"
    )

    return df


@st.cache_data
def get_faq():

    faq_path = DATA / "faqs.json"

    if not faq_path.exists():
        return []

    return json.loads(
        faq_path.read_text(encoding="utf-8")
    )


@st.cache_resource
def get_model():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"找不到 AI 模型：{MODEL_PATH}"
        )

    return joblib.load(MODEL_PATH)


buildings = get_buildings()
faqs = get_faq()
model = get_model()

located = buildings.dropna(
    subset=["latitude", "longitude"]
)


# ==================================================
# 3. 建築資料搜尋
# ==================================================

def normalize_text(text):

    text = str(text).strip().lower()

    text = text.replace("臺", "台")
    text = text.replace(" ", "")
    text = text.replace("　", "")

    return text


def get_building_candidates(item):

    candidates = []

    # 建築名稱
    name = item.get("name")

    if pd.notna(name):
        candidates.append(str(name))

    # 建築代號
    code = item.get("building_code")

    if pd.notna(code):
        candidates.append(str(code))

    # 關鍵字
    keywords = item.get("keywords")

    if pd.notna(keywords):

        candidates.extend(
            str(keywords).split(",")
        )

    # 去除空白與重複關鍵字
    cleaned = []

    for word in candidates:

        word = normalize_text(word)

        if word and word != "nan" and word not in cleaned:
            cleaned.append(word)

    return cleaned


def search_building(question, buildings):

    question = normalize_text(question)

    results = []

    for _, item in buildings.iterrows():

        candidates = get_building_candidates(item)

        matched_words = []

        for word in candidates:

            if not word:
                continue

            # 短建築代號需要避免誤匹配
            if (
                len(word) <= 2
                and word.isascii()
                and word.isalnum()
            ):

                pattern = (
                    r"(?<![a-zA-Z0-9])"
                    + re.escape(word)
                    + r"(?![a-zA-Z0-9])"
                )

                if re.search(pattern, question):
                    matched_words.append(word)

            elif word in question:

                matched_words.append(word)

        if matched_words:

            # 最長匹配優先
            score = max(
                len(word)
                for word in matched_words
            )

            results.append({
                "item": item,
                "score": score
            })

    # 分數高的建築排在前面
    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return [
        result["item"]
        for result in results
    ]


def find_building_in_text(text):

    results = search_building(text)

    if results:
        return results[0]

    return None


# ==================================================
# 4. 導航起點與目的地辨識
# ==================================================

def find_building_mentions(question):

    text = normalize_text(question)

    mentions = []

    for _, item in buildings.iterrows():

        candidates = get_building_candidates(item)

        for word in candidates:

            if not word:
                continue

            if (
                len(word) <= 2
                and word.isascii()
                and word.isalnum()
            ):

                pattern = (
                    r"(?<![a-zA-Z0-9])"
                    + re.escape(word)
                    + r"(?![a-zA-Z0-9])"
                )

                matches = list(
                    re.finditer(pattern, text)
                )

            else:

                matches = list(
                    re.finditer(
                        re.escape(word),
                        text
                    )
                )

            for match in matches:

                mentions.append({
                    "start": match.start(),
                    "end": match.end(),
                    "item": item,
                    "word": word
                })

    # 先處理位置靠前、名稱較長的匹配
    mentions.sort(
        key=lambda x: (
            x["start"],
            -(x["end"] - x["start"])
        )
    )

    # 去除重疊的匹配，避免短關鍵字搶走長名稱
    filtered = []

    for mention in mentions:

        overlap = False

        for existing in filtered:

            if (
                mention["start"] < existing["end"]
                and mention["end"] > existing["start"]
            ):
                overlap = True
                break

        if not overlap:
            filtered.append(mention)

    return filtered


def get_navigation_locations(question):

    text = normalize_text(question)
    mentions = find_building_mentions(text)

    if not mentions:
        return None, None

    # 尋找兩個建築物之間的導航連接詞，支援「到、去、前往」等說法
    for i in range(len(mentions) - 1):
        first = mentions[i]
        second = mentions[i + 1]
        between = text[first["end"]:second["start"]]

        if re.search(r"到|至|往|前往|去", between):
            return first["item"], second["item"]

    # 只有一個地點時，視為目的地
    if len(mentions) == 1:
        return None, mentions[0]["item"]

    # 多個地點但沒有明確連接詞，取最後一個作為目的地
    return None, mentions[-1]["item"]


def has_navigation_language(question):

    navigation_words = [
        "怎麼走",
        "如何走",
        "怎麼去",
        "如何去",
        "怎麼到",
        "如何到",
        "如何前往",
        "怎麼前往",
        "步行路線",
        "行走路徑",
        "導航",
        "路線",
        "帶我去",
        "前往",
        "要去",
        "去"
    ]

    text = normalize_text(question)

    return any(
        normalize_text(word) in text
        for word in navigation_words
    )


# ==================================================
# 5. FAQ 搜尋
# ==================================================

def search_faq(question):

    question = normalize_text(question)

    ranked = []

    for item in faqs:

        faq_question = str(
            item.get("question", "")
        )

        keywords = item.get("keywords", [])

        # 同時支援字串與列表
        if isinstance(keywords, str):

            keywords = [
                word.strip()
                for word in keywords.split(",")
            ]

        elif not isinstance(keywords, list):

            keywords = []

        terms = [faq_question] + [
            str(word)
            for word in keywords
        ]

        score = 0

        for term in terms:

            term = normalize_text(term)

            if not term:
                continue

            if term in question:
                score += len(term)

            elif question in term:
                score += 1

        ranked.append((score, item))

    ranked.sort(
        key=lambda x: x[0],
        reverse=True
    )

    if ranked and ranked[0][0] > 0:

        return ranked[0][1].get("answer")

    return None


# ==================================================
# 7. 校園地圖
# ==================================================

def show_campus_map(selected_code=None, height=550):

    selected = None

    if selected_code is not None:

        matched = buildings[
            buildings["building_code"].astype(str)
            == str(selected_code)
        ]

        if not matched.empty:
            selected = matched.iloc[0]

    if (
        selected is not None
        and pd.notna(selected["latitude"])
        and pd.notna(selected["longitude"])
    ):

        center = [
            float(selected["latitude"]),
            float(selected["longitude"])
        ]

        zoom = 18

    else:

        center = [25.17506, 121.44988]
        zoom = 17

    mp = folium.Map(
        location=center,
        zoom_start=zoom,
        control_scale=True
    )

    for _, item in located.iterrows():

        is_selected = (
            selected_code is not None
            and str(item["building_code"])
            == str(selected_code)
        )

        color = (
            "red"
            if is_selected
            else "darkgreen"
        )

        folium.Marker(
            [
                float(item["latitude"]),
                float(item["longitude"])
            ],
            tooltip=item["name"],
            popup=(
                f"{item['name']}｜"
                f"{item['category']}"
            ),
            icon=folium.Icon(
                color=color,
                icon="info-sign"
            )
        ).add_to(mp)

    st_folium(
        mp,
        use_container_width=True,
        height=height,
        returned_objects=[]
    )

    st.caption(
        "底圖 © OpenStreetMap contributors。"
        "目前僅顯示具有座標的建築，"
        "部分位置仍待核實。"
    )


# ==================================================
# 8. AI 智慧問答核心
# ==================================================

def ask_campus_assistant(question):

    # 先使用機器學習模型預測意圖
    intent = model.predict([question])[0]

    # 明確的導航用語優先視為導航需求
    if has_navigation_language(question):
        intent = "navigation"

    answer = ""
    selected_code = None
    navigation_result = None

    # ----------------------------------------------
    # A. 建築位置 location
    # ----------------------------------------------

    if intent == "location":

        results = search_building(question, buildings)
        if results:

            item = results[0]
            code = str(item["building_code"])
            name = str(item["name"])
            category = str(item["category"])
            selected_code = code

            answer = (
                f"我找到你要查詢的建築了！\n\n"
                f"**建築名稱：** {name}\n\n"
                f"**建築代號：** {code}\n\n"
                f"**建築分類：** {category}\n\n"
            )

            if pd.notna(item["latitude"]) and pd.notna(item["longitude"]):
                answer += (
                    f"**緯度：** {item['latitude']}\n\n"
                    f"**經度：** {item['longitude']}\n\n"
                    "已在下方校園地圖標示位置。"
                )
            else:
                answer += (
                    "目前資料庫尚未建立這棟建築的座標，"
                    "因此暫時無法在地圖上精確定位。"
                )
        else:
            answer = (
                "目前無法從建築資料庫找到對應地點。\n\n"
                "可以試著輸入完整的建築名稱，"
                "例如：行政大樓、覺生紀念圖書館。"
            )

    # ----------------------------------------------
    # B. 步行導航 navigation：直接計算 Dijkstra 最短路徑
    # ----------------------------------------------

    elif intent == "navigation":

        start_item, destination_item = get_navigation_locations(question)

        if destination_item is None:
            answer = (
                "我知道你想查詢步行路線，但目前無法辨識目的地。\n\n"
                "請試著輸入：「從工學館到商管大樓怎麼走？」"
            )

        elif start_item is None:
            destination_name = str(destination_item["name"])
            answer = (
                f"我找到目的地：**{destination_name}**。\n\n"
                "請再告訴我你目前所在的建築物，"
                "例如：「我在工學館，要去商管大樓」。"
            )
            selected_code = str(destination_item["building_code"])

        else:
            start_name = str(start_item["name"])
            destination_name = str(destination_item["name"])
            selected_code = str(destination_item["building_code"])

            navigation_result = calculate_ai_route(
                start_item,
                destination_item
            )

            if navigation_result["ok"]:
                distance = navigation_result["distance"]
                minutes = navigation_result["walking_minutes"]
                answer = (
                    "已經幫你找到校園內的最短步行路線！\n\n"
                    f"**起點：** {start_name}\n\n"
                    f"**目的地：** {destination_name}\n\n"
                    f"**最短道路距離：** {distance:.2f} 公尺\n\n"
                    f"**預估步行時間：** {minutes:.1f} 分鐘\n\n"
                    "路線已顯示在下方地圖中。"
                )
            else:
                answer = (
                    f"已辨識你的導航需求：**{start_name} → {destination_name}**。\n\n"
                    f"但目前無法完成路線計算：{navigation_result['error']}"
                )

    # ----------------------------------------------
    # C. 一般對話 other
    # ----------------------------------------------

    elif intent == "other":
        answer = (
            "你好！我是淡江大學 AI 校園助理。\n\n"
            "我可以協助你查詢校園建築、設施、"
            "系所、行政資訊與步行導航。"
        )

    # ----------------------------------------------
    # D. 其他校園問題
    # ----------------------------------------------

    else:
        faq_answer = search_faq(question)
        if faq_answer:
            answer = faq_answer
        else:
            intent_names = {
                "facility": "校園設施",
                "department": "系所資訊",
                "administration": "行政服務",
                "campus_info": "校園資訊"
            }
            category_name = intent_names.get(intent, "校園資訊")
            answer = (
                f"AI 判斷這是一個「{category_name}」問題。\n\n"
                "目前知識庫尚未建立足夠的相關資料，"
                "所以我不會提供未經確認的答案。\n\n"
                "這個類型的知識庫會在後續開發階段加入。"
            )

    return {
        "intent": intent,
        "answer": answer,
        "selected_code": selected_code,
        "navigation_result": navigation_result
    }


# ==================================================
# 12. 校園步行路線規劃（Dijkstra）
# ==================================================

@st.cache_resource
def load_route_graph(graph_path):
    """載入 OSMnx 校園步行道路網路。"""
    return ox.load_graphml(graph_path)


@st.cache_data
def load_route_buildings(json_path):
    """載入已配對道路節點的建築物資料。"""
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def find_navigation_data_paths():
    """
    支援兩種常見資料夾位置：
    1. app.py 同層的 data/
    2. app.py 同層的 campus_navigation/data/
    """
    candidates = [
        ROOT / "data",
        ROOT / "campus_navigation" / "data",
        ROOT.parent / "campus_navigation" / "data",
    ]

    for folder in candidates:
        graph_file = folder / "campus_walk_network.graphml"
        entrances_file = folder / "building_entrances.json"

        if graph_file.exists() and entrances_file.exists():
            return graph_file, entrances_file

    return None, None


def calculate_ai_route(start_item, destination_item):
    """根據 AI 辨識出的起點與目的地，計算 Dijkstra 最短步行路線。"""
    graph_path, entrances_path = find_navigation_data_paths()

    if graph_path is None or entrances_path is None:
        return {"ok": False, "error": "找不到道路網路或建築入口資料檔案。"}

    try:
        graph = load_route_graph(str(graph_path))
        entrance_buildings = load_route_buildings(str(entrances_path))
    except Exception as e:
        return {"ok": False, "error": f"導航資料載入失敗：{e}"}

    route_options = {
        str(item["building_code"]): item
        for item in entrance_buildings
        if (
            item.get("status") == "connected"
            and item.get("nearest_node_id") is not None
            and item.get("latitude") is not None
            and item.get("longitude") is not None
        )
    }

    start_code = str(start_item["building_code"])
    end_code = str(destination_item["building_code"])

    if start_code not in route_options:
        return {"ok": False, "error": f"{start_item['name']} 尚未連接到目前的步行道路網路。"}
    if end_code not in route_options:
        return {"ok": False, "error": f"{destination_item['name']} 尚未連接到目前的步行道路網路。"}

    start_building = route_options[start_code]
    end_building = route_options[end_code]
    start_node = int(start_building["nearest_node_id"])
    end_node = int(end_building["nearest_node_id"])

    try:
        route_nodes = nx.shortest_path(
            graph, source=start_node, target=end_node,
            weight="length", method="dijkstra"
        )
        route_distance = nx.shortest_path_length(
            graph, source=start_node, target=end_node,
            weight="length", method="dijkstra"
        )
    except (nx.NetworkXNoPath, nx.NodeNotFound):
        return {"ok": False, "error": "目前道路網路中找不到這兩個地點之間的路線。"}
    except Exception as e:
        return {"ok": False, "error": f"路線計算失敗：{e}"}

    route_coordinates = [
        [float(graph.nodes[node]["y"]), float(graph.nodes[node]["x"])]
        for node in route_nodes
    ]
    start_location = [float(start_building["latitude"]), float(start_building["longitude"])]
    end_location = [float(end_building["latitude"]), float(end_building["longitude"])]
    walking_minutes = route_distance / 1.2 / 60

    return {
        "ok": True,
        "start_name": str(start_building["name"]),
        "end_name": str(end_building["name"]),
        "distance": float(route_distance),
        "walking_minutes": float(walking_minutes),
        "node_count": len(route_nodes),
        "route_coordinates": route_coordinates,
        "start_location": start_location,
        "end_location": end_location
    }


# ==================================================
# 9. 側邊欄
# ==================================================

with st.sidebar:

    st.markdown("## 🧭 TKU CAMPUS")
    st.caption("淡江大學智慧校園導覽系統")

    page = st.radio(
        "導覽選單",
        [
            "總覽首頁",
            "校園地圖",
            "路線規劃",
            "AI 校園助理",
            "校園資訊"
        ]
    )

    st.divider()
    st.caption("淡水校園｜AI Prototype v3")


# ==================================================
# 10. 總覽首頁
# ==================================================

if page == "總覽首頁":

    st.markdown("""
    <div class="hero">
        <small>TAMKANG UNIVERSITY · SMART CAMPUS</small>
        <h1>探索淡江，從這裡開始。</h1>
        <p>整合校園地圖、機器學習與智慧問答，
        讓校園探索更直覺。</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("校園導覽中心")

    a, b, c = st.columns(3)

    a.metric("已整理地點", f"{len(buildings)} 筆")
    b.metric("已有座標", f"{len(located)} 筆")
    c.metric("FAQ 條目", f"{len(faqs)} 筆")

    st.markdown("### 系統功能")

    x, y, z = st.columns(3)

    x.markdown("""
    <div class="panel">
        <h3>🗺️ 校園地圖</h3>
        <p>顯示校園建築位置、搜尋及分類篩選。</p>
    </div>
    """, unsafe_allow_html=True)

    y.markdown("""
    <div class="panel">
        <h3>🤖 機器學習</h3>
        <p>使用 TF-IDF 與 Logistic Regression
        判斷使用者問題意圖。</p>
    </div>
    """, unsafe_allow_html=True)

    z.markdown("""
    <div class="panel">
        <h3>💬 智慧問答</h3>
        <p>整合 SQLite 校園知識資料庫，
        提供校園資訊查詢。</p>
    </div>
    """, unsafe_allow_html=True)

    st.info(
        f"目前校園地點資料共 {len(buildings)} 筆，"
        f"其中 {len(located)} 筆具有座標。"
    )


# ==================================================
# 11. 校園地圖
# ==================================================

elif page == "校園地圖":

    st.header("🗺️ 校園地圖")

    q, mcol, catcol = st.columns([2, 1, 1])

    with q:

        keyword = st.text_input(
            "搜尋建築物或設施",
            placeholder="例如：圖書館、工學館"
        )

    with mcol:

        mode = st.selectbox(
            "地圖模式",
            ["真實地圖", "校園平面圖"]
        )

    with catcol:

        cats = ["全部"] + sorted(
            buildings.category.dropna().unique()
        )

        cat = st.selectbox(
            "設施分類",
            cats
        )

    data = buildings.copy()

    if keyword:

        data = data[
            data.name.str.contains(
                keyword,
                case=False,
                na=False
            )
        ]

    if cat != "全部":

        data = data[
            data.category == cat
        ]

    st.caption(
        f"搜尋結果 {len(data)} 筆；"
        f"已有座標 "
        f"{len(data.dropna(subset=['latitude', 'longitude']))} 筆"
    )

    if mode == "真實地圖":

        selected = None

        if len(data) == 1:

            selected = str(
                data.iloc[0]["building_code"]
            )

        selected_data = data.dropna(
            subset=["latitude", "longitude"]
        )

        center = [25.17506, 121.44988]
        zoom = 17

        mp = folium.Map(
            location=center,
            zoom_start=zoom,
            control_scale=True
        )

        for _, item in selected_data.iterrows():

            is_selected = (
                selected is not None
                and str(item["building_code"]) == selected
            )

            folium.Marker(
                [
                    float(item["latitude"]),
                    float(item["longitude"])
                ],
                tooltip=item["name"],
                popup=f"{item['name']}｜{item['category']}",
                icon=folium.Icon(
                    color="red" if is_selected else "darkgreen"
                )
            ).add_to(mp)

        st_folium(
            mp,
            use_container_width=True,
            height=560,
            returned_objects=[]
        )

        st.caption(
            "底圖 © OpenStreetMap contributors；"
            "地點座標仍需逐點核對。"
        )

    else:

        st.warning(
            "平面圖模式已建立切換介面。"
            "尚待取得可合法使用且完成地理校正的校園平面圖。"
        )

        st.markdown("""
        <div class="panel"
             style="min-height:300px;text-align:center;padding:5rem 1rem;">
            <div style="font-size:3rem">🏫</div>
            <h3>淡水校園平面圖圖層</h3>
            <p>取得授權圖檔並完成地理校正後，
            即可顯示建築標記。</p>
        </div>
        """, unsafe_allow_html=True)

    st.subheader("地點清單")

    st.dataframe(
        data[
            [
                "building_code",
                "name",
                "category",
                "latitude",
                "longitude",
                "coordinate_source_status"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )


# ==================================================
# 12. 校園步行路線規劃（Dijkstra）
# ==================================================

elif page == "路線規劃":

    st.header("🚶 校園步行導航")
    st.caption(
        "選擇淡江校園建築物，系統會使用道路網路與 "
        "Dijkstra 演算法計算最短步行路線。"
    )

    graph_path, entrances_path = find_navigation_data_paths()

    if graph_path is None or entrances_path is None:
        st.error(
            "找不到導航資料檔案。請確認以下兩個檔案存在：\n\n"
            "- data/campus_walk_network.graphml\n"
            "- data/building_entrances.json\n\n"
            "也可以將它們放在 app.py 同層的 "
            "campus_navigation/data/ 資料夾中。"
        )
        st.info(
            "請先確認道路網路資料夾位置，"
            "AI 校園助理與路線規劃都需要這兩份資料。"
        )

    else:
        try:
            route_graph = load_route_graph(str(graph_path))
            entrance_buildings = load_route_buildings(str(entrances_path))
        except Exception as e:
            st.error(f"導航資料載入失敗：{e}")
            st.stop()

        # 僅列出已有座標且成功連接道路節點的建築物
        route_options = {
            item["building_code"]: item
            for item in entrance_buildings
            if (
                item.get("status") == "connected"
                and item.get("nearest_node_id") is not None
                and item.get("latitude") is not None
                and item.get("longitude") is not None
            )
        }

        if len(route_options) < 2:
            st.warning("目前可供導航的建築物不足兩棟。")
        else:
            route_codes = list(route_options.keys())
            default_start = "U" if "U" in route_codes else route_codes[0]
            default_end = "G" if "G" in route_codes else route_codes[-1]

            # 使用 session_state 保留上次成功導航的結果
            if "campus_route_submitted" not in st.session_state:
                st.session_state.campus_route_submitted = False

            if "campus_route_start" not in st.session_state:
                st.session_state.campus_route_start = default_start

            if "campus_route_end" not in st.session_state:
                st.session_state.campus_route_end = default_end

            if st.session_state.campus_route_start not in route_codes:
                st.session_state.campus_route_start = default_start

            if st.session_state.campus_route_end not in route_codes:
                st.session_state.campus_route_end = default_end

            st.subheader("📍 選擇出發地點與目的地")

            with st.form("integrated_navigation_form"):
                col1, col2 = st.columns(2)

                with col1:
                    selected_start = st.selectbox(
                        "出發地點",
                        route_codes,
                        index=route_codes.index(
                            st.session_state.campus_route_start
                        ),
                        format_func=lambda code:
                            f"{route_options[code]['name']}（{code}）"
                    )

                with col2:
                    selected_end = st.selectbox(
                        "目的地",
                        route_codes,
                        index=route_codes.index(
                            st.session_state.campus_route_end
                        ),
                        format_func=lambda code:
                            f"{route_options[code]['name']}（{code}）"
                    )

                calculate_route = st.form_submit_button(
                    "🔍 開始規劃路線",
                    type="primary",
                    use_container_width=True
                )

            if calculate_route:
                if selected_start == selected_end:
                    st.session_state.campus_route_submitted = False
                    st.warning("起點與目的地不能相同，請重新選擇。")
                else:
                    st.session_state.campus_route_start = selected_start
                    st.session_state.campus_route_end = selected_end
                    st.session_state.campus_route_submitted = True

            if st.session_state.campus_route_submitted:
                start_code = st.session_state.campus_route_start
                end_code = st.session_state.campus_route_end

                start_building = route_options[start_code]
                end_building = route_options[end_code]

                start_node = int(start_building["nearest_node_id"])
                end_node = int(end_building["nearest_node_id"])

                try:
                    route_nodes = nx.shortest_path(
                        route_graph,
                        source=start_node,
                        target=end_node,
                        weight="length",
                        method="dijkstra"
                    )

                    route_distance = nx.shortest_path_length(
                        route_graph,
                        source=start_node,
                        target=end_node,
                        weight="length",
                        method="dijkstra"
                    )

                except (nx.NetworkXNoPath, nx.NodeNotFound):
                    st.error("目前道路網路中找不到這兩個地點之間的路線。")
                    route_nodes = None

                except Exception as e:
                    st.error(f"路線計算失敗：{e}")
                    route_nodes = None

                if route_nodes:
                    # 以 1.2 m/s 作為估算步行速度
                    walking_speed = 1.2
                    walking_minutes = route_distance / walking_speed / 60

                    st.divider()
                    st.subheader("🚶 導航結果")

                    metric1, metric2, metric3 = st.columns(3)
                    metric1.metric(
                        "最短道路距離",
                        f"{route_distance:.2f} 公尺"
                    )
                    metric2.metric(
                        "預估步行時間",
                        f"{walking_minutes:.1f} 分鐘"
                    )
                    metric3.metric(
                        "道路節點數",
                        f"{len(route_nodes)} 個"
                    )

                    st.write(
                        f"**{start_building['name']}**"
                        f" → **{end_building['name']}**"
                    )
                    st.caption(
                        "步行時間以每秒 1.2 公尺估算；"
                        "實際時間會受到坡度、路況及行走速度影響。"
                    )

                    # 以道路節點建立路線地圖
                    route_coordinates = [
                        [
                            float(route_graph.nodes[node]["y"]),
                            float(route_graph.nodes[node]["x"])
                        ]
                        for node in route_nodes
                    ]

                    start_location = [
                        float(start_building["latitude"]),
                        float(start_building["longitude"])
                    ]
                    end_location = [
                        float(end_building["latitude"]),
                        float(end_building["longitude"])
                    ]

                    center_lat = sum(
                        point[0] for point in route_coordinates
                    ) / len(route_coordinates)
                    center_lon = sum(
                        point[1] for point in route_coordinates
                    ) / len(route_coordinates)

                    route_map = folium.Map(
                        location=[center_lat, center_lon],
                        zoom_start=17,
                        control_scale=True,
                        tiles="OpenStreetMap"
                    )

                    folium.Marker(
                        start_location,
                        popup=f"起點：{start_building['name']}",
                        tooltip="出發地點",
                        icon=folium.Icon(color="green", icon="play")
                    ).add_to(route_map)

                    folium.Marker(
                        end_location,
                        popup=f"終點：{end_building['name']}",
                        tooltip="目的地",
                        icon=folium.Icon(color="red", icon="flag")
                    ).add_to(route_map)

                    # 道路路徑
                    folium.PolyLine(
                        route_coordinates,
                        color="blue",
                        weight=6,
                        opacity=0.85,
                        tooltip=f"最短路徑：{route_distance:.2f} 公尺"
                    ).add_to(route_map)

                    # 建築物座標到最近道路節點的虛線連接。
                    # 這是直線示意，不代表已確認的實際入口步道。
                    start_road_point = route_coordinates[0]
                    end_road_point = route_coordinates[-1]

                    folium.PolyLine(
                        [start_location, start_road_point],
                        color="green",
                        weight=3,
                        opacity=0.7,
                        dash_array="6, 8",
                        tooltip="起點建築至道路節點（示意）"
                    ).add_to(route_map)

                    folium.PolyLine(
                        [end_road_point, end_location],
                        color="red",
                        weight=3,
                        opacity=0.7,
                        dash_array="6, 8",
                        tooltip="道路節點至終點建築（示意）"
                    ).add_to(route_map)

                    all_bounds = (
                        route_coordinates
                        + [start_location, end_location]
                    )
                    route_map.fit_bounds(all_bounds)

                    st.subheader("🗺️ 校園步行路線")
                    st_folium(
                        route_map,
                        use_container_width=True,
                        height=600,
                        key=f"campus_route_{start_code}_{end_code}",
                        returned_objects=[]
                    )

                    st.caption(
                        "道路路線依目前取得的 OpenStreetMap 步行道路資料計算。"
                        "建築物座標與道路節點之間的虛線為直線示意，"
                        "尚未代表實際入口或可通行步道；請以現場狀況為準。"
                    )


# ==================================================
# 13. AI 校園助理
# ==================================================# ==================================================
# 13. AI 校園助理
# ==================================================

elif page == "AI 校園助理":

    st.header("💬 AI 校園助理")

    st.caption(
        "使用機器學習模型辨識問題意圖，"
        "並連接 SQLite 校園知識資料庫。"
    )

    # 顯示歷史對話
    for msg in st.session_state.get("history", []):

        with st.chat_message(msg["role"]):

            st.markdown(msg["content"])

            if msg.get("intent"):

                st.caption(
                    f"AI 意圖分類：{msg['intent']}"
                )

            route_result = msg.get("navigation_result")
            if route_result and route_result.get("ok"):
                metric1, metric2, metric3 = st.columns(3)
                metric1.metric("最短道路距離", f"{route_result['distance']:.2f} 公尺")
                metric2.metric("預估步行時間", f"{route_result['walking_minutes']:.1f} 分鐘")
                metric3.metric("道路節點數", f"{route_result['node_count']} 個")

                route_coordinates = route_result["route_coordinates"]
                start_location = route_result["start_location"]
                end_location = route_result["end_location"]
                center_lat = sum(point[0] for point in route_coordinates) / len(route_coordinates)
                center_lon = sum(point[1] for point in route_coordinates) / len(route_coordinates)

                ai_route_map = folium.Map(
                    location=[center_lat, center_lon],
                    zoom_start=17, control_scale=True, tiles="OpenStreetMap"
                )
                folium.Marker(
                    start_location, tooltip="起點",
                    popup=f"起點：{route_result['start_name']}",
                    icon=folium.Icon(color="green", icon="play")
                ).add_to(ai_route_map)
                folium.Marker(
                    end_location, tooltip="目的地",
                    popup=f"目的地：{route_result['end_name']}",
                    icon=folium.Icon(color="red", icon="flag")
                ).add_to(ai_route_map)
                folium.PolyLine(
                    route_coordinates, color="blue", weight=6, opacity=0.85,
                    tooltip=f"Dijkstra 最短路徑：{route_result['distance']:.2f} 公尺"
                ).add_to(ai_route_map)
                folium.PolyLine(
                    [start_location, route_coordinates[0]],
                    color="green", weight=3, opacity=0.7, dash_array="6, 8",
                    tooltip="起點建築至道路節點（直線示意）"
                ).add_to(ai_route_map)
                folium.PolyLine(
                    [route_coordinates[-1], end_location],
                    color="red", weight=3, opacity=0.7, dash_array="6, 8",
                    tooltip="道路節點至目的地建築（直線示意）"
                ).add_to(ai_route_map)
                ai_route_map.fit_bounds(route_coordinates + [start_location, end_location])

                st_folium(
                    ai_route_map, use_container_width=True, height=480,
                    key=f"ai_chat_route_{msg.get('route_id', 'saved')}_{len(route_coordinates)}",
                    returned_objects=[]
                )
                st.caption(
                    "步行時間以每秒 1.2 公尺估算。道路路線依目前取得的 OpenStreetMap 步行道路資料計算；"
                    "建築物座標與道路節點之間的虛線為直線示意，尚未代表已確認的實際入口或步道。"
                )

    # 接收使用者問題
    question = st.chat_input(
        "例如：行政大樓在哪裡？"
    )

    if question:

        st.session_state.setdefault(
            "history", []
        ).append({
            "role": "user",
            "content": question
        })

        result = ask_campus_assistant(question)

        # 儲存地圖定位建築
        if result["selected_code"]:

            st.session_state[
                "selected_building_code"
            ] = result["selected_code"]

        # 儲存 AI 回答
        st.session_state["history"].append({
            "role": "assistant",
            "content": result["answer"],
            "intent": result["intent"],
            "navigation_result": result["navigation_result"],
            "route_id": len(st.session_state["history"])
        })

        st.rerun()

    # 顯示最近查詢的建築地圖
    selected_code = st.session_state.get(
        "selected_building_code"
    )

    if selected_code:

        selected = buildings[
            buildings["building_code"].astype(str)
            == str(selected_code)
        ]

        if not selected.empty:

            item = selected.iloc[0]

            st.divider()
            st.subheader("📍 校園地圖定位")

            if (
                pd.notna(item["latitude"])
                and pd.notna(item["longitude"])
            ):

                st.success(
                    f"目前定位建築：{item['name']}"
                )

                show_campus_map(
                    selected_code=selected_code,
                    height=450
                )

            else:

                st.warning(
                    f"{item['name']} 尚未建立座標，"
                    "暫時無法在地圖上定位。"
                )

    if st.button("清除對話紀錄"):

        st.session_state["history"] = []

        st.session_state.pop(
            "selected_building_code",
            None
        )

        st.rerun()


# ==================================================
# 14. 校園資訊
# ==================================================

elif page == "校園資訊":

    st.header("🏫 校園資訊")

    cats = ["全部"] + sorted(
        buildings.category.dropna().unique()
    )

    cat = st.selectbox(
        "依類別篩選",
        cats
    )

    view = (
        buildings
        if cat == "全部"
        else buildings[buildings.category == cat]
    )

    st.dataframe(
        view[
            [
                "building_code",
                "name",
                "category"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "下載地點資料 CSV",
        view.to_csv(index=False).encode("utf-8-sig"),
        "tku_buildings.csv",
        "text/csv"
    )

    a, b, c = st.columns(3)

    a.metric("地點總數", len(buildings))
    b.metric("座標已填", len(located))

    c.metric(
        "待補座標",
        len(buildings) - len(located)
    )


# ==================================================
# 15. 頁尾
# ==================================================

st.divider()

st.caption(
    "淡江大學智慧校園導覽系統｜"
    "課程專題原型，非淡江大學官方服務。"
)
