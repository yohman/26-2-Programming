# Week 8 の集計値 [市, 無施錠の件数, 盗難件数]
data = [["柏市", 409, 564], ["松戸市", 468, 725],
        ["我孫子市", 110, 140]]

def bar(p):
    line = "#" * (p // 5)
    if p >= 70:
        return line + " !"
    return line

for city, unlocked, total in data:
    rate = round(unlocked / total * 100)
    print(f"{city}  {rate}%")
    print(bar(rate))
