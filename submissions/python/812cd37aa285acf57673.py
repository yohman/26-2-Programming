# 作品名：東京駅へ到着！
# 氏名：福田 直生
# 実行コマンド：
#   python Naoki_ascii.py 2
#   python Naoki_ascii.py 5
# 引数の変化：1つ目の引数（rounds）の値を変えると、ローディングの周回数と電車の走行距離（コマ数）が変わります。

import sys
from time import sleep


# 1フレームの文字列を返す関数（引数で位置や見た目が変わる）
def make_train_frame(pos, track_width, train="[=E=]"):
    spaces_left = " " * pos
    spaces_right = " " * (track_width - pos - len(train))
    return f"|{spaces_left}{train}{spaces_right}|"


# 1行の文字列を返す関数（ローディング表示用）
def make_loading_frame(dots):
    return f"now loading{dots:<3}"


def main():
    # コマンドライン引数（省略時は 2）
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 2

    # 1. ローディング演出
    dots_list = [".", "..", "..."]
    for _ in range(rounds):
        for d in dots_list:
            print("\r" + make_loading_frame(d), end="", flush=True)
            sleep(0.25)

    print("\r完了            ", end="", flush=True)
    sleep(0.6)
    print("\r東京駅へ接近中...  ")

    # 2. 電車が到着して止まる演出（引数に応じて走行距離も変化）
    track_width = 15 + rounds * 5
    train = "[=[EEAEE]=]"
    positions = list(range(track_width - len(train), -1, -1))

    for i, pos in enumerate(positions):
        frame = make_train_frame(pos, track_width, train)
        print("\r" + frame, end="", flush=True)

        progress = i / max(len(positions) - 1, 1)
        sleep(0.18 if progress > 0.75 else 0.08 if progress > 0.45 else 0.04)

    print("\n東京駅に到着しました！")
    sleep(0.5)

    # 3. 東京駅AAの表示
    tokyo_station = [
        "          _.-''''-._          ",
        "        .'  TOKYO   '.        ",
        "  +----+---[======]---+----+  ",
        "  | [] |   |      |   | [] |  ",
        "  | [] |   |      |   | [] |  ",
        "==+====+===+======+===+====+==",
    ]

    for line in tokyo_station:
        print(line)
        sleep(0.12)


if __name__ == "__main__":
    main()