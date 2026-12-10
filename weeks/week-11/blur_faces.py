from pathlib import Path

import cv2

folder = Path(__file__).resolve().parent
photo = "reitaku.jpg"
strength = 12
output = "blur.jpg"

# 元の写真を読み込む
image = cv2.imread(str(folder / photo))
if image is None:
    raise FileNotFoundError(folder / photo)

# YuNetで元の写真から顔の枠を検出する
height, width = image.shape[:2]
model = str(folder / "yunet.onnx")
detector = cv2.FaceDetectorYN.create(model, "", (width, height), 0.5)
_, faces = detector.detect(image)

edited = 0
if faces is not None:
    for row in faces:
        x, y, w, h = row[:4].astype(int)

        # 写真からはみ出す枠は端で切る
        x1, y1 = max(0, x), max(0, y)
        x2, y2 = min(width, x + w), min(height, y + h)
        if x1 >= x2 or y1 >= y2:
            continue

        # 顔の枠の中を切り出す
        face = image[y1:y2, x1:x2]

        # ぼかして元の場所に戻す
        image[y1:y2, x1:x2] = cv2.GaussianBlur(face, (0, 0), strength)
        edited += 1

# 元の写真とは別のファイルに保存する
cv2.imwrite(str(folder / output), image)
print(f"Blurred face boxes: {edited}")
