#作品名棒人間　
# 氏名中島悠樹　
# 実行コマンドharuki_ascii.py　
# rangeやsleepの数字を変えると距離や腕の振りの速さを変えられる
from time import sleep

human1 = [
    " O ",
    "/|\\",
    "/ \\"
]

human2 = [
    " O ",
    "\\|/",
    " /\\"
]

for i in range(10):
    print("\033[H\033[J", end="")

    if i % 2 == 0:
        human = human1
    else:
        human = human2

    for line in human:
        print(" " * i + line)

    sleep(0.1)