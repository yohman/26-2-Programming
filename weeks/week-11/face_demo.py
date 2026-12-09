from pathlib import Path

import cv2

folder = Path(__file__).resolve().parent
photo = "astronaut.png"
image = cv2.imread(str(folder / photo))
if image is None:
    raise FileNotFoundError(folder / photo)

gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
model = "haarcascade_frontalface_default.xml"
detector = cv2.CascadeClassifier(
    cv2.data.haarcascades + model
)
faces = detector.detectMultiScale(
    gray, 1.1, 5, minSize=(20, 20)
)
print(f"Face boxes in {photo}: {len(faces)}")

for x, y, w, h in faces:
    top_left = (x, y)
    bottom_right = (x + w, y + h)
    cv2.rectangle(
        image, top_left, bottom_right, (0, 255, 0), 2
    )

cv2.imwrite(str(folder / "result.jpg"), image)
