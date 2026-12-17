# 第8週 bike.csv の集計。市・無施錠の盗難件数・盗難総数
data = [
    ["柏市", 409, 564], ["松戸市", 468, 725],
    ["我孫子市", 110, 140], ["流山市", 198, 284],
    ["野田市", 157, 215]
]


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


mode = input("無施錠　1 件数 / 2 割合 > ").strip()
while mode not in ["1", "2"]:
    mode = input("1 または 2 > ").strip()

for rank, (value, city) in enumerate(ranking(data, mode), 1):
    label = f"{value:.1f}%" if mode == "2" else f"{value}台"
    print(f"{rank}. {city}  {label}")
