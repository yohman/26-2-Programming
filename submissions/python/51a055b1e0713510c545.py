# 作品名: ロボット・バスタービーム発射（爆裂エディション）
# 氏名: あなたの氏名
# 実行コマンド:
#   python shingo_robot_beam.py 1
#   python shingo_robot_beam.py 2
# 変化の説明: 引数に 1 を渡すと通常ビーム(中規模爆発)、2 を渡すとフルバースト(極太ビーム＋超巨大爆発エフェクト)になる

from sys import argv
from time import sleep

# 引数がなければ自動で 2（フルバースト・超巨大爆発）で再生
power = int(argv[1]) if len(argv) > 1 else 2


def robot_beam_frame(step, power):
    # 背景の星屑
    stars = [
        "   *          .        *      .   ",
        "        .          *        .     ",
    ]
    star_line1 = stars[step % 2]
    star_line2 = stars[(step + 1) % 2]

    # デフォルトの敵（爆発前は3行分の高さで表示）
    enemy_top = "            "
    enemy_mid = "  <[BOSS]>  "
    enemy_bot = "            "

    # 見どころ1：エネルギー充填（step 0〜3）
    if step < 4:
        charge = "*" * (step + 1)
        muzzle = f"({charge:<4})"
        beam = " " * 24
        status = f"ENERGY CHARGING... {(step + 1) * 25}%"
        quote = 'ROBOT: "出力上昇…ターゲット捕捉！"'

    # 見どころ2：ビーム発射＆着弾・大爆発！（step 4〜9）
    elif step < 10:
        muzzle = "(@@@@)" if power == 2 else "( ** )"
        reach = min(24, (step - 3) * 12)
        head = ">>" if power == 2 else ">"
        body_char = "=" if power == 2 else "-"
        beam = (body_char * (reach - len(head)) + head).ljust(24)

        if reach >= 24:
            # 着弾後の爆発アニメーション（コマごとに爆発が広がる！）
            if power == 2:
                if step % 2 == 0:
                    enemy_top = "  \\ * # * / "
                    enemy_mid = " *#@BOOM!@#*"
                    enemy_bot = "  / * # * \\ "
                else:
                    enemy_top = " * # @@@ # *"
                    enemy_mid = "#@*EXPLODE*@"
                    enemy_bot = " * # @@@ # *"
                status = "DIRECT HIT!! [MEGA EXPLOSION!!]"
                quote = 'ROBOT: "吹き飛べええええ！！"'
            else:
                enemy_top = "   . * .    "
                enemy_mid = "  * BANG! * "
                enemy_bot = "   . * .    "
                status = "TARGET HIT!! [EXPLOSION]"
                quote = 'ROBOT: "着弾確認！"'
        else:
            enemy_mid = " |<[BOSS]>  "
            status = "FULL BURST FIRE!!" if power == 2 else "BEAM FIRE!"
            quote = 'ROBOT: "いっけええええ！！"'

    # 見どころ3：爆発の煙と決め台詞（step 10〜12）
    else:
        muzzle = "( .. )"
        beam = "  ~ ~ ~ ~ ~ ~ ~ ~ ~ ~   " if power == 2 else "                        "
        enemy_top = "   .  o  .  "
        enemy_mid = "  ( smoke ) "
        enemy_bot = "   .  o  .  "
        status = "MISSION COMPLETE"
        quote = 'ROBOT: "任務完了。次の目標へ移行する。"' if power == 2 else 'ROBOT: "ターゲット沈黙。"'

    # 画面全体の組み立て（ロボットの顔は [ò_ó] に設定）
    lines = [
        f"=== {status} ===",
        star_line1,
        f"     \\_/                                  {enemy_top}",
        "    [ò_ó]                                 ",
        f"   /|===|==={muzzle}{beam}{enemy_mid}",
        f"    |[_]|                                 {enemy_bot}",
        "    /   \\                                 ",
        star_line2,
        "========================================================",
        quote,
    ]
    return "\n".join(lines)


for step in range(13):
    print("\033[2J\033[H" + robot_beam_frame(step, power), flush=True)
    sleep(0.25)