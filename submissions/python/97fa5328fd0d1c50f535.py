# 作品名：カウントダウン＆ロケット発射
# 氏名：栗田 大雅
# 実行コマンド（2通りの引数で動作が変わります）：
#   通常モード（ゆっくり・黄色の炎）：python3 taro_ascii.py normal
#   ターボモード（高速・赤色の炎）  ：python3 taro_ascii.py turbo
# どの値を変えると何が変わるか：
#   1. コマンドライン引数（第1引数）に "normal" と "turbo"（または任意の文字列）を渡すと、
#      関数 make_frame() の引数 mode が切り替わり、炎の色・噴射の見た目・上昇スピードが変わります。
#   2. コード内の max_height の値を変えると、ロケットが上昇する高さ（ループ回数）が変わります。

from sys import argv
from time import sleep

YELLOW = "\033[93m"
RED = "\033[91m"
CYAN = "\033[96m"
RESET = "\033[0m"


def make_frame(height, step, mode):
    """1コマ分のASCIIアート文字列を作って返す関数"""
    # mode の値によって、炎の色と形を変える
    if mode == "turbo":
        flame_color = RED
        flame = "  |||||  " if step % 2 == 0 else "  *****  "
    else:
        flame_color = YELLOW
        flame = "   |||   " if step % 2 == 0 else "   ...   "

    # height の値によって、ロケットの縦位置（下の余白行数）を変える
    sky_top = "\n" * max(0, 12 - height)
    sky_bottom = "\n" * height

    rocket = [
        f"{sky_top}      {CYAN}/\\{RESET}",
        f"     {CYAN}/  \\{RESET}",
        "    | ** |",
        "    | JP |",
        "   /|    |\\",
        "  /_|____|_\\",
        f"  {flame_color}{flame}{RESET}{sky_bottom}",
        "==============",
    ]
    return "\n".join(rocket)


def main():
    # コマンドライン引数を受け取る（省略時は "normal" にする）
    mode = argv[1] if len(argv) > 1 else "normal"
    wait_time = 0.08 if mode == "turbo" else 0.20
    max_height = 12

    try:
        # 画面をクリアしてカーソルを左上へ移動
        print("\033[2J", end="")

        # for ループで1コマずつ関数を呼び出して描画する
        for step in range(max_height + 1):
            frame = make_frame(height=step, step=step, mode=mode)
            print("\033[H" + frame, end="", flush=True)
            sleep(wait_time)

        print(f"\n発射成功！（モード: {mode}）")
    except KeyboardInterrupt:
        print("\n中断しました。")


if __name__ == "__main__":
    main()