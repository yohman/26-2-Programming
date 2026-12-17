# 「次は？」と聞かれたら、まだ終わっていない課題を思い出す
def reply(msg, tasks):
    if msg == "次は？":
        if tasks:
            return "まずは " + tasks[0]
        return "もうないよ。寝よう。"
    if msg == "完了":
        if tasks:
            return tasks.pop(0) + "、おつかれ！"
        return "何を終えたの？"
    tasks.append(msg)
    return f"覚えた。残り{len(tasks)}件！"


# 会話中は同じリストを使い続ける
tasks = []
print("課題名 / 次は？ / 完了 / q で終了")
while True:
    text = input("> ").strip().replace("?", "？")
    if text == "q":
        break
    if text:
        print(reply(text, tasks))
