# 作品名：夜空のASCII花火フェスティバル
# 氏名：三橋 龍之輔
# 実行コマンド：python week10/ryunosuke_ascii.py
# ※ week10フォルダ内で実行する場合：python ryunosuke_ascii.py
# 変化する引数：firework_frame(power, ...) の power
# power=1：小さな花火（小さく広がる）
# power=2：大きな花火（広く広がり、色も増える）
# forループでロケットの上昇・花火の拡大を1コマずつ表示する。
# 標準ライブラリだけで動作。VS Codeの「ターミナル」で実行する。

import math
import os
import sys
import time

WIDTH = 78
HEIGHT = 24
RESET = "\033[0m"
COLORS = ["\033[95m", "\033[96m", "\033[93m", "\033[92m", "\033[91m", "\033[94m"]
DIM = "\033[90m"
WHITE = "\033[97m"


def enable_windows_colors():
    """Windowsのターミナルで色と画面の書き換えを使えるようにする。"""
    if os.name != "nt":
        return
    try:
        import ctypes
        kernel = ctypes.windll.kernel32
        handle = kernel.GetStdHandle(-11)
        mode = ctypes.c_uint()
        if kernel.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel.SetConsoleMode(handle, mode.value | 0x0004)
    except Exception:
        pass


def draw_background(chars, inks):
    """毎コマ共通の星空・月・街を描く。"""
    def dot(x, y, ch, color):
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            chars[y][x] = ch
            inks[y][x] = color

    for x, y in [(5, 5), (12, 8), (29, 4), (48, 6), (71, 11), (3, 14),
                 (63, 3), (36, 15), (55, 16), (17, 13), (72, 4)]:
        dot(x, y, "+", DIM)

    for y, line in enumerate(["  .--.", " ( OO )", "  '--'"]):
        for j, ch in enumerate(line):
            if ch != " ":
                dot(65 + j, y + 5, ch, WHITE)

    # ビルの影と窓
    for x0, width, height in [(0, 8, 4), (9, 7, 6), (17, 9, 3),
                              (27, 8, 5), (36, 7, 3), (44, 9, 6),
                              (54, 8, 4), (63, 6, 5), (70, 8, 3)]:
        top = HEIGHT - height
        for y in range(top, HEIGHT):
            for x in range(x0, min(x0 + width, WIDTH)):
                ch = "#" if y == top or x in (x0, x0 + width - 1) else "|"
                if y > top and y % 2 == 0 and (x - x0) % 3 == 1:
                    ch = "o"
                dot(x, y, ch, "\033[34m" if ch != "o" else "\033[93m")
    for x in range(WIDTH):
        dot(x, HEIGHT - 1, "=", "\033[94m")


