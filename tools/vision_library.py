"""Runnable face detector comparisons shown in the Week 11 lecture."""

import contextlib
import io
import json
from pathlib import Path
import sys


YUNET_FILE = "face_detection_yunet_2023mar.onnx"
YUNET_MODEL = "https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/" + YUNET_FILE
YUNET_DOCS = "https://docs.opencv.org/4.x/d0/dd4/tutorial_dnn_face.html"
BLAZE_FILE = "blaze_face_short_range.tflite"
BLAZE_MODEL = "https://storage.googleapis.com/mediapipe-models/face_detector/blaze_face_short_range/float16/latest/" + BLAZE_FILE
BLAZE_DOCS = "https://ai.google.dev/edge/mediapipe/solutions/vision/face_detector/python"
SKIMAGE_DOCS = "https://scikit-image.org/docs/stable/auto_examples/applications/plot_face_detection.html"

YUNET = '''import cv2

image = cv2.imread("astronaut.png")
height, width = image.shape[:2]
model = "yunet.onnx"
detector = cv2.FaceDetectorYN.create(
    model, "", (width, height), 0.5
)
_, faces = detector.detect(image)

count = 0 if faces is None else len(faces)
print(f"Face boxes: {count}")
if faces is not None:
    for row in faces:
        x, y, w, h = row[:4].astype(int)
        end = (x + w, y + h)
        cv2.rectangle(image, (x, y), end, (0, 255, 0), 2)
cv2.imwrite("yunet.jpg", image)'''

BLAZE = '''import mediapipe as mp
from PIL import Image, ImageDraw

photo = "astronaut.png"
options = mp.tasks.vision.FaceDetectorOptions(
    base_options=mp.tasks.BaseOptions(
        model_asset_path="blaze.tflite"
    ),
    min_detection_confidence=0.5,
)
source = mp.Image.create_from_file(photo)
create = mp.tasks.vision.FaceDetector.create_from_options
with create(options) as detector:
    detections = detector.detect(source).detections

image = Image.open(photo).convert("RGB")
draw = ImageDraw.Draw(image)
for face in detections:
    box = face.bounding_box
    x, y = box.origin_x, box.origin_y
    end_x = x + box.width
    end_y = y + box.height
    draw.rectangle((x, y, end_x, end_y), outline="lime", width=2)
    for point in face.keypoints:
        px, py = point.x * image.width, point.y * image.height
        draw.ellipse((px - 3, py - 3, px + 3, py + 3), fill="orange")

print(f"Face boxes: {len(detections)}")
image.save("blaze.jpg")'''

SKIMAGE = '''from skimage import data, feature, io
from PIL import Image, ImageDraw

image = io.imread("astronaut.png")
detector = feature.Cascade(data.lbp_frontal_face_cascade_filename())
faces = detector.detect_multi_scale(
    image, scale_factor=1.2, step_ratio=1,
    min_size=(30, 30), max_size=(200, 200)
)

preview = Image.fromarray(image)
draw = ImageDraw.Draw(preview)
for face in faces:
    x, y = face["c"], face["r"]
    w, h = face["width"], face["height"]
    draw.rectangle((x, y, x + w, y + h), outline="lime", width=2)
print(f"Face boxes: {len(faces)}")
preview.save("skimage.jpg")'''

LIBRARIES = {
    "yunet": (YUNET, YUNET_DOCS),
    "blaze": (BLAZE, BLAZE_DOCS),
    "skimage": (SKIMAGE, SKIMAGE_DOCS),
}


def capture(folder, yunet, blaze):
    """Run the exact examples on both class images and record their output."""
    results = {}
    models = {"yunet.onnx": yunet.resolve(), "blaze.tflite": blaze.resolve()}
    with contextlib.chdir(folder):
        for library, (source, _) in LIBRARIES.items():
            results[library] = {}
            for variant, photo in (("portrait", "astronaut.png"), ("group", "vision-input.jpg")):
                output = f"lab-{library}-{variant}.jpg"
                code = source.replace('"astronaut.png"', f'"{photo}"').replace(f'"{library}.jpg"', f'"{output}"')
                for filename, path in models.items():
                    code = code.replace(f'"{filename}"', repr(str(path)))
                stdout = io.StringIO()
                with contextlib.redirect_stdout(stdout):
                    exec(code, {})
                if not (folder / output).is_file():
                    raise OSError(f"No output image for {library}, {variant}")
                results[library][variant] = dict(output=output, summary=stdout.getvalue().strip())
    (folder / "library-results.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python tools/vision_library.py YUNET_MODEL BLAZEFACE_MODEL")
    capture(Path(__file__).resolve().parents[1] / "weeks/week-11", *map(Path, sys.argv[1:]))
