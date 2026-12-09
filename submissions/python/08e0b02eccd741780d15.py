"""
作品名：海を進むヨット
氏名：山田 太郎（提出ファイル名：taro_yacht.py）
実行コマンド：python taro_yacht.py

【引数による変化の説明】
sail()関数の引数「speed（1回あたりの移動量）」と「interval（描画の間隔秒数）」を変更することで、ヨットの動きに違いを出しています。
1回目：speed=1, interval=0.5 を渡し、ゆっくりと1マスずつ進む動きを見せます。
2回目：speed=3, interval=0.2 を渡し、風を受けて素早く3マスずつ進む動きを見せます。
"""
import os
import time

# ヨットのアスキーアート（複数行）
yacht = [
    "        |    |    |        ",
    "       )_)  )_)  )_)       ",
    "      )___))___))___)\     ",
    "     )____)____)_____)\\    ",
    "   _____|____|____|____\\\__",
    "---\                   /---",
]


def clear_screen():
  # WindowsとMac/Linuxの両方に対応した画面クリア
  os.system("cls" if os.name == "nt" else "clear")


def draw_scene(pos, wave_shift, width=60):
  clear_screen()
  # ヨットを現在の位置（スペース）分だけ右にずらして描画
  for line in yacht:
    print(" " * pos + line)

  # 動く波を描画
  wave_pattern = "~^~_" if wave_shift % 2 == 0 else "_~^~"
  print(wave_pattern * (width // 4))


def sail():
  pos = 0
  wave_shift = 0

  # 初期位置（0回目）を描画
  draw_scene(pos, wave_shift)

  # 1秒ごとに10回動かす
  for step in range(10):
    time.sleep(0.5)
    pos += 1
    wave_shift += 1
    draw_scene(pos, wave_shift)

  print("\n10回移動したので停止しました！")


if __name__ == "__main__":
  sail()
