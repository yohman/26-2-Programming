# 第8週 bike.csv の集計。市・無施錠の盗難件数・盗難総数
data = [
    ["柏市", 409, 564], ["松戸市", 468, 725],
    ["我孫子市", 110, 140], ["流山市", 198, 284],
    ["野田市", 157, 215]
]

# 日本語フォントのない環境でもグラフが読めるようにする
names = {"柏市": "Kashiwa", "松戸市": "Matsudo",
         "我孫子市": "Abiko", "流山市": "Nagareyama",
         "野田市": "Noda"}


# 盗まれた自転車のうち、無施錠だったのは？
def ranking(data, mode):
    rows = []

    # 2 のときは、市ごとの盗難総数を分母にして比べる
    for city, unlocked, total in data:
        if mode == "2":
            value = 100 * unlocked / total
        else:
            value = unlocked
        rows.append([value, city])

    # [値, 市名] の先頭の値が大きい順に並べる
    rows.sort(reverse=True)
    return rows


# 指定した市を青くする。左右のグラフで同じ関数を使う
def draw(ax, rows, focus, title):
    labels, values, colors = [], [], []
    for value, city in rows:
        labels.append(names[city])
        values.append(round(value, 1))

        # 両方のグラフで同じ市を青くする
        if city == focus:
            colors.append("#2154ee")
        else:
            colors.append("#c3d3ec")

    # 横棒の端に値を書き、1位が上になるようにする
    bars = ax.barh(labels, values, color=colors)
    ax.bar_label(bars, padding=4, fontsize=15)
    ax.invert_yaxis()
    ax.set_title(title, fontsize=16, pad=10)
    ax.margins(x=0.42)
    ax.set_xticks([])
    ax.tick_params(labelsize=15, length=0)
    ax.set_frame_on(False)


# 0〜23時ごとの発生件数（施錠の有無を問わず、発生時が不明のものを除く）
hours = {
    "松戸市": [20, 11, 1, 2, 2, 11, 28, 48, 42, 42, 31, 29, 27, 35, 23, 27, 39, 57, 73, 53, 41, 25, 29, 21],
    "柏市": [8, 8, 5, 1, 3, 11, 18, 44, 42, 19, 26, 23, 23, 23, 25, 20, 31, 53, 49, 40, 27, 24, 19, 16],
    "流山市": [9, 2, 2, 0, 1, 2, 6, 30, 24, 16, 7, 8, 15, 13, 14, 11, 20, 19, 17, 21, 13, 9, 13, 7],
    "野田市": [3, 2, 0, 0, 1, 4, 9, 19, 15, 9, 16, 4, 12, 11, 10, 14, 7, 20, 19, 12, 7, 10, 8, 2],
    "我孫子市": [2, 0, 0, 0, 0, 2, 4, 6, 9, 9, 7, 9, 5, 8, 3, 7, 16, 5, 17, 8, 5, 6, 8, 4],
}

# 地図の点は市の代表位置。事件が起きた場所ではない
points = {"松戸市": (35.787, 139.904), "柏市": (35.868, 139.977),
          "流山市": (35.856, 139.903), "野田市": (35.955, 139.874),
          "我孫子市": (35.865, 140.028)}


# 朝型？ 夕方型？ 同じ色は同じ件数。最も多い時刻を数字で示す
def heatmap(hours):
    fig, ax = plt.subplots(figsize=(9, 3.8))

    # 縦は市、横は0〜23時。セルの濃さは発生件数
    grid = list(hours.values())
    ax.imshow(grid, cmap="Blues", aspect="auto", vmin=0)
    for y, counts in enumerate(grid):

        # 最大の値が何番目かを調べると時刻がわかる
        peak = counts.index(max(counts))
        ax.text(peak, y, peak, ha="center", va="center",
                color="white", bbox={"color": "#172649"})
    ax.set_yticks(range(len(hours)), [names[city] for city in hours])
    ax.set_xticks(range(0, 24, 2))
    ax.set_title("All thefts by hour  /  peak hour in each city")
    fig.tight_layout()


# 2つのレイヤーを切り替える。円の面積は件数、色は無施錠率を表す
def city_map(data):
    import folium
    m = folium.Map(location=[35.87, 139.95], tiles=None)

    # 背景に国土地理院の淡色地図を使う
    tiles = "https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png"
    folium.TileLayer(tiles, attr='<a href="https://maps.gsi.go.jp/development/ichiran.html">地理院タイル</a>',
                     control=False).add_to(m)

    # ラジオボタンで片方だけ表示する
    count = folium.FeatureGroup("台数", overlay=False).add_to(m)
    rate = folium.FeatureGroup("割合", overlay=False, show=False).add_to(m)
    for city, unlocked, total in data:
        share = 100 * unlocked / total
        peak = hours[city].index(max(hours[city]))

        # 円をクリックしたときだけ見せる詳細情報
        text = (f"<b>{city}</b><br>無施錠 {unlocked} / {total} 台"
                f"<br>無施錠率 {share:.1f}%<br>全盗難のピーク {peak}時台")

        # 円の面積は半径の2乗に比例。件数の平方根を半径にする
        folium.CircleMarker(points[city], radius=unlocked ** 0.5,
            color="#1645df", fill=True, fill_opacity=0.7,
            tooltip=f"{city} {unlocked}台", popup=text).add_to(count)

        # 割合は同じ大きさの円を使い、70％を境に色分けする
        color = "#de4b34" if share >= 70 else "#147978"
        folium.CircleMarker(points[city], radius=14, color=color,
            fill=True, fill_opacity=0.85, tooltip=f"{city} {share:.1f}%",
            popup=text).add_to(rate)
    folium.LayerControl(collapsed=False).add_to(m)

    # 5市すべてが地図に入る縮尺に合わせる
    m.fit_bounds(list(points.values()), padding=(36, 32))
    return m


print("1 無施錠の台数 / 2 割合 / 3 時間帯 / 4 地図")
mode = input("表示 > ").strip()
while mode not in ["1", "2", "3", "4"]:
    mode = input("1〜4 > ").strip()

# 4 のときだけ Folium を使い、実行したフォルダーに保存する
if mode == "4":
    try:
        city_map(data).save("bike_map.html")
    except ImportError:
        print("地図には folium が必要です。")
    else:
        print("bike_map.html をブラウザで開こう。")
        print("青の大きさ＝無施錠の台数。赤＝70%以上、緑＝70%未満。")
        print("点は市の代表位置。タップして詳細を確認。")
else:
    if mode == "3":
        for city, counts in hours.items():
            peak = counts.index(max(counts))
            print(f"{city}  {peak}時台  {counts[peak]}件")
    else:
        rows = ranking(data, mode)

        # 1位の行から市名を取り出し、左右で強調する
        focus = rows[0][1]
        for rank, (value, city) in enumerate(rows, 1):
            label = f"{value:.1f}%" if mode == "2" else f"{value}台"
            print(f"{rank}. {city}  {label}")
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("グラフを使うには matplotlib を追加してください。")
    else:
        if mode == "3":
            heatmap(hours)
        else:

            # 1行2列の描画領域を用意し、同じ関数を2回呼ぶ
            fig, (left, right) = plt.subplots(1, 2, figsize=(8.6, 4))
            draw(left, ranking(data, "1"), focus, "Stolen unlocked bikes")
            draw(right, ranking(data, "2"), focus, "Share of thefts (%)")
            plt.tight_layout(pad=0.6)
        plt.show()
