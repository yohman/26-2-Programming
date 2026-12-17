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
    for city, unlocked, total in data:
        if mode == "2":
            value = 100 * unlocked / total
        else:
            value = unlocked
        rows.append([value, city])
    rows.sort(reverse=True)
    return rows


# 指定した市を青くする。左右のグラフで同じ関数を使う
def draw(ax, rows, focus, title):
    labels, values, colors = [], [], []
    for value, city in rows:
        labels.append(names[city])
        values.append(round(value, 1))
        if city == focus:
            colors.append("#2154ee")
        else:
            colors.append("#c3d3ec")
    bars = ax.barh(labels, values, color=colors)
    ax.bar_label(bars, padding=4, fontsize=15)
    ax.invert_yaxis()
    ax.set_title(title, fontsize=16, pad=10)
    ax.margins(x=0.42)
    ax.set_xticks([])
    ax.tick_params(labelsize=15, length=0)
    ax.set_frame_on(False)


mode = input("無施錠　1 件数 / 2 割合 > ").strip()
while mode not in ["1", "2"]:
    mode = input("1 または 2 > ").strip()

rows = ranking(data, mode)
for rank, (value, city) in enumerate(rows, 1):
    label = f"{value:.1f}%" if mode == "2" else f"{value}台"
    print(f"{rank}. {city}  {label}")

# 選んだランキングの1位を、もう一方のグラフで探す
focus = rows[0][1]
try:
    import matplotlib.pyplot as plt
except ImportError:
    print("グラフを使うには matplotlib を追加してください。")
else:
    fig, (left, right) = plt.subplots(1, 2, figsize=(8.6, 4))
    draw(left, ranking(data, "1"), focus, "Stolen unlocked bikes")
    draw(right, ranking(data, "2"), focus, "Share of thefts (%)")
    plt.tight_layout(pad=0.6)
    plt.show()
