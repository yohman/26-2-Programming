print("作品名：動くメタグロス　氏名：今井恭瑳　数値が変わるとアスキーが横移動する")

from time import sleep

metag =""" "             __        __"
           "  / / _\__/_ \ \ "
           " / /=( O\/O )=\ \ "
           "/ /   ==/\==   \ \ "
           "VV              VV" """

def train_frame(position):
    return " " * position + metag

def animate_train(steps, delay):
    for position in range(steps):
        frame = train_frame(position)
        print("\r" + frame, end="", flush=True)
        sleep(delay)
    print()  

animate_train(20, 0.10)