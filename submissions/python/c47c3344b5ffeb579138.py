# 作品名: ランダム顔メーカー
# 氏名: 神郡 正稀
# 実行コマンド: python3 masaki_ascii.py
# どの値を変えると何が変わるか:
#   - draw_face() の引数 hair, eyes, nose, mouth に異なる文字列を渡すことで、顔の見た目が変わります。
#   パーツlistに新たなパーツを与えることで、その顔パーツが抽選されるようになります。

import random

def draw_face(hair, eyes, nose, mouth):
    """顔を描く関数"""
    print(hair)
    print(eyes)
    print(nose)
    print(mouth)
    print(" \\_____/ ")
    print()

# 各パーツのバリエーション
hair_list = [
    " /////// ",
    " /// \\\\\\ ",
    " ~~~~~~~ ",
    " _______ ",
    " (#####) ",
]

eyes_list = [
    "| o   o |",
    "| >   < |",
    "| -   - |",
    "| @   @ |",
    "| ^   ^ |",
]

nose_list = [
    "|   ^   |",
    "|   L   |",
    "|   o   |",
    "|   |   |",
    "|   ”   |",
]

mouth_list = [
    "|  ___  |",
    "| \\___/ |",
    "|  ---  |",
    "|   o   |",
    "|  ~~~  |",
]

face_count = 2  # 数字を変えれば生成される顔の数が変わります。

# for ループで1コマずつ呼び出し、同じ引数にランダムで異なる値を渡す
for i in range(face_count):
    print(f"{i + 1}個目の顔を生成しました！")
    selected_hair = random.choice(hair_list)
    selected_eyes = random.choice(eyes_list)
    selected_nose = random.choice(nose_list)
    selected_mouth = random.choice(mouth_list)

    draw_face(selected_hair, selected_eyes, selected_nose, selected_mouth)
print("お気に入りの顔はありましたか？")