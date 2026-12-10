from pathlib import Path

import cv2

folder = Path(__file__).resolve().parent
photo = "astronaut.png"
image = cv2.imread(str(folder / photo))
if image is None:
    raise FileNotFoundError(folder / photo)

height, width = image.shape[:2]
model = folder / "yunet.onnx"
score = 0.5
detector = cv2.FaceDetectorYN.create(str(model), "", (width, height), score)
_, matches = detector.detect(image)
faces = [] if matches is None else matches[:, :4].astype(int)
print(f"Face boxes in {photo}: {len(faces)}")

for x, y, w, h in faces:
    top_left = (x, y)
    bottom_right = (x + w, y + h)
    cv2.rectangle(
        image, top_left, bottom_right, (0, 255, 0), 2
    )

cv2.imwrite(str(folder / "result.jpg"), image)
