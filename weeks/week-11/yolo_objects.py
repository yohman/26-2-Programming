from pathlib import Path

from ultralytics import YOLO

folder = Path(__file__).resolve().parent
model = YOLO(str(folder / "yolo11n.pt"))

# モデルが知っている全クラスを探す
result = model.predict(
    str(folder / "desk.jpg"),
    conf=0.25, device="cpu", verbose=False,
)[0]

# 枠にクラス名とスコアを表示して保存
result.save(
    filename=str(folder / "desk-labels.jpg"),
    labels=True,
    conf=True,
)
