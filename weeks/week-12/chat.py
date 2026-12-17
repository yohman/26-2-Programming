# 終わった課題は「残り」から「完了」に移す
def reply(msg, tasks, done):
    if msg == "次は？":
        if tasks:
            return "まずは " + tasks[0]
        return "もうないよ。寝よう。"
    if msg == "完了":
        if not tasks:
            return "何を終えたの？"
        done.append(tasks.pop(0))
        return done[-1] + "、おつかれ！"
    tasks.append(msg)
    return f"覚えた。残り{len(tasks)}件！"


# 2つのリストの長さが、そのまま円の大きさの比になる
def progress(done, tasks):
    sizes = [len(done), len(tasks)]
    total = sum(sizes)
    if total == 0:
        return
    plt.figure(figsize=(3, 3))
    plt.pie(sizes, startangle=90, counterclock=False,
            colors=["#2154ee", "#e1e9fa"],
            wedgeprops={"width": 0.22})
    label = f"{len(done)} / {total}"
    plt.text(0, 0, label, ha="center", va="center",
             fontsize=25, color="#152543")
    plt.show()


# グラフがなくても、会話はできる
try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None
    print("グラフを使うには matplotlib を追加してください。")

tasks = []
done = []
print("課題名 / 次は？ / 完了 / 進捗 / q で終了")
while True:
    text = input("> ").strip().replace("?", "？")
    if text == "q":
        break
    if text == "進捗":
        print(f"完了 {len(done)}件　残り {len(tasks)}件")
        if plt is not None:
            progress(done, tasks)
    elif text:
        print(reply(text, tasks, done))
