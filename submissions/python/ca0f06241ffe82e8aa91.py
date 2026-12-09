import time
import shutil
import sys
import unicodedata

aa = r"""
＜￣｀ヽ、　　　　　　　／￣＞   
　ゝ、　　＼　／⌒ヽ,ノ 　/´   
　　　ゝ、　`（ ´･ω･)／  
　　 　　>　 　 　,ノ    
　　　　　∠_,,,/´”
　　　　／￣￣￣＼
　　　/ ＿＿ ＿＿亅
　　 /  ＞ ⌒　⌒｜
　　｜/　  (･) (･)｜
　　(6 ――○-○-｜
　　｜　　　つ  ｜
　　｜　　＿＿_)/
　　 ＼　(＿／  /　ええー！
　　 ／＼＿＿／
　　/　 ＼ロ/
　 / /　　Ｖ||
　/_/　　 ｜||
⊂ﾆu＼＿_／L|⊃
　　｜　 / /
　　｜　/ /
　　｜ / /
　　(ﾆフフ
"""

# 全角・半角を考慮した文字幅
def display_width(text):
    return sum(
        2 if unicodedata.east_asian_width(c) in ("F", "W")
        else 1
        for c in text
    )

lines = aa.strip("\n").splitlines()
width = max(display_width(line) for line in lines)

x = 0
direction = 1
speed = 0.03

try:
    # 画面を初期化してカーソルを非表示
    print("\033[2J\033[?25l", end="", flush=True)

    while True:
        screen = shutil.get_terminal_size().columns - 1
        limit = max(0, screen - width)

        x = min(max(x, 0), limit)

        # AA全体を移動
        frame = "\033[H"

        for line in lines:
            frame += " " * x + line + "\033[K\n"

        sys.stdout.write(frame)
        sys.stdout.flush()

        # 左右の端で折り返す
        if limit > 0:
            if x >= limit:
                direction = -1
            elif x <= 0:
                direction = 1

            x += direction

        time.sleep(speed)

except KeyboardInterrupt:
    print("\n終了！")

finally:
    print("\033[?25h", end="", flush=True)