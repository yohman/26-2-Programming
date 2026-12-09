# 作品名: スライムの行進
# 氏名: 小泉 流駆
# 実行コマンド: python riku_ascii.py
# 引数の説明:
#   mode="normal" のときは通常のスライム(・o・)がゆっくり進み、
#   mode="king" のときはキングスライム風【・▽・】が速く進みます。

import os
import time


def move_slime(mode="normal", steps=20):
    # 引数 mode によって見た目（2コマのアニメーション）とスピードを変える
    if mode == "king":
        frames = ["【・▽・】", "【 ・▽・ 】"]
        wait = 0.08
    else:
        frames = ["(・o・)", "( ・o・ )"]
        wait = 0.15

    for i in range(steps):
        # 画面をクリア（Windowsはcls、Macはclear）
        os.system("cls" if os.name == "nt" else "clear")

        # 交互に形を切り替えてぷるぷるさせる
        slime = frames[i % 2]
        # 左側のスペースを増やして右へ移動させる
        print(" " * i + slime)

        time.sleep(wait)


# 同じ引数(mode)に2通りの値を渡して違いを見せる
move_slime(mode="normal")
time.sleep(0.5)
move_slime(mode="king")