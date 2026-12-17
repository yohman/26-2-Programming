# 今日の相棒。入力例は「レポート 45」「もう無理」「次は？」「完了」「進捗」
# 気持ちを推測するルールは自分で書く。点数は相棒のテンション。
def mood(text, energy):

    # 言葉に合わせて気分を0〜4の範囲で動かす
    if "疲れ" in text or "無理" in text or "眠い" in text:
        return max(0, energy - 2)
    if "絶好調" in text or "やるぞ" in text:
        return min(4, energy + 2)
    if "休憩" in text:
        return 2

    # どの言葉にも当てはまらなければ、前の気分を保つ
    return energy


# 同じ課題でも、気分によって優先順位を変える
def suggest(tasks, energy):
    if not tasks:
        return None

    # 先頭が「分」のリストなので、min で最短の課題を選べる
    if energy <= 1:
        return min(tasks)
    if energy >= 3:
        return max(tasks)

    # 気分が普通なら登録順に進める
    return tasks[0]


def reply(tasks, energy):
    task = suggest(tasks, energy)
    if task is None:
        return "(^o^)/  残りゼロ。今日はここまで！"

    # 提案は同じ関数で選び、表情と口調を変える
    minutes, name = task
    if energy <= 1:
        voice = "(-_-)  休んでから、短いのを一つ。"
    elif energy >= 3:
        voice = "(*o*)9  今のうちに大物に挑戦！"
    else:
        voice = "(^_^)  いつものペースでいこう。"
    return f"{voice}\n次は {name}（{minutes}分）"


# 課題の数より、見積もった時間で達成度を測る
def progress(done, tasks):

    # 各課題の0番目に入っている分数だけを合計する
    finished = sum(item[0] for item in done)
    left = sum(item[0] for item in tasks)
    print(f"完了 {finished}分 / 残り {left}分")
    if plt is None or finished + left == 0:
        return

    # 円の内側を空けて、中央に達成率を表示する
    plt.figure(figsize=(3, 3))
    plt.pie([finished, left], startangle=90, counterclock=False,
            colors=["#2154ee", "#dae4fa"], wedgeprops={"width": 0.22})
    percent = finished / (finished + left)
    plt.text(0, 0, f"{percent:.0%}", ha="center", va="center", fontsize=28)
    plt.show()


# ライブラリがない場合も、会話と集計は続けられる
try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None
    print("グラフを使うには matplotlib を追加してください。")

# 未完了と完了を分けて覚える。最初の気分は普通
tasks, done = [], []
energy = 2
print("課題名 分（例：英単語 5） / もう無理 / 絶好調 / 休憩")
print("次は？ / 完了 / 進捗 / 一覧 / q で終了")
while True:
    text = input("> ").strip().replace("?", "？")
    if text == "q":
        break
    if text == "進捗":
        progress(done, tasks)
        continue
    if text == "一覧":
        for minutes, name in tasks:
            print(f"・{name}  {minutes}分")
        continue
    if text == "完了":
        task = suggest(tasks, energy)
        if task is None:
            print("まず課題を登録しよう。")
            continue

        # 提案した課題を完了リストに移し、気分を1上げる
        tasks.remove(task)
        done.append(task)
        print(task[1] + "、おつかれ！")
        energy = min(4, energy + 1)
    elif text != "次は？":

        # 右から一度だけ分割。途中に空白のある課題名も使える
        parts = text.rsplit(maxsplit=1)
        if len(parts) == 2 and parts[1].isdecimal():
            minutes = int(parts[1])
            if 1 <= minutes <= 1440:
                tasks.append([minutes, parts[0]])
                print(f"覚えた。残り{len(tasks)}件！")
            else:
                print("時間は1〜1440分で入力してね。")
            continue

        # 課題の登録ではない入力は、気分を表す言葉として読む
        energy = mood(text, energy)
    print(reply(tasks, energy))
