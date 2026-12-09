# 作品名：ぐんぐん育つブロッコリーの冒険
# 氏名：原田琉太
# 実行コマンド：python ryuta_ascii.py
# 変える値：egaku(takasa, x, scene) の takasa は大きさ、x は左右の位置、
#           scene は背景と台詞を変えます。
#           sleep(0.18) などの数字を変えるとアニメーションの速さが変わります。
# 見どころ：芽が育ち、右へ歩いてゴールすると星空と台詞に切り替わります。

from time import sleep
import sys

# 授業で作ったブロッコリーの房の配置を使用
# （中心からの横位置、縦位置、房の横幅、縦幅）
burokorri = [
    (-21,  2,  9, 5), (-18, -3, 10, 6),
    ( -8, -6, 11, 6), (  3, -7, 11, 6),
    ( 14, -5, 10, 6), ( 22, -1, 10, 6),
    ( 23,  4,  8, 5), ( 12,  5, 11, 6),
    ( -1,  6, 12, 6), (-14,  6, 10, 5),
]

幅 = 82
高さ = 28
地面 = 25

色コード = {
    "明": "\033[92m", "緑": "\033[32m",
    "濃": "\033[38;5;28m", "茎": "\033[38;5;107m",
    "戻": "\033[0m",
}


def haikei(scene):
    """発展機能1：昼とゴール後の背景を別々に作る。"""
    絵 = [[" " for _ in range(幅)] for _ in range(高さ)]
    色分け = [["" for _ in range(幅)] for _ in range(高さ)]

    # 地面と草
    for x in range(幅):
        絵[地面 + 1][x] = "="
        if x % 9 == 0:
            絵[地面][x] = "'"

    if scene == "goal":
        # 端に着いたら夜空に切り替わる
        for x, y in [(7, 3), (19, 5), (34, 2), (49, 4), (66, 2), (76, 5)]:
            絵[y][x] = "*"
        for i, ch in enumerate("*** CONGRATULATIONS! ***"):
            絵[1][i + 25] = ch
    else:
        for i, ch in enumerate("\\  |  /"):
            絵[2][i + 62] = ch
        for i, ch in enumerate("-- O --"):
            絵[3][i + 62] = ch
        for i, ch in enumerate("/  |  \\"):
            絵[4][i + 62] = ch
        for i, ch in enumerate("GOAL"):
            絵[23][i + 76] = ch

    return 絵, 色分け


def broccoli(takasa, x, 絵, 色分け):
    """発展機能2：ブロッコリーだけを描き、成長と横移動を変える。"""
    takasa = max(1, min(12, takasa))
    成長 = takasa / 12
    拡大 = 0.12 + 成長 * 0.88

    def 点(px, py, 文字, 種類):
        if 0 <= px < 幅 and 0 <= py < 高さ:
            絵[py][px] = 文字
            色分け[py][px] = 種類

    # 1段階目：茎を伸ばし、枝分かれさせる
    茎の高さ = 2 + int(成長 * 10)
    太さ = 1 + int(成長 * 2)
    for y in range(地面 - 茎の高さ, 地面 + 1):
        for px in range(x - 太さ, x + 太さ + 1):
            文字 = "/" if px == x - 太さ else "\\" if px == x + 太さ else "|"
            if px == x and y % 3 == 0:
                文字 = ":"
            点(px, y, 文字, "茎")

    for 方向 in (-1, 1):
        for i in range(1, 8):
            px = x + int(方向 * i * 成長 * 1.6)
            py = 地面 - 茎の高さ + int(i * 成長 * 0.6)
            点(px, py, "/" if 方向 == -1 else "\\", "茎")

    # 2段階目：元の房を重ねて葉を大きくする
    葉の中心 = 地面 - 4 - int(成長 * 7)
    for 番号, (横, 縦, 横幅, 縦幅) in enumerate(burokorri):
        cx = x + int(横 * 拡大 * 0.8)
        cy = 葉の中心 + int(縦 * 拡大 * 0.8)
        rx = max(1, int(横幅 * 拡大 * 0.8))
        ry = max(1, int(縦幅 * 拡大 * 0.8))

        for py in range(cy - ry - 1, cy + ry + 2):
            for px in range(cx - rx - 1, cx + rx + 2):
                dx = (px - cx) / rx
                dy = (py - cy) / ry
                でこぼこ = ((px * 7 + py * 13 + 番号 * 5) % 11 - 5) * 0.018
                if dx * dx + dy * dy <= 1 + でこぼこ:
                    模様 = (px * 17 + py * 23 + px * py + 番号 * 11) % 17
                    文字 = "@" if 模様 < 6 else "#" if 模様 < 11 else "o" if 模様 < 15 else "."
                    種類 = "明" if py < cy - 1 else "濃" if py > cy + 1 else "緑"
                    点(px, py, 文字, 種類)

    return 絵, 色分け


def egaku(takasa, x, scene):
    """課題のメイン関数：引数によって変わる1フレームの文字列を返す。"""
    絵, 色分け = haikei(scene)
    絵, 色分け = broccoli(takasa, x, 絵, 色分け)

    カラー表示 = sys.stdout.isatty()
    行一覧 = []
    for y in range(高さ):
        行 = ""
        前の色 = ""
        for px in range(幅):
            種類 = 色分け[y][px]
            if カラー表示 and 種類 != 前の色:
                行 += 色コード[種類] if 種類 else 色コード["戻"]
            行 += 絵[y][px]
            前の色 = 種類
        if カラー表示:
            行 += 色コード["戻"]
        行一覧.append(行.rstrip())

    if scene == "grow":
        台詞 = f"I'm burokorii! Growing... {takasa}/12"
    elif scene == "walk":
        台詞 = "I'm burokorii! Let's go to the goal!"
    else:
        台詞 = "GOAL! I grew up and made it!"

    return "\n".join(行一覧) + "\n" + 台詞


def 表示(文字列):
    """ターミナルなら同じ場所に描き直す。"""
    if sys.stdout.isatty():
        print("\033[2J\033[H" + 文字列, flush=True)
    else:
        print(文字列 + "\n" + "-" * 40, flush=True)


if __name__ == "__main__":
    # forで同じ引数takasaを1～12に変えて成長させる
    for takasa in range(1, 13):
        表示(egaku(takasa, 28, "grow"))
        sleep(0.18)

    # 発展：背景はそのまま、ブロッコリーだけを右に移動
    for x in list(range(28, 55, 3)) + [54]:
        表示(egaku(12, x, "walk"))
        sleep(0.13)

    # 端に着いたら、背景と台詞を切り替える
    表示(egaku(12, 54, "goal"))
    sleep(0.6)
    print("\nブロッコリーの冒険、おしまい！")
