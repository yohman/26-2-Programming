# 作品名：おさんぽ犬
# 氏名：芳賀慶次
# 実行コマンド：python keiji_ascii.py
# 変える値：
#   position を変えると、犬の表示位置が左右に動きます。
#   tail を変えると、しっぽの表示が変わります。

def draw_dog(position, tail):
    space = " " * position
    print(space + r" / \__")
    print(space + r"(    @\___")
    print(space + r" /         O")
    print(space + r"/   (_____/")
    print(space + r"/_____/   ")
    print(space + tail)

# forループで位置としっぽを変えながら、犬を3回描きます。
for position, tail in [(0, "  しっぽ：ふりふり"), (4, "  しっぽ：ぴん！"), (8, "  しっぽ：ふりふり")]:
    draw_dog(position, tail)
    print()
