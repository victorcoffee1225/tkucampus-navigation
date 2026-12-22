
import pandas as pd


def search_building(question, buildings):
    """
    根據使用者輸入的問題，搜尋符合的校園建築或地點。

    Parameters
    ----------
    question : str
        使用者輸入的問題。
    buildings : pandas.DataFrame
        從 SQLite 資料庫讀取的建築資料。

    Returns
    -------
    list
        按照匹配程度排序的建築資料。
    """

    # 1. 統一使用者輸入的文字格式
    question = str(question).strip().lower()
    question = question.replace("臺", "台")

    results = []

    # 2. 逐筆讀取建築資料
    for _, item in buildings.iterrows():

        # 建築名稱與代碼
        candidates = [
            str(item["name"]),
            str(item["building_code"])
        ]

        # 3. 加入 CSV 中的關鍵字
        keywords = item.get("keywords")

        if pd.notna(keywords):
            candidates.extend(
                str(keywords).split(",")
            )

        matched_words = []

        # 4. 比對建築名稱、代碼及關鍵字
        for word in candidates:

            word = word.strip().lower()
            word = word.replace("臺", "台")

            # 排除空字串與無效資料
            if not word or word == "nan":
                continue

            # 確認關鍵字是否出現在問題中
            if word in question:
                matched_words.append(word)

        # 5. 記錄符合條件的建築
        if matched_words:

            results.append({
                "item": item,
                "score": max(
                    len(word) for word in matched_words
                )
            })

    # 6. 按照匹配關鍵字長度，由高到低排序
    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    # 7. 回傳排序後的建築資料
    return [
        result["item"]
        for result in results
    ]
