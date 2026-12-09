#作品名：ガイアメモリ・マキシマムドライブ再現　(出典；劇場版　仮面ライダーダブル　AtoZ運命のガイアメモリ)
#名前：小林凛太郎
#実行コマンド：python rintaro_ascii.py
#どの値を変えると何が変わるか  1.syの中身を変えることで好きな文字が左右ランダムに流れる。2.sleep(0.5) の「0.5」を変えると、文字が切り替わるスピードが変わる。

from time import sleep
import random

sy = ["ACCEL", "BIRD", "CYCLONE", "DUMMY","FANG","GENE","HEAT","ICEAGE","JOKER","KEY","LUNA","METAL","NASCA","OCEAN","PUPPETEER","QUEEN","ROCKET","SKULL","TRIGGER","UNICORN","VIOLENCE","WEATHER","XTREME","YESTERDAY"]

random.shuffle(sy)

llist = sy[12:]#「:」で左右を分けることができる。
rlist = sy[:12]

print("\r" +"       "+"ZONE", end="",flush=True)
sleep(0.5)
print("\r" +"    "+"MAXIMUMDRIVE", end="", flush=True)
sleep(4)
print("\r" + "                           ", end="", flush=True)

# ▼ 1つ目の[]用（左に出す def：中身は元の3行そのまま）
def show_l(sy):
    print("\r" + sy, end="", flush=True)
    sleep(0.5)
    print("\r" + "                           ", end="", flush=True)

# ▼ 2つ目の[]用（右に出す def：前に空白を足して右にずらす）
def show_r(sy):
    print("\r" + "              " + sy, end="", flush=True)
    sleep(0.5)
    print("\r" + "                           ", end="", flush=True)
    
# 4つの記号を3周。1コマずつ同じ場所に上書きする
for lr in range(12):
  show_l(llist[lr])  
  show_r(rlist[lr])  

sleep(1)
print("\r" +"       "+"ETERNAL", flush=True)
sleep(1)
print()
print("=========================================")
print("M   M   A   X   X III M   M U   U M   M")
print("MM MM  A A   X X   I  MM MM U   U MM MM")
print("M M M AAAAA   X    I  M M M U   U M M M")
print("M   M A   A  X X   I  M   M U   U M   M")
print("M   M A   A X   X III M   M  UUU  M   M")
print()
print("DDDD  RRRR  III V   V EEEEE !!")
print("D   D R   R  I  V   V E     !!")
print("D   D RRRR   I  V   V EEEE  !!")
print("D   D R  R   I   V V  E       ")
print("DDDD  R   R III   V   EEEEE !!")
print("=========================================")