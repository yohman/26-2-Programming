# 作品名：ステージが毎回変わる!?ハーフパックマン
# 氏名：小林宙音
# 実行コマンド：python Hiroto_ascii.py
# どの値で何が変わるか：
#   render_frame() の引数 ghost_count に 2 と 0 を渡すことで変化します。
#   - 2 の場合：2体のゴースト（'G'）が出現し、避けながら全エサ完食（ゴーストにあたるとゲームオーバー）を目指す。
#   - 0 の場合：ゴーストがいなくなり、安全にランダム迷路の全マスの餌を食べきってゲームクリアになる。

import os
import random
import time

WIDTH = 14
HEIGHT = 15


# 【発展】ランダムな14×15のコース（迷路）と全通路の餌を生成する関数
def generate_random_stage():
    grid = [["#" for _ in range(WIDTH)] for _ in range(HEIGHT)]

    def carve(x, y):
        grid[y][x] = " "
        dirs = [(2, 0), (-2, 0), (0, 2), (0, -2)]
        random.shuffle(dirs)
        for dx, dy in dirs:
            nx, ny = x + dx, y + dy
            if 1 <= nx < WIDTH - 1 and 1 <= ny < HEIGHT - 1:
                if grid[ny][nx] == "#":
                    grid[y + dy // 2][x + dx // 2] = " "
                    carve(nx, ny)

    carve(1, 1)

    for y in range(1, HEIGHT - 1):
        if random.random() < 0.65:
            grid[y][WIDTH - 2] = " "
    # 逃げ道を多くするため壁を多めに抜いてループを作る
    for _ in range(18):
        rx = random.randint(2, WIDTH - 3)
        ry = random.randint(2, HEIGHT - 3)
        grid[ry][rx] = " "

    walkable = set()
    for y in range(HEIGHT):
        for x in range(WIDTH):
            if grid[y][x] == " ":
                walkable.add((x, y))

    return grid, walkable


# 【発展】背景（壁と残っている餌）を描画用2次元リストにする関数
def create_background(base_grid, dots):
    grid = [row[:] for row in base_grid]
    for x, y in dots:
        grid[y][x] = "."
    return grid


# 【必須】1フレームの文字列を返す関数（引数 ghost_count でゴーストの数と見た目・展開が変わる）
def render_frame(pac_pos, pac_dir, base_grid, dots, ghosts, ghost_count, status_msg):
    grid = create_background(base_grid, dots)

    # 進行方向に合わせて丸みのある「c」系の向きを変える（すべて半角幅でズレ防止）
    pac_icons = {
        "RIGHT": "c",  # 右向き（口が右）
        "LEFT": "ɔ",  # 左向き（口が左）
        "UP": "u",  # 上向き（口が上）
        "DOWN": "n",  # 下向き（口が下）
    }
    px, py = pac_pos
    grid[py][px] = pac_icons.get(pac_dir, "c")

    # 引数 ghost_count の数だけゴースト('G')を配置
    for gx, gy in ghosts[:ghost_count]:
        grid[gy][gx] = "G"

    frame_lines = ["".join(row) for row in grid]
    frame_lines.append("-" * WIDTH)
    frame_lines.append(status_msg)

    return "\n".join(frame_lines)


def get_neighbors(pos, walkable):
    x, y = pos
    candidates = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return [p for p in candidates if p in walkable]


def play_simulation(ghost_count):
    base_grid, walkable = generate_random_stage()
    pac_pos = (1, 1)
    pac_dir = "RIGHT"

    # スタート地点以外の全通路マスに餌を配置
    dots = set(walkable)
    dots.discard(pac_pos)

    # ゴースト2体をパックマンから離れた位置に初期配置
    far_cells = sorted(
        list(walkable - {pac_pos}),
        key=lambda p: abs(p[0] - 1) + abs(p[1] - 1),
        reverse=True,
    )
    ghosts = far_cells[:2]

    visit_count = {p: 0 for p in walkable}
    visit_count[pac_pos] = 1

    # 【必須】forループで関数を呼び出し、コマを表示する
    max_steps = 450
    for step in range(max_steps):
        active_ghosts = ghosts[:ghost_count]

        # 1. パックマンの移動（ゴーストがいるマスを避けつつ、餌があるマスを優先）
        neighbors = get_neighbors(pac_pos, walkable)
        if neighbors:
            # ゴーストの現在地や隣接マスは危険度を高くして避ける
            danger_zone = set(active_ghosts)
            for g in active_ghosts:
                danger_zone.update(get_neighbors(g, walkable))

            next_pos = min(
                neighbors,
                key=lambda p: (
                    2 if p in active_ghosts else (1 if p in danger_zone else 0),
                    0 if p in dots else 1,
                    visit_count[p],
                    random.random(),
                ),
            )
            dx = next_pos[0] - pac_pos[0]
            dy = next_pos[1] - pac_pos[1]
            if dx > 0:
                pac_dir = "RIGHT"
            elif dx < 0:
                pac_dir = "LEFT"
            elif dy > 0:
                pac_dir = "DOWN"
            elif dy < 0:
                pac_dir = "UP"
            pac_pos = next_pos
            visit_count[pac_pos] += 1

        if pac_pos in dots:
            dots.remove(pac_pos)

        # 判定1（移動直後）：パックマンがゴーストにぶつかったらゲームオーバー
        if pac_pos in active_ghosts:
            os.system("cls" if os.name == "nt" else "clear")
            status_msg = "【GAME OVER】ゴーストに捕まった！"
            print(
                render_frame(
                    pac_pos, pac_dir, base_grid, dots, ghosts, ghost_count, status_msg
                )
            )
            time.sleep(1.5)
            break

        # 2. ゴーストの移動（2ターンに1回だけゆっくり動くように弱体化）
        if step % 2 == 0:
            for i in range(len(active_ghosts)):
                g_neighbors = get_neighbors(active_ghosts[i], walkable)
                if g_neighbors:
                    # 15%だけ追跡し、85%はふらふらランダム移動
                    if random.random() < 0.15:
                        active_ghosts[i] = min(
                            g_neighbors,
                            key=lambda p: abs(p[0] - pac_pos[0])
                            + abs(p[1] - pac_pos[1]),
                        )
                    else:
                        active_ghosts[i] = random.choice(g_neighbors)
            ghosts[:ghost_count] = active_ghosts

        # 【発展＆見どころ】端への到達や残り餌に応じた台詞・場面切り替え
        px, py = pac_pos
        status_msg = f"GHOST:{ghost_count}体 残りエサ:{len(dots)}"
        if px in (1, WIDTH - 2) and py in (1, HEIGHT - 2):
            status_msg = "端のコーナーに到達！"
        elif len(dots) <= 5 and len(dots) > 0:
            status_msg = f"ラストスパート！あと{len(dots)}個！"

        os.system("cls" if os.name == "nt" else "clear")

        # 判定2（ゴースト移動後）：ゴーストに当たったらゲームオーバー
        if pac_pos in active_ghosts:
            status_msg = "【GAME OVER】ゴーストに捕まった！"
            print(
                render_frame(
                    pac_pos, pac_dir, base_grid, dots, ghosts, ghost_count, status_msg
                )
            )
            time.sleep(1.5)
            break

        # 判定3：全マスの餌を食べ終えたらゲームクリア
        if len(dots) == 0:
            status_msg = "【GAME CLEAR】全エサ完食！"
            print(
                render_frame(
                    pac_pos, pac_dir, base_grid, dots, ghosts, ghost_count, status_msg
                )
            )
            time.sleep(1.5)
            break

        print(
            render_frame(
                pac_pos, pac_dir, base_grid, dots, ghosts, ghost_count, status_msg
            )
        )
        time.sleep(0.1)


if __name__ == "__main__":
    # 【必須】同じ引数に2通りの値を渡して、違いを見せる
    print("=== パターン1：ゴースト2体（ghost_count = 2） ===")
    time.sleep(1.5)
    play_simulation(ghost_count=2)

    print("\n=== パターン2：ゴースト0体・ランダムコース完走（ghost_count = 0） ===")
    time.sleep(1.5)
    play_simulation(ghost_count=0)

    print("\nすべての再生が終了しました。")
