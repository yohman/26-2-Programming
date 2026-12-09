
import math
import random
import time
import os
import wave
import struct
import tempfile
import winsound
from pathlib import Path

# ==============================
# 基本設定
# ==============================

WIDTH = 70
HEIGHT = 25

FIREWORK_COUNT = 15
SIMULTANEOUS = 2
VOLUME = 0.55
RATE = 44100
GRAVITY = 0.035
FPS = 25

COLORS = [91, 92, 93, 94, 95, 96, 97]

SHAPES = [
    "circle",
    "heart",
    "star",
    "diamond",
    "cross",
    "spiral",
    "willow"
]


# ==============================
# 効果音の生成
# ==============================

def save_wav(path, samples):

    with wave.open(str(path), "wb") as w:

        w.setparams(
            (1, 2, RATE, 0, "NONE", "not compressed")
        )

        data = bytearray()

        for s in samples:

            s = max(-1, min(1, s * VOLUME))

            data.extend(
                struct.pack("<h", int(s * 32767))
            )

        w.writeframes(data)


def make_sounds(folder):

    samples = []
    phase = 0

    # 打ち上げ音
    for i in range(int(RATE * 0.8)):

        t = i / RATE

        freq = 450 + 1600 * t / 0.8

        phase += 2 * math.pi * freq / RATE

        whistle = math.sin(phase) * 0.45

        air = random.uniform(-1, 1) * 0.12

        envelope = math.sin(math.pi * t / 0.8)

        samples.append(
            (whistle + air) * envelope
        )

    launch = folder / "launch.wav"

    save_wav(launch, samples)

    # 爆発音
    samples = []
    phase = 0
    low = 0
    crackle = 0

    for i in range(int(RATE * 2.5)):

        t = i / RATE

        noise = random.uniform(-1, 1)

        low = 0.94 * low + 0.06 * noise

        freq = 38 + 65 * math.exp(-12 * t)

        phase += 2 * math.pi * freq / RATE

        bass = math.sin(phase) * math.exp(-5 * t)

        blast = noise * math.exp(-16 * t)

        rumble = low * math.exp(-2.8 * t)

        if t > 0.15 and random.random() < 0.003:

            crackle = random.uniform(0.3, 0.9)

        crackle *= 0.95

        sparks = noise * crackle * math.exp(-1.5 * t)

        sound = (
            bass * 0.45
            + blast * 0.35
            + rumble * 0.8
            + sparks * 0.5
        )

        samples.append(sound)

    # 残響
    original = samples.copy()

    for delay, strength in [
        (0.13, 0.22),
        (0.31, 0.12),
        (0.52, 0.08)
    ]:

        offset = int(RATE * delay)

        for i in range(offset, len(samples)):

            samples[i] += original[i-offset] * strength

    explosion = folder / "explosion.wav"

    save_wav(explosion, samples)

    # スターマイン用の連続爆発音
    multi = samples.copy()

    for delay, strength in [(0.08, 0.65), (0.16, 0.5)]:

        offset = int(RATE * delay)

        for i in range(offset, len(multi)):

            multi[i] += samples[i-offset] * strength

    multi = [s / 1.6 for s in multi]

    starmine = folder / "starmine.wav"

    save_wav(starmine, multi)

    return launch, explosion, starmine


def play(path):

    try:

        winsound.PlaySound(
            str(path),
            winsound.SND_FILENAME
            | winsound.SND_ASYNC
            | winsound.SND_NODEFAULT
        )

    except RuntimeError:

        pass


# ==============================
# 花火の形
# ==============================

def shape_position(shape, t):

    c = math.cos(t)
    s = math.sin(t)

    if shape == "circle":

        return c, s

    elif shape == "heart":

        x = s ** 3

        y = -(13 * c
              - 5 * math.cos(2*t)
              - 2 * math.cos(3*t)
              - math.cos(4*t)) / 16

        return x, y

    elif shape == "star":

        n = t / (2 * math.pi) * 10

        k = int(n)
        f = n - k

        a = k * math.pi / 5 - math.pi / 2

        b = (k+1) * math.pi / 5 - math.pi / 2

        r, q = (1, 0.4) if k % 2 == 0 else (0.4, 1)

        x = (
            (1-f)*r*math.cos(a)
            + f*q*math.cos(b)
        )

        y = (
            (1-f)*r*math.sin(a)
            + f*q*math.sin(b)
        )

        return x, y

    elif shape == "diamond":

        d = abs(c) + abs(s)

        return c/d, s/d

    elif shape == "cross":

        a = int(t / (math.pi/2)) * math.pi/2

        r = (t % (math.pi/2)) / (math.pi/2)

        return r*math.cos(a), r*math.sin(a)

    elif shape == "spiral":

        r = t / (2*math.pi)

        return r*math.cos(3*t), r*math.sin(3*t)

    return c, s


# ==============================
# 火花のクラス
# ==============================

