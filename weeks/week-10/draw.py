from sys import argv

# 記号の前に空白を足して、1コマを作る
def draw(symbol, position):
    return " " * position + symbol

# ファイル名・記号・位置の3つ。位置は0以上の整数
if len(argv) == 3 and argv[2].isdecimal():
    symbol = argv[1]
    position = int(argv[2])
    print(draw(symbol, position))
else:
    print('Usage: python draw.py "*" 4')
