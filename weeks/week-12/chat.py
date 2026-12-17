def reply(text):
    if "誰か" in text:
        return "誰かさん、既読ついてないよ。"
    if "提出" in text:
        return "もう出したよ。夢の中で。"
    return "それな。"

# q で終了
while True:
    msg = input("自分 > ")
    if msg == "q":
        break
    print("相棒 >", reply(msg))
