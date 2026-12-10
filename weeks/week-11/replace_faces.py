from pathlib import Path

import cv2

folder = Path(__file__).resolve().parent
photo = "reitaku.jpg"
sticker_file = "smile.png"
output = "remix.jpg"

# 元の写真と、全員に使う画像を読み込む
image = cv2.imread(str(folder / photo))
if image is None:
    raise FileNotFoundError(folder / photo)

sticker = cv2.imread(str(folder / sticker_file))
if sticker is None:
    raise FileNotFoundError(folder / sticker_file)

# 元の写真から顔の枠を検出する
height, width = image.shape[:2]
model = str(folder / "yunet.onnx")
detector = cv2.FaceDetectorYN.create(model, "", (width, height), 0.5)
_, faces = detector.detect(image)

# 顔の枠ごとに、同じ画像を貼る
replaced = 0
if faces is not None:
    for face in faces:
        x, y, w, h = face[:4].astype(int)

        # 写真からはみ出す枠は端で切る
        x1, y1 = max(0, x), max(0, y)
        x2, y2 = min(width, x + w), min(height, y + h)
        if x1 >= x2 or y1 >= y2:
            continue

        # 差し替え画像を顔の枠と同じサイズにする
        patch = cv2.resize(sticker, (x2 - x1, y2 - y1))

        # 枠の内側の画素を差し替える
        image[y1:y2, x1:x2] = patch
        replaced += 1

# 元の写真とは別のファイルに保存する
cv2.imwrite(str(folder / output), image)
print(f"Replaced faces: {replaced}")
