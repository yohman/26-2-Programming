from time import sleep


# 指定した席からの距離で、ポーズを変える人を決める
def flip(row, seat):
    new = []
    for i, up in enumerate(row, 1):
        if abs(i - seat) <= 1:
            up = not up
        new.append(up)
    return new


def stage(row):
    fans = []
    for up in row:
        fans.append("\\o/" if up else "_o_")
    return " ".join(fans)


# 7人全員の手が上がればクリア
row = [False] * 7
print(" 1   2   3   4   5   6   7")
print(stage(row))
while not all(row):
    key = input("席番号 1〜7 / q > ").strip()
    if key == "q":
        break
    if key not in ["1", "2", "3", "4", "5", "6", "7"]:
        continue
    row = flip(row, int(key))
    print(stage(row))

# クリアしたら端からウェーブ！
if all(row):
    for n in range(8):
        frame = [True] * n + [False] * (7 - n)
        print("\r" + stage(frame), end="", flush=True)
        sleep(0.12)
    print("\nENCORE!")
