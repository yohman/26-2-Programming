// 作品名: 顔ルーレット ・氏名: 杉浦琉生 ・実行コマンド: python ryuusei_ascii.py
from time import sleep
import random
import threading
import msvcrt


eyes = [" ・ ・ ", " ◎ ◎ ", " × × ", " ^ ^ ", " ★ ★ "]
noses = ["  ^  ", "  <  ", "  .  ", "  c  "]
mouths = ["  ︶  ", "  へ  ", "  3  ", "  ω  "]

def roulette(items):
    result = ""
    stop = False

    print("ENTERでストップ！")

    while not stop:
        result = random.choice(items)
        print("\r" + result + "     ", end="", flush=True)

        # ENTERが押されたか確認
        if msvcrt.kbhit():
            key = msvcrt.getch()
            if key == b'\r':
                stop = True

        sleep(0.05)

    print("\n")
    return result


print("=== 顔ルーレット ===\n")

print("目：")
eye = roulette(eyes)

print("鼻：")
nose = roulette(noses)

print("口：")
mouth = roulette(mouths)

print("===== 完成！ =====")
print("   " + eye)
print("   " + nose)
print("   " + mouth)
print("==================")
