import json
from urllib.request import urlopen


# 屋外で踊ってみたを撮影。雨の確率が低く、理想の気温に近い日は？
def pick_day(days, target):
    best = None
    for date, high, rain in days:
        if high is None or rain is None or rain >= 40:
            continue
        gap = abs(high - target)
        if best is None or gap < best:
            best = gap
            choice = date
    if best is None:
        return "屋内スタジオへ"
    return choice


# 第7週のOpen-Meteoの保存値（柏市、最高気温、最大降水確率）
days = [("2026-11-12", 17.4, 0),
        ("2026-11-13", 19.4, 0),
        ("2026-11-14", 20.0, 4)]

# y なら同じ場所の最新予報を使う
if input("柏の最新予報を使う？ [y/N] > ").lower() == "y":
    lat, lon = 35.86224, 139.97733
    url = ("https://api.open-meteo.com/v1/forecast"
           f"?latitude={lat}&longitude={lon}"
           "&daily=temperature_2m_max,"
           "precipitation_probability_max"
           "&forecast_days=3&timezone=Asia%2FTokyo")
    try:
        with urlopen(url, timeout=8) as response:
            daily = json.load(response)["daily"]
        dates = daily["time"]
        temps = daily["temperature_2m_max"]
        chances = daily["precipitation_probability_max"]
        days = list(zip(dates, temps, chances))
        print("柏市 / Open-Meteo 最新予報")
    except (OSError, ValueError, KeyError, TypeError):
        print("取得できません。第7週の保存データを使います。")
else:
    print("柏市 / 第7週の保存データ")

while True:
    try:
        target = float(input("理想の最高気温（°C）> "))
        break
    except ValueError:
        print("18 や 20.5 のように数字で入力してね。")
for date, high, rain in days:
    print(f"{date}  {high}°C  {rain}%")
print("撮影のおすすめ", pick_day(days, target))
