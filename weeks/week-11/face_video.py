from pathlib import Path

import cv2

folder = Path(__file__).resolve().parent
source = folder / "video.mp4"
output = folder / "video-boxes.mp4"
model = folder / "yunet.onnx"
score = 0.60

if not model.is_file():
    raise FileNotFoundError(model)

# 動画のサイズと1秒あたりのコマ数を読む
cap = cv2.VideoCapture(str(source))
if not cap.isOpened():
    raise OSError(f"Cannot open {source.name}")
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)
size = (width, height)

detector = cv2.FaceDetectorYN.create(str(model), "", size, score)
codec = cv2.VideoWriter_fourcc(*"mp4v")
writer = cv2.VideoWriter(str(output), codec, fps, size)
if not writer.isOpened():
    cap.release()
    raise OSError(f"Cannot create {output.name}")

# 動画を1コマずつ読み、顔の枠を描いて保存する
green = (0, 255, 0)
while True:
    ok, frame = cap.read()
    if not ok:
        break

    _, faces = detector.detect(frame)
    if faces is not None:
        for face in faces:
            x, y, w, h = face[:4].astype(int)
            end = (x + w, y + h)
            cv2.rectangle(
                frame, (x, y), end, green, 3
            )

    writer.write(frame)

cap.release()
writer.release()
print(f"Saved {output.name}")
