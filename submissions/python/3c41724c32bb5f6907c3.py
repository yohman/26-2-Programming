import time
import os

def clear():
    os.system("cls" if os.name == "nt" else "clear")

texts = ["お前ってアレだよな…", "サバンナじゃ真っ先に", "死ぬタイプだよな"]

def draw(face, shown):
    print("　　　 ∧＿∧")
    print(f"　　　 （　{face}）　{shown[0]}")
    print(f"　　　 （　　　　）　{shown[1]}")
    print(f"　　　 ｜ ｜　|　　{shown[2]}")
    print("　　　 （_＿）＿）")

shown = ["", "", ""]
face = "・∀・"

# セリフを1文字ずつ表示
for i, line in enumerate(texts):
    for ch in line:
        shown[i] += ch
        clear()
        draw(face, shown)
        time.sleep(0.1)
    time.sleep(0.5)

# まばたき
for _ in range(3):
    clear()
    draw("－∀－", shown)
    time.sleep(0.2)
    clear()
    draw("・∀・", shown)
    time.sleep(0.6)