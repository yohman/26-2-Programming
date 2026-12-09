import cv2

photo = "astronaut.png"
image = cv2.imread(photo)
if image is None:
    raise FileNotFoundError(photo)

gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
model = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
detector = cv2.CascadeClassifier(model)
faces = detector.detectMultiScale(gray, 1.1, 5, minSize=(20, 20))
print(f"Face boxes in {photo}: {len(faces)}")

for x, y, w, h in faces:
    cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)

cv2.imwrite("result.jpg", image)
