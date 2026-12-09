# 作品名: 大空を飛ぶタカ (Flying Hawk)
# 氏名: 高谷柚希
# 実行コマンド: python3 自分の名前_ascii.py
# 引数による変化:
#   - speed: 飛ぶ速さ（小さいほど速く飛ぶ）
#   - eye: タカの目の見た目（"o" は通常、"=" は鋭い目つき）

import time

def get_hawk_frames(eye="o"):
    """目の形（eye）を反映した3コマのタカのフレームを返す"""
    return [
        [
            "     /\\  /\\      ",
            "    /  \\/  \\     ",
            "  _/        \\__  ",
            f"===(          {eye}> ",
            "    `---.____.-' ",
            "                 ",
        ],
        [
            "                 ",
            "                 ",
            "   _____    ___  ",
            f"===(    \\__/  {eye}> ",
            "    `---.____.-' ",
            "                 ",
        ],
        [
            "                 ",
            "   ____________  ",
            f"===(          {eye}> ",
            "    \\   /\\   /   ",
            "     \\ /  \\ /    ",
            "      v    v     ",
        ],
    ]

def fly_hawk(speed=0.1, eye="o", distance=35):
    """指定した速さ（speed）と目の見た目（eye）でタカを飛ばす"""
    frames = get_hawk_frames(eye)
    for pos in range(distance):
        lines = frames[pos % len(frames)]
        indent = " " * pos
        # 画面をクリアして左上に戻す
        print("\033[H\033[J", end="")
        print(f"speed={speed}, eye='{eye}'\n")
        for line in lines:
            print(indent + line)
        time.sleep(speed)

# --- 同じ引数に2通りの値を渡して違いを見せる ---

# 1回目: ゆっくり・通常の目で飛ぶ
fly_hawk(speed=0.15, eye="o")
time.sleep(0.8)

# 2回目: 高速・鋭い目つきで飛ぶ
fly_hawk(speed=0.05, eye="=")