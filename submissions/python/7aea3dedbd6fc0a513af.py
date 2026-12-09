# 作品名: Event Car
# 氏名: 大策
#
# 実行例
# python daisaku_ascii.py 5
# python daisaku_ascii.py 15
#
# 数字が大きいほど車が長く走る

from sys import argv
from time import sleep
from os import system


def frame(position, wheel):
      return (
        "🌳 " * 10 + "\n"
        + " " * position + " ______" + "\n"
        + " " * position + "/|_||_\\`.__" + "\n"
        + " " * position + "(   _    _ _\\" + "\n"
        + " " * position + "=`-(_)--(_)-'"
    )


steps = 10

if len(argv) > 1:
    steps = int(argv[1])

wheels = ["o", "O"]

for position in range(steps):
    system("cls")  # Windowsで画面を消す

    wheel = wheels[position % 2]

    print(frame(position, wheel))

    sleep(0.15)

print("\n🚗 到着しました！")