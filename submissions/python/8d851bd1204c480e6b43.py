import time
import os

# 足の2パターン(1歩ごとに交互に切り替える)
LEGS = [
    "   ‖ ‖  ‖ ‖",
    "  / /   / /",
]

def make_frame(offset, step):
    """offset: 前に付ける空白の数 / step: 何歩目か"""
    pad = " " * offset
    lines = [
        " n  n",
        "[ ・・]____ /",
        " |_____|__|",
        LEGS[step % 2],
    ]
    return "\n".join(pad + line for line in lines)

def main():
    for i in range(40):                  # 40歩ぶん進む
        os.system("cls" if os.name == "nt" else "clear")
        print(make_frame(offset=i, step=i))
        time.sleep(0.2)                  # 小さくすると速く歩く

if __name__ == "__main__":
    main()