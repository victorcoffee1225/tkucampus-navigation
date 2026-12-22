
import pandas as pd

files = [
    "data/buildings.csv",
    "campus_buildings_v1.csv"
]

for file in files:

    print("\n" + "=" * 50)
    print("檔案：", file)

    try:
        df = pd.read_csv(file)

        print("資料筆數：", len(df))

        print("\n欄位名稱：")
        print(df.columns.tolist())

        print("\n前五筆資料：")
        print(df.head().to_string(index=False))

        print("\n空值統計：")
        print(df.isnull().sum())

    except FileNotFoundError:
        print("找不到這個檔案！")
