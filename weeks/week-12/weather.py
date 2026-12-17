import json
from urllib.parse import urlencode
from urllib.request import urlopen


# ダンスなら暖かく風の弱い日、ランニングなら少し涼しい日を優先
def pick_day(days, ideal, wind_limit):
    best = None
    best_score = None
    for day in days:
        date, high, low, rain, wind = day

        # 気温差、降水確率、風速で候補を絞る
        gap = abs(high - ideal)
        if gap > 10 or rain >= 40 or wind > wind_limit:
            continue

        # 気温差1°Cも降水確率10％も1点。小さいほどよい
        score = gap + rain / 10
        if best is None or score < best_score:
            best = day
            best_score = score
    return best


def number(label, low, high):

    # 小数も受け付ける。範囲外や文字なら入力し直してもらう
    while True:
        try:
            value = float(input(label + " > "))
            if low <= value <= high:
                return value
        except ValueError:
            pass
        print(f"{low}〜{high} の数値を入力してね。")


def get_json(url, params):

    # 日本語の地名もURLに入れられる形に変換する
    with urlopen(url + "?" + urlencode(params), timeout=10) as response:
        return json.load(response)


# 同名の町があるので、都道府県や国を見て選ぶ
def search(word):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": word, "count": 5, "language": "ja"}
    places = get_json(url, params).get("results", [])
    if not places:
        return None

    # 検索結果を国・地域と一緒に表示。番号は1から始める
    for i, place in enumerate(places, 1):
        region = place.get("admin1", "")
        country = place.get("country", "")
        print(i, place["name"], region, country)
    while True:
        n = input("候補の番号 / Enterで1番 > ").strip() or "1"
        if n.isdecimal() and 1 <= int(n) <= len(places):

            # 画面の1番はリストの0番
            return places[int(n) - 1]


# 第7週のAPI。風速の単位を m/s にし、日ごとにまとめる
def forecast(place):
    fields = ["temperature_2m_max", "temperature_2m_min",
              "precipitation_probability_max", "wind_speed_10m_max"]

    # 都市検索で得た座標と欲しい項目をまとめる
    params = {"latitude": place["latitude"], "longitude": place["longitude"],
              "daily": ",".join(fields), "wind_speed_unit": "ms",
              "forecast_days": 7, "timezone": "auto"}
    url = "https://api.open-meteo.com/v1/forecast"
    daily = get_json(url, params)["daily"]
    days = []
    for i, date in enumerate(daily["time"]):
        values = [daily[field][i] for field in fields]

        # 欠測値を0と見なすと判断を誤るので、その日を省く
        if None not in values:
            days.append([date] + values)
    return days


# 気温は折れ線、降水確率は棒。おすすめの日を黄色にする
def chart(days, best):

    # 1日ずつ並んだデータを、日付や気温ごとのリストにする
    dates = [day[0][5:] for day in days]
    highs = [day[1] for day in days]
    lows = [day[2] for day in days]
    rain = [day[3] for day in days]

    # 日付の軸をそろえて、上に気温、下に降水確率を描く
    fig, (temp, wet) = plt.subplots(2, 1, sharex=True, figsize=(8, 4.2))
    temp.plot(dates, highs, "o-", color="#e24d28", label="High")
    temp.plot(dates, lows, "o-", color="#2054d9", label="Low")
    temp.legend(ncol=2, loc="lower left", bbox_to_anchor=(0, 1), frameon=False)
    temp.set_ylabel("°C")
    bars = wet.bar(dates, rain, width=0.55, color="#3466e9")
    wet.bar_label(bars, fmt="%.0f%%", padding=2, fontsize=12)
    wet.set_ylim(0, 130)
    wet.set_yticks([])
    wet.set_ylabel("Precip.")

    # おすすめの日だけ、上下のグラフに黄色の帯を引く
    for ax in (temp, wet):
        if best:
            i = days.index(best)
            ax.axvspan(i - 0.46, i + 0.46, color="#ffedac", zorder=0)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, labelsize=12)
    fig.tight_layout()
    plt.show()