class Particle:

    def __init__(self, x, y, vx, vy, color, willow):

        self.x = x
        self.y = y

        self.vx = vx
        self.vy = vy

        self.color = color
        self.willow = willow

        self.life = 70 if willow else 48

        self.age = 0

        self.trail = []


    def update(self):

        self.trail.append((self.x, self.y))

        length = 8 if self.willow else 3

        self.trail = self.trail[-length:]

        self.x += self.vx
        self.y += self.vy

        self.vx *= 0.96
        self.vy *= 0.96

        self.vy += GRAVITY

        self.age += 1

        self.life -= 1


# ==============================
# 花火の爆発
# ==============================

def explode(x, y, shape, color):

    particles = []

    willow = shape == "willow"

    if willow:

        color = 93

    for angle in range(0, 360, 4):

        t = math.radians(angle)

        sx, sy = shape_position(shape, t)

        speed = 0.85

        if willow:

            speed = random.uniform(0.5, 1.0)

        vx = sx * speed * 1.8

        vy = sy * speed * 0.65

        if willow:

            vy -= 0.3

        particles.append(
            Particle(
                x, y, vx, vy,
                color, willow
            )
        )

    return particles


# ==============================
# 画面の描画
# ==============================

def draw(rockets, particles):

    screen = [
        [" "] * WIDTH
        for _ in range(HEIGHT)
    ]

    colors = [
        [0] * WIDTH
        for _ in range(HEIGHT)
    ]

    def put(x, y, char, color):

        x = round(x)
        y = round(y)

        if 0 <= x < WIDTH and 0 <= y < HEIGHT:

            screen[y][x] = char

            colors[y][x] = color

    # 打ち上げ中の花火
    for rocket in rockets:

        x = rocket["x"]
        y = rocket["y"]
        color = rocket["color"]

        put(x, y, "|", color)
        put(x, y+1, ".", color)
        put(x, y+2, ".", color)

    # 火花と残像
    for p in particles:

        for tx, ty in p.trail:

            put(tx, ty, ".", p.color)

        if p.life > 25:

            char = "*"

        elif p.life > 10:

            char = "+"

        else:

            char = "."

        put(p.x, p.y, char, p.color)

    # 色付きの画面を作成
    lines = []

    for y in range(HEIGHT):

        line = ""
        current = 0

        for x in range(WIDTH):

            color = colors[y][x]

            if color != current:

                line += f"\033[{color}m"

                current = color

            line += screen[y][x]

        lines.append(line + "\033[0m")

    print(
        "\033[H"
        + "\n".join(lines)
        + "\033[0m",
        end="",
        flush=True
    )


# ==============================
# 同時打ち上げ
# ==============================

def launch_group(count, sounds, group_number):

    launch, explosion, starmine = sounds

    rockets = []
    particles = []

    for i in range(count):

        x = int(
            WIDTH * (i+1) / (count+1)
        )

        color = random.choice(COLORS)

        shape = random.choice(SHAPES)

        # しだれ柳を必ず登場させる
        if i == 0 and group_number % 2 == 1:

            shape = "willow"
            color = 93

        rockets.append({
            "x": x,
            "y": HEIGHT-1,
            "target": random.randint(5, 9),
            "color": color,
            "shape": shape
        })

    play(launch)

    # 複数の花火が同時に上昇
    for frame in range(20):

        for rocket in rockets:

            start = HEIGHT-1

            target = rocket["target"]

            rocket["y"] = (
                start
                + (target-start)*(frame+1)/20
            )

        draw(rockets, [])

        time.sleep(1/FPS)

    # 一斉に爆発
    play(starmine if count > 1 else explosion)

    for rocket in rockets:

        particles.extend(
            explode(
                rocket["x"],
                rocket["y"],
                rocket["shape"],
                rocket["color"]
            )
        )

    rockets.clear()

    # 火花が重力で落下
    while particles:

        for p in particles:

            p.update()

        particles = [
            p for p in particles
            if p.life > 0 and p.y < HEIGHT+8
        ]

        draw([], particles)

        time.sleep(1/FPS)

    time.sleep(0.4)


# ==============================
# メインプログラム
# ==============================

def main():

    os.system("")

    print("Generating firework sounds...")

    with tempfile.TemporaryDirectory() as tmp:

        sounds = make_sounds(Path(tmp))

        try:

            print(
                "\033[2J\033[H\033[?25l",
                end="",
                flush=True
            )

            remaining = FIREWORK_COUNT

            group_number = 0

            while remaining > 0:

                count = min(
                    SIMULTANEOUS,
                    remaining
                )

                launch_group(
                    count,
                    sounds,
                    group_number
                )

                remaining -= count

                group_number += 1

        except KeyboardInterrupt:

            pass

        finally:

            winsound.PlaySound(None, 0)

            print(
                "\033[0m\033[?25h\033[2J\033[H",
                end="",
                flush=True
            )

            print("================================")
            print("    THANK YOU FOR WATCHING!")
            print("       花火大会終了！")
            print("================================")


if __name__ == "__main__":

    main()
