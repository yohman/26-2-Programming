
# 作品名：流れ星
# 氏名：井坂美晴
# 実行コマンド：python miharu_ascii.py
# xとyの値によって星の位置が変わり、twinkleの値によって周りの星の模様が変わる

import time
import os
import random

# 星の形
star = [
    "⠀ ⠀ ⠀⢀⣤⡀⠀⠀⠀⠀⠀⠀⠀",
    "⠀⠀⠀⠀⠀⣼⣿⣿⣆⠀⠀⠀⠀⠀⠀",
    "⠀⠀⠀⠀⣸⣿⣿⣿⣿⣷⣶⣶⣶⣦⡄",
    "⣠⣶⣾⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡿⠃",
    "⠻⢿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡟⠁⠀",
    "⠀⠀⠉⢻⣿⣿⣿⣿⣿⣿⣿⣿⣇⠀⠀",
    "⠀⠀⠀⢸⣿⣿⣿⣿⢿⣿⣿⣿⣿⠀⠀",
    "⠀⠀ ⠸⣿⣿⠟⠉⠀⠀⠉⠛⠛⠀⠀"
]

# 星の動きと夜空を描く関数
def make_frame(x, y, twinkle):

    scene = "\n" * y

    # 星を右に移動させて表示する
    for line in star:
        scene += " " * x + line + "\n"

    # 背景の星を表示する
    scene += "\n"
    scene += "       " + twinkle + "       .       ✧\n"
    scene += "   ✧       *       " + twinkle + "       .\n"
    scene += "        .       ✨       *\n"
    scene += "   *          ✧          " + twinkle + "\n"

    return scene


# 星を少しずつ移動させる
for i in range(18):

    # 星の横と縦の位置を変える
    x = i * 2
    y = i // 3

    # 背景の星をランダムに変える
    twinkle = random.choice(["✦", "✧", "*", "✨"])

    # 画面を消して新しい場面を表示する
    os.system("cls")
    print(make_frame(x, y, twinkle), flush=True)

    time.sleep(0.25)


# 最後のメッセージ
os.system("cls")
print()
print("          ✨  Make a wish!  ✨")
print()
print("                ☆彡")
print()
print("       May your wish come true.")
print()