def firework_frame(power, step, positions, phase="burst"):
    """花火の1コマを作る。powerを1/2にするとサイズ・色が変わる。"""
    chars = [[" " for _ in range(WIDTH)] for _ in range(HEIGHT)]
    inks = [[RESET for _ in range(WIDTH)] for _ in range(HEIGHT)]
    draw_background(chars, inks)

    def put(x, y, ch, color=WHITE):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < WIDTH and 2 <= y < HEIGHT - 1:
            chars[y][x] = ch
            inks[y][x] = color

    palette = COLORS if power == 2 else [COLORS[2], COLORS[4]]
    for index, (cx, cy) in enumerate(positions):
        color = palette[index % len(palette)]
        if phase == "launch":
            # 地上から空へ上昇するロケットと炎
            y = (HEIGHT - 7) - ((HEIGHT - 7) - cy) * step / 10
            put(cx, y, "^", color)
            put(cx, y + 1, "|", WHITE)
            put(cx, y + 2, ":", COLORS[2])
            put(cx, y + 3, ".", COLORS[4])
        else:
            radius = step
            rays = 24 if power == 2 else 12
            for n in range(rays):
                a = 2 * math.pi * n / rays
                ink = palette[(n + index) % len(palette)]
                x = cx + math.cos(a) * radius * 1.65
                y = cy + math.sin(a) * radius * 0.82
                put(x, y, "*" if n % 3 else "O", ink)
                if radius > 2:
                    put(cx + math.cos(a) * (radius - 2) * 1.65,
                        cy + math.sin(a) * (radius - 2) * 0.82, "+", ink)
                if radius > 4:
                    put(cx + math.cos(a) * (radius - 4) * 1.65,
                        cy + math.sin(a) * (radius - 4) * 0.82, ".", DIM)
            put(cx, cy, "@", WHITE)

    # 最初の2行は説明。画面の描画範囲の中にあるので毎コマ見える。
    title = "***  A S C I I   F I R E W O R K S   F E S T I V A L  ***"
    status = f"  ENGINE POWER: {power}   |   {'ROCKET LAUNCH' if phase == 'launch' else 'COLORFUL FIREWORKS'}   |   FRAME: {step:02d}"
    for row, label in enumerate((title, status)):
        for x, ch in enumerate(label[:WIDTH]):
            chars[row][x] = ch
            inks[row][x] = COLORS[1] if row == 0 else WHITE

    # 連続する同色文字をまとめて出力する（Windowsでも軽く動く）。
    lines = []
    for chars_row, inks_row in zip(chars, inks):
        buffer = []
        current = None
        for ch, ink in zip(chars_row, inks_row):
            if USE_COLOR and ink != current:
                buffer.append(ink)
                current = ink
            buffer.append(ch)
        if USE_COLOR:
            buffer.append(RESET)
        lines.append("".join(buffer).rstrip())
    return "\n".join(lines)


def show(frame):
    """ターミナルの同じ場所を書き換え、パラパラ漫画のように見せる。"""
    if ANIMATE:
        sys.stdout.write("\033[H\033[2J" + frame + "\n")
    else:
        sys.stdout.write(frame + "\n")
    sys.stdout.flush()


def launch_show(mode):
    """選んだモードで、ロケット上昇→花火を繰り返し描く。"""
    if mode == "1":
        power, positions, max_radius, label = 1, [(37, 9)], 5, "SMALL FIREWORK"
    elif mode == "2":
        power, positions, max_radius, label = 2, [(37, 9)], 9, "BIG RAINBOW FIREWORK"
    else:
        power, positions, max_radius, label = 2, [(19, 8), (39, 10), (59, 8)], 8, "GRAND FINALE"

    if ANIMATE:
        for step in range(11):
            show(firework_frame(power, step, positions, "launch"))
            time.sleep(0.075)
        for step in range(1, max_radius + 1):
            show(firework_frame(power, step, positions, "burst"))
            time.sleep(0.16)
    # 最後に最大サイズの花火を残す。実行が終わっても見える。
    show(firework_frame(power, max_radius, positions, "burst"))
    print(f"\n  >>> {label} COMPLETE! <<<")
    print("  花火が完成しました。1は小さな花火、2は大きな花火です。")
    print("  同じ関数 firework_frame() の power を1または2に変更しています。")


def main():
    print("  ASCII FIREWORKS FESTIVAL")
    print("  花火が打ち上がります。終わったら番号で別の花火も選べます。\n")

    # 起動すると自動で1回披露。見終わった後に番号で別モードも選べる。
    launch_show("2")

    if not sys.stdin.isatty():
        return
    while True:
        print("\n  [1] 小さな花火  [2] 大きな虹色花火  [3] 3連発フィナーレ")
        print("  [0] 終了")
        try:
            choice = input("  番号を入力してEnterを押してください > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  ご覧いただきありがとうございました！")
            break
        if choice == "0":
            print("  ご覧いただきありがとうございました！")
            break
        if choice in {"1", "2", "3"}:
            launch_show(choice)
        else:
            print("  1、2、3、0のいずれかを入力してください。")


if __name__ == "__main__":
    enable_windows_colors()
    ANIMATE = sys.stdout.isatty()
    USE_COLOR = ANIMATE
    try:
        main()
    except KeyboardInterrupt:
        print("\n  花火ショーを終了しました。")
