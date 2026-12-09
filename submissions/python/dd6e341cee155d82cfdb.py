# 作品名：星が流れる夜空
# 氏名：Minato
# 実行コマンド：python minato_ascii.py
# 変化させる値：draw_frame() の position
# position が小さいと星は左側、大きいと右側に表示されます。
# for ループで position を変えながら呼び出すことで、星が右へ流れるアニメーションになります。

import time


def draw_frame(position):
    """position の位置に星を描いた1コマを表示する。"""
    width = 40
    sky = [" " * width for _ in range(6)]

    # 星の位置を画面内に収める
    position = position % width
    row = 2

    line = list(sky[row])
    line[position] = "*"
    sky[row] = "".join(line)

    print("+------------------------------------------+")
    for line in sky:
        print("|" + line + "|")
    print("+------------------------------------------+")
    print("              STARRY NIGHT")


def main():
    # 同じ引数 position に異なる値を渡し、星の位置を変える
    for position in range(40):
        # 画面を消して、次のコマを表示する
        print("\033[H\033[J", end="")
        draw_frame(position)
        time.sleep(0.08)


if __name__ == "__main__":
    main()
