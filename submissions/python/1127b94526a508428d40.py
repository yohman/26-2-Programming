# 作品名：おさんぽ猫 ～雨・雪・嵐をこえて～
# 氏名：山本雄惺
# 実行コマンド：python yusei_ascii.py
# positionの値を変えると猫の左右の位置が変わる。
# weatherの値を rain / snow / storm に変えると天気と背景が変わる。
# frameの値を変えると雨・雪・雷や猫の足の動きが変わる。

import os
import time

WIDTH = 70
HEIGHT = 18


def draw_frame(position, weather, frame):
    # 画面を空白で作る
    screen = [[" " for _ in range(WIDTH)] for _ in range(HEIGHT)]

    def put(x, y, char):
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            screen[y][x] = char

    # 雲
    clouds = [(5, 2), (25, 1), (48, 2)]
    for x, y in clouds:
        for dx, char in enumerate(" .--. "):
            put(x + dx, y, char)
        for dx, char in enumerate("(____)"):
            put(x + dx, y + 1, char)

    # 天気ごとの演出
    if weather == "rain":
        title = " WEATHER: RAIN  |  ザーザー雨の中をおさんぽ "
        for n in range(42):
            x = (n * 17 + frame * 3) % WIDTH
            y = 4 + (n * 7 + frame * 2) % 10
            put(x, y, "/" if n % 2 == 0 else "|")

    elif weather == "snow":
        title = " WEATHER: SNOW  |  ふわふわ雪の中をおさんぽ "
        for n in range(48):
            x = (n * 13 + frame * (1 if n % 2 else 2)) % WIDTH
            y = 3 + (n * 5 + frame) % 11
            put(x, y, "*" if n % 3 == 0 else ".")

    else:
        title = " WEATHER: STORM |  強い風と雷の中をおさんぽ "
        # 横なぐりの雨
        for n in range(52):
            x = (n * 11 - frame * 4) % WIDTH
            y = 4 + (n * 7 + frame * 2) % 10
            put(x, y, "/" if n % 2 == 0 else "\\")
        # ときどき光る稲妻
        if frame % 4 in (0, 1):
            for dx, char in enumerate("\\"):
                put(53 + dx, 3, char)
            for dx, char in enumerate("  \\\\"):
                put(52 + dx, 4, char)
            for dx, char in enumerate("   \\\\"):
                put(51 + dx, 5, char)
            for dx, char in enumerate("    \\\\"):
                put(50 + dx, 6, char)
            for dx, char in enumerate("     \\\\"):
                put(49 + dx, 7, char)
            put(48, 8, "*")

    # 地面
    for x in range(WIDTH):
        put(x, 16, "_" if weather == "snow" else "=")
    if weather == "snow":
        for x in range(0, WIDTH, 5):
            put(x, 15, ".")

    # 猫の歩く足を交互に変える
    if frame % 2 == 0:
        feet = " / \\"
    else:
        feet = " \\ /"

    cat = [
        " /\\_/\\\\",
        "( o.o )",
        feet + "  "
    ]

    cat_y = 12
    for row, line in enumerate(cat):
        for col, char in enumerate(line):
            put(position + col, cat_y + row, char)

    # 表示
    os.system("cls" if os.name == "nt" else "clear")
    print("+" + "-" * (WIDTH - 2) + "+")
    print("|" + title.center(WIDTH - 2) + "|")
    print("+" + "-" * (WIDTH - 2) + "+")
    for row in screen:
        print("|" + "".join(row) + "|")
    print("+" + "-" * (WIDTH - 2) + "+")
    print("  猫はどんな天気でもマイペース。次はどんな景色かな？")


# 雨 → 雪 → 嵐 の順番で、猫が歩いていく
weather_list = ["rain", "snow", "storm"]

for weather in weather_list:
    for frame in range(18):
        position = 2 + frame * 3
        draw_frame(position, weather, frame)
        time.sleep(0.13)

print("\nおさんぽ終了！猫は無事におうちへ帰りました。")
