from time import sleep

train = "[==][==][__]>o"

# 空白の数で、列車の位置を変える
def train_frame(position):
    return " " * position + train

def animate_train(steps, delay):
    for position in range(steps):
        frame = train_frame(position)
        print("\r" + frame, end="", flush=True)
        sleep(delay)
    print()  # 最後に改行

animate_train(18, 0.12)
