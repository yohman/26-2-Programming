# 作品名：ねこの横歩き
# 氏名：安藤裕基
# 実行コマンド：..\.venv\Scripts\python.exe yuki_ascii.py
# パラメータ説明：
#   draw_cat() の第1引数（pos）を変えると、猫の横位置（左からのスペース数）が変わります。
#   draw_cat() の第2引数（pose）を変えると、歩くときの足としっぽの動き（2通りのポーズ）が変わります。

import time
import os

def draw_cat(pos, pose):
    os.system("cls" if os.name == "nt" else "clear")
    print("\n\n")
    indent = " " * pos
    for line in pose:
        print(indent + line)
    time.sleep(0.15)

pose_walk1 = [
    r"   /\_/\  ~",
    r"  ( o.o )/",
    r"   | | | ",
    r"  /   \  ",
]

pose_walk2 = [
    r"   /\_/\ ~",
    r"  ( o.o )\\",
    r"   | | |  ",
    r"   \ /    ",
]

for i in range(30):
    if i % 2 == 0:
        draw_cat(i, pose_walk1)
    else:
        draw_cat(i, pose_walk2)