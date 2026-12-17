import sys
import time


# 選んだ席からの距離で、手を上げ下げする範囲を決める
def flip(row, seat):
    new = []  # 全席の次のポーズ
    for i, up in enumerate(row, 1):
        if abs(i - seat) <= 1:
            up = not up  # 手を反転
        new.append(up)
    return new


# 1人につき7文字。腕の下に胴体と足を描く
def stage(row):

    # 真偽値を手の上げ下げに対応する文字に置き換える
    fans = []
    for up in row:
        fans.append("\\o/" if up else "_o_")
    return " ".join(fans)


def crowd(row, beat):

    # 1席を7文字にそろえると、頭・胴体・足がずれない
    heads = "".join(pose.center(7) for pose in stage(row).split())
    shirts = "".join("[#]".center(7) if up else " | ".center(7) for up in row)

    # 偶数と奇数の拍で、上げる足を交代する
    step = "/ >" if beat % 2 else "< \\"
    feet = "".join((step if up else "/ \\").center(7) for up in row)
    return [heads, shirts, feet]


# 49×5の空に、中心から広がる火花を3組描く
def sky(beat):
    pixels = [[" "] * 49 for y in range(5)]
    for center in [7, 24, 41]:

        # 打ち上げ位置ごとに花火のタイミングをずらす
        age = (beat + center) % 8
        if age < 3:
            pixels[4 - age][center] = "^"
        else:
            r = age - 2

            # 中心から8方向に火花を飛ばす
            for dx, dy in [(1,0), (-1,0), (0,1), (0,-1),
                           (1,1), (-1,1), (1,-1), (-1,-1)]:
                x = center + dx * r
                y = 2 + dy * ((r + 1) // 2)
                if 0 <= y < 5:
                    pixels[y][x] = "*" if r < 3 else "."
    return ["".join(line) for line in pixels]


def lights(beat):

    # 左の光を1行ずつずらし、右には左右反転した光を描く
    lines = []
    for y in range(5):
        x = 3 + y * (1 + (beat // 3) % 3)
        beam = (" " * x + "\\  \\").ljust(22)
        star = "  *  " if (beat + y) % 5 == 0 else "     "
        lines.append(beam + star + beam[::-1].replace("\\", "/"))
    return lines


# 拍に合わせて踊るDJとスピーカー。観客が増えると音量も上がる
def concert(row, beat):

    # 余りを使うと、3拍と4拍のパターンをループできる
    eyes = ["(-.-)", "(o.o)", "(^.^)", "(o.o)"][beat % 4]
    bass = ["(o)", "(@)", "(O)"][beat % 3]

    # True は1として数えられる。挙手が多いほど音量が上がる
    meter = ("=" * (2 * sum(row) + beat % 2)).ljust(15, ".")
    return ["[===]            /\\_/\\            [===]".center(49),
            f"[{bass}]            {eyes}            [{bass}]".center(49),
            f"{meter} [o]=== [o] {meter[::-1]}".center(49),
            "-" * 49] + crowd(row, beat)


# 全員の手が上がったら、波を左から右、右から左へ
def encore(beat):

    # 中心は0から6へ、次に6から0へ。12拍で1往復
    center = 6 - abs(beat % 12 - 6)
    row = [abs(i - center) <= 1 for i in range(7)]

    # 3往復が終わったら、最後は全員で手を上げる
    if beat >= 36:
        row = [True] * 7
    return sky(beat) + concert(row, beat)


# VS Codeのターミナルは色つき。Notebookでは同じ欄に描き直す
def show(lines):
    lines = [line.rstrip() for line in lines]
    if terminal:

        # 画面を消してカーソルを左上に戻し、次のコマを描く
        print("\033[2J\033[H", end="")
        for i, line in enumerate(lines):
            color = [96, 95, 93][(i // 3) % 3]
            print(f"\033[{color}m{line}\033[0m")
    else:
        if notebook:
            clear_output(wait=True)
        print("\n".join(lines), flush=True)


terminal = sys.stdout.isatty()
notebook = "ipykernel" in sys.modules
if notebook:
    from IPython.display import clear_output
if terminal and sys.platform == "win32":
    import os
    os.system("")  # Windowsターミナルで色を有効にする

# 最初は全員が手を下げている。以前の並びも残しておく
row = [False] * 7
history = []
while True:
    score = f"DJ NEKO  /  {sum(row)} of 7  /  {len(history)} moves"
    show([score.center(49)] + lights(len(history)) + concert(row, len(history)))
    if all(row):
        break
    print("".join(str(i).center(7) for i in range(1, 8)).rstrip())
    key = input("1〜7 / u 戻す / r リセット / q 終了 > ").strip()
    if key == "q":
        break

    # 最後に保存した並びを取り出すと、1手戻せる
    if key == "u" and history:
        row = history.pop()
    if key == "r":
        history = []
        row = [False] * 7
    if key in list("1234567"):

        # 変更前の状態を保存。flip は新しいリストを返す
        history.append(row)
        row = flip(row, int(key))
        if (terminal or notebook) and not all(row):
            for beat in range(5):
                show(lights(beat) + concert(row, beat))
                time.sleep(0.09)

if all(row):
    if terminal or notebook:

        # 40コマを約4.4秒で再生する。待ち時間で速さが変わる
        for beat in range(40):
            show(encore(beat))
            time.sleep(0.11)
    show(encore(39))
    print(f"ENCORE!  {len(history)} moves".center(49).rstrip())