# Open-Meteo 2026-12-17 取得。日付・最高・最低・最大降水確率・最大風速
# インターネットが使えない時も同じプログラムを試せる
samples = {
    "柏": [
        ["2026-12-17", 6.7, 5.1, 100, 2.69],
        ["2026-12-18", 15.7, 5.7, 0, 3.47],
        ["2026-12-19", 12.4, 6.9, 10, 2.25],
        ["2026-12-20", 7.1, 0.7, 100, 5.02],
        ["2026-12-21", 2.2, -1.1, 100, 4.8],
        ["2026-12-22", 3.8, -1.4, 15, 2.8],
        ["2026-12-23", 3.6, -1.9, 34, 3.2],
    ],
    "札幌": [
        ["2026-12-17", 2.3, -15.8, 89, 3.72],
        ["2026-12-18", 2.5, -3.9, 100, 5.62],
        ["2026-12-19", -3.0, -7.0, 89, 5.84],
        ["2026-12-20", -4.2, -11.3, 53, 4.52],
        ["2026-12-21", -4.7, -18.6, 39, 2.85],
        ["2026-12-22", -1.4, -18.0, 44, 2.13],
        ["2026-12-23", -2.0, -19.6, 6, 2.65],
    ],
    "那覇": [
        ["2026-12-17", 22.8, 18.8, 66, 5.79],
        ["2026-12-18", 22.5, 18.6, 93, 8.39],
        ["2026-12-19", 25.2, 21.0, 96, 6.43],
        ["2026-12-20", 24.2, 17.4, 98, 10.09],
        ["2026-12-21", 18.0, 15.4, 4, 8.59],
        ["2026-12-22", 21.3, 15.4, 19, 4.83],
        ["2026-12-23", 22.5, 18.0, 36, 4.16],
    ],
}


# 何度でも都市を検索できる。保存した予報と最新予報を区別する
plans = {"1": ("ダンス撮影", 22, 5), "2": ("ランニング", 12, 7)}
print("Open-Meteo  /  都市名で最新予報を検索（例：柏市、Osaka）")
while True:
    word = input("都市名 / 保存例 1 柏・2 札幌・3 那覇 / q 終了 > ").strip()
    if word == "q":
        break

    # 番号なら保存例、地名ならAPIを使う
    if word in ["1", "2", "3"]:
        city = list(samples)[int(word) - 1]
        days = samples[city]
        print(city, "保存した予報 2026-12-17")
    elif word:
        try:
            place = search(word)
            if place is None:
                print("候補なし。別の地名やローマ字で試そう。")
                continue
            days = forecast(place)
            city = place["name"]
            print(city, "最新予報（現地時間）")
        except (OSError, ValueError, KeyError, IndexError, TypeError):
            print("取得できません。保存例 1〜3 も使えます。")
            continue
    else:
        continue
    if not days:
        print("予報に必要なデータがありません。")
        continue
    print("日付        最高   最低   降水   風速")
    for date, high, low, rain, wind in days:
        print(f"{date} {high:5.1f}° {low:5.1f}° {rain:3}% {wind:4.1f} m/s")

    # 予定ごとに気温と風の条件を変え、同じ関数に渡す
    mode = input("1 ダンス撮影 / 2 ランニング / 3 自分で設定 > ").strip()
    while mode not in ["1", "2", "3"]:
        mode = input("1〜3 > ").strip()
    if mode == "3":
        activity = input("予定の名前 > ").strip() or "外出"
        ideal = number("理想の最高気温（°C）", -20, 40)
        wind_limit = number("風速の上限（m/s）", 0, 30)
    else:
        activity, ideal, wind_limit = plans[mode]
    best = pick_day(days, ideal, wind_limit)
    print(f"{city}  {activity}  目標 {ideal}±10°C・降水40%未満・風速{wind_limit}m/s以下")

    # 条件を満たす日が一つもない場合も考える
    if best:
        date, high, low, rain, wind = best
        print(f"おすすめ {date[5:]}   {high}°C   降水{rain}%   風速{wind:.1f}m/s")
    else:
        print("条件に合う日なし。今週は屋内プランで！")
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("グラフを使うには matplotlib を追加してください。")
    else:
        chart(days, best)
