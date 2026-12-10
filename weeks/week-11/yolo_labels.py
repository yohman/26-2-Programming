from pathlib import Path

from ultralytics import YOLO

folder = Path(__file__).resolve().parent
model = YOLO(str(folder / "yolo11n.pt"))

# 画像に写っている人物だけを検出する
result = model.predict(
    str(folder / "astronaut.png"),
    classes=[0], conf=0.25, device="cpu", verbose=False,
)[0]

# 枠にクラス名とスコアを表示して保存
result.save(
    filename=str(folder / "people-labels.jpg"),
    labels=True,
    conf=True,
)
