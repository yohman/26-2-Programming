# 作品名: 点滅するクリスマスツリー
# 氏名: 齋藤太知
# 実行コマンド: python3 taichi_ascii.py 3   (Windows: python taichi_ascii.py 3)
# 引数で変わるもの: 飾りの間隔(2以上の整数)。
#   3 -> 飾りがたくさんのにぎやかなツリー
#   7 -> 飾りが少ない落ち着いたツリー

import os
from sys import argv
from time import sleep

WIDTH = 31    # 画面の横幅
HEIGHT = 8    # 葉の段数 + 1
FRAMES = 30   # コマ数

# 色(ANSIエスケープコード)
RESET = "\033[0m"
GREEN = "\033[32m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
WHITE = "\033[97m"
COLORS = [RED, YELLOW, BLUE]


def paint(text, color):
    return color + text + RESET


# 背景: 雪が1コマごとに1段ずつ下へ流れる1行を返す
def snow(width, step, row):
    line = ""
    for x in range(width):
        if (x + (row - step) * 7) % 13 == 0:
            line += paint(".", WHITE)
        else:
            line += " "
    return line


# 葉の1段を返す。gap個に1個が飾りになる
def branch(level, step, gap):
    line = ""
    for i in range(level * 2 + 1):
        number = i + level * 2       # 段ごとに飾りの位置をずらす
        if number % gap == 0:
            group = number // gap    # 何番目の飾りか
            if (group + step) % 2 == 0:
                line += paint("@", COLORS[(group + step // 2) % 3])  # 点灯
            else:
                line += paint("o", WHITE)                            # 消灯
        else:
            line += paint("*", GREEN)
    return line


# 1コマ分の文字列を返す
def tree_frame(step, gap):
    finished = step == FRAMES - 1   # 最後のコマで星が大きく光る

    if finished:
        star = "-@-"
    elif step % 2 == 0:
        star = " + "
    else:
        star = " * "

    # (中身, 見た目の幅) を上から順に並べる
    parts = []
    parts.append((paint(star, YELLOW), 3))
    for level in range(1, HEIGHT):
        parts.append((branch(level, step, gap), level * 2 + 1))
    parts.append((paint("|||", YELLOW), 3))

    rows = []
    for row, (text, length) in enumerate(parts):
        side = (WIDTH - length) // 2
        rows.append(snow(side, step, row) + text + snow(side, step, row))

    message = "Merry Christmas!" if finished else ""
    rows.append(paint(message.center(WIDTH), RED))
    rows.append(f"Frame: {step + 1}/{FRAMES}  gap={gap}")
    return "\n".join(rows)


if len(argv) == 2 and argv[1].isdecimal() and int(argv[1]) >= 2:
    gap = int(argv[1])
    os.system("")  # Windowsで色とカーソル移動を有効にする
    for step in range(FRAMES):
        # 画面と過去の表示を消して左上に戻ってから、次のコマを描く
        print("\033[2J\033[3J\033[H" + tree_frame(step, gap), end="", flush=True)
        sleep(0.4)
    print()
else:
    print("Usage: python taichi_ascii2.py 3  (2以上の整数)")
