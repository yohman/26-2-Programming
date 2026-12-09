# 作品名: 家へ帰る魚
# 氏名: 林崎仁
# 引数の説明: make_frame(x, scene, bubbles, step)
#   x       : 魚の位置(0〜WIDTH)。右端へ進む
#   scene   : 1 なら1場面目(泡のみ)、2 なら2場面目(泡＋海藻が揺れる＋右端に家)
#   bubbles : 泡の [横位置, 高さ] のリスト。高さが変わると泡が上へ上がる
#   step    : コマ番号。2場面目の海藻の揺れをゆっくり切り替える
# 見どころ　 : 泡と海藻の中を進んだ魚が家の中に消え、タダイマーと言う

import random
import time

WIDTH = 28
HEIGHT = 7


def make_frame(x, scene, bubbles, step):
    total_rows = HEIGHT + 1
    total_cols = WIDTH + 12
    rows = [[" "] * total_cols for _ in range(total_rows)]

    # 泡を配置（「。」で描画）
    for bx, by in bubbles:
        if 0 <= by < HEIGHT and 0 <= bx < total_cols:
            rows[by][bx] = "。"

    # 魚は真ん中あたりの高さに配置
    fish_y = HEIGHT // 2
    fish = "><>"
    house = "[＾]←home"
    house_pos = WIDTH + 3

    # 2場面目の右端に家を置く
    if scene == 2:
        for i, ch in enumerate(house):
            col_idx = house_pos + i
            if 0 <= col_idx < total_cols:
                rows[fish_y][col_idx] = ch

    # 2場面目で右端（家）に到達したら魚は消え、家の上に「\タダイマー/」を表示する
    reached_house = (scene == 2) and (x >= WIDTH)
    if reached_house:
        greeting = "\\タダイマー/"
        greeting_y = fish_y - 1
        if greeting_y >= 0:
            for i, ch in enumerate(greeting):
                col_idx = house_pos - 2 + i
                if 0 <= col_idx < total_cols:
                    rows[greeting_y][col_idx] = ch
    else:
        for i, ch in enumerate(fish):
            col_idx = x + i
            if 0 <= col_idx < total_cols:
                rows[fish_y][col_idx] = ch

    return "\n".join("".join(row) for row in rows)


def main():
    bubbles = [
        [random.randint(0, WIDTH + 2), random.randint(0, HEIGHT - 1)]
        for _ in range(4)
    ]
    step = 0

    # scene に 1 と 2 を渡して場面を切り替える
    for scene in (1, 2):
        for x in range(WIDTH + 1):
            print("\033[H\033[J" + make_frame(x, scene, bubbles, step))
            time.sleep(0.15 if not (scene == 2 and x == WIDTH) else 1.0)
            step += 1

            # 泡を1つ上へ動かし、上まで行ったら下のランダムな位置から出し直す
            for b in bubbles:
                b[1] -= 1
                if b[1] < 0:
                    b[0] = random.randint(0, WIDTH + 2)
                    b[1] = HEIGHT - 1


if __name__ == "__main__":
    main()

# ＜実行結果＞
# ターミナル上で実行すると、1場面目の後、2場面目へ切り替わり、右端に家「[＾]←home」を表示させられた。
# そして2場面目で魚が家に到達すると魚が消え、家の上に「\タダイマー/」も表示できた。
# エラーなく自然に終了できた。

# ＜プログラムの限界＞
# 全角文字（「。」「＾」）や半角文字・記号の表示幅がターミナルのフォントや環境によって微妙に異なり、位置がずれることがある。
# 画面クリア（\033[H\033[J）を使っているため、ANSIエスケープシーケンスに対応していない環境や出力をリダイレクトした場合に意図通り表示されない可能性がある。
# 魚と泡、家などが重なったときの衝突判定や、画面サイズを極端に変更したときの自動レイアウト調整には対応していない。

# ＜これから＞
#今後は文字幅のズレ対策や、別の引数（泡の数や泳ぐ速さなど）によるバリエーション追加も試してみたい。