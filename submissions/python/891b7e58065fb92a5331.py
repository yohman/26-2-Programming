# 作品名: 夜空を駆ける流れ星
# 氏名: 田上達貴
# 実行コマンド: python tatsuki_ascii.py
# どの値を変えると何が変わるか:
#   draw_line関数の第1引数(space_count)を変えると星の横位置（左からのスペース数）が変わり、
#   第2引数(symbol)を変えると表示される星や光の記号が変わります。

import time

# 1行分を描く関数
def draw_line(space_count, symbol):
    print(" " * space_count + symbol)

# forループで関数を呼び出し、同じ引数に2通り以上の値（位置と記号）を渡す
for i in range(10):
    if i < 4:
        # 最初は小さな光（記号 "."）が斜めに移動
        draw_line(i * 2, ".")
    elif i < 8:
        # 途中で輝きが増す（記号 "*"）
        draw_line(i * 2, "*")
    else:
        # 最後に大きな流れ星になる（記号 "★"）
        draw_line(i * 2, "★")
    time.sleep(0.15)