"""The Week 11 Ultralytics example and its captured outputs."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

MODEL = "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.pt"
CODE = '''from pathlib import Path

from ultralytics import YOLO

folder = Path(__file__).resolve().parent
model = YOLO(str(folder / "yolo11n.pt"))
confidence = 0.25
result = model.predict(
    str(folder / "reitaku.jpg"),
    classes=[0], conf=confidence, imgsz=960, verbose=False,
)[0]

print(f"Person boxes: {len(result.boxes)}")
result.save(filename=str(folder / "people.jpg"),
            labels=False, conf=False)'''


FACE_MODEL = (
    "https://huggingface.co/deepghs/yolo-face/resolve/"
    "b6b06ab1a58eba921209ee6431a79ffedc498eb1/yolov8n-face/model.onnx"
)
FACE_CODE = """from pathlib import Path

from ultralytics import YOLO

folder = Path(__file__).resolve().parent
model = YOLO(str(folder / "yolo-face.onnx"), task="detect")
result = model.predict(
    str(folder / "reitaku.jpg"),
    conf=0.25, imgsz=640, device="cpu", verbose=False,
)[0]

print(f"Face boxes: {len(result.boxes)}")
result.save(filename=str(folder / "faces-yolo.jpg"),
            labels=False, conf=False)"""


LABEL_SAVE = '''# 枠にクラス名とスコアを表示して保存
result.save(
    filename=str(folder / "people-labels.jpg"),
    labels=True,
    conf=True,
)'''

LABEL_SETUP = '''from pathlib import Path

from ultralytics import YOLO

folder = Path(__file__).resolve().parent
model = YOLO(str(folder / "yolo11n.pt"))
'''

LABEL_CODE = LABEL_SETUP + '''
# 画像に写っている人物だけを検出する
result = model.predict(
    str(folder / "astronaut.png"),
    classes=[0], conf=0.25, device="cpu", verbose=False,
)[0]

''' + LABEL_SAVE


OBJECTS_PREDICT = '''# モデルが知っている全クラスを探す
result = model.predict(
    str(folder / "desk.jpg"),
    conf=0.25, device="cpu", verbose=False,
)[0]'''
OBJECTS_CODE = LABEL_SETUP + "\n" + OBJECTS_PREDICT + "\n\n" + LABEL_SAVE.replace(
    '"people-labels.jpg"', '"desk-labels.jpg"'
)
DESK_CREDIT = (
    '<p class="vision-note vision-photo-credit">Photo by '
    '<a href="https://commons.wikimedia.org/wiki/File:Computer_mouse_laptop_and_phone_on_a_desk.jpg">Enoch Leung</a> · '
    '<a href="https://creativecommons.org/licenses/by-sa/2.0/">CC BY-SA 2.0</a> · '
    'Resized and annotated</p>'
)


def capture_labels(folder, weights):
    """Save the labeled outputs and the text on their boxes."""
    with TemporaryDirectory() as name:
        work = Path(name)
        shutil.copyfile(weights, work / "yolo11n.pt")
        for key, code, photo, output in (
            ("labels", LABEL_CODE, "astronaut.png", "people-labels.jpg"),
            ("objects", OBJECTS_CODE, "desk.jpg", "desk-labels.jpg"),
        ):
            shutil.copyfile(folder / photo, work / photo)
            script = str(work / f"yolo_{key}.py")
            scope = {"__file__": script}
            exec(compile(code, script, "exec"), scope)
            result = scope["result"]
            labels = [f"{result.names[int(box.cls.item())]} {box.conf.item():.2f}" for box in result.boxes]
            shutil.copyfile(work / output, folder / output)
            data = {"output": output, "summary": " · ".join(labels)}
            (folder / f"yolo-{key}-results.json").write_text(json.dumps(data, indent=2) + "\n")


def capture_face(folder, weights):
    """Capture the face-specific comparison output."""
    with TemporaryDirectory() as name:
        work = Path(name)
        shutil.copyfile(folder / "reitaku.jpg", work / "reitaku.jpg")
        shutil.copyfile(weights, work / "yolo-face.onnx")
        script = work / "faces.py"
        script.write_text(FACE_CODE + "\n")
        stdout = subprocess.check_output([sys.executable, str(script)], text=True, cwd=folder)
        summary = next(line for line in stdout.splitlines() if line.startswith("Face boxes: "))
        file = "faces-yolo.jpg"
        shutil.copyfile(work / file, folder / file)
    result = {"output": file, "summary": summary, "threshold": 0.25}
    (folder / "yolo-face-results.json").write_text(json.dumps(result, indent=2) + "\n")


def capture(folder, weights):
    """Run the shown code at two confidence thresholds."""
    runs = {}
    with TemporaryDirectory() as name:
        work = Path(name)
        shutil.copyfile(folder / "reitaku.jpg", work / "reitaku.jpg")
        shutil.copyfile(weights, work / "yolo11n.pt")
        script = work / "people.py"
        for key, threshold in (("standard", 0.25), ("strict", 0.6)):
            script.write_text(CODE.replace("confidence = 0.25", f"confidence = {threshold}") + "\n")
            stdout = subprocess.check_output([sys.executable, str(script)], text=True)
            output = f"yolo-{key}.jpg"
            shutil.copyfile(work / "people.jpg", folder / output)
            summary = next(line for line in stdout.splitlines() if line.startswith("Person boxes: "))
            runs[key] = {"output": output, "summary": summary, "threshold": threshold}
    (folder / "yolo-results.json").write_text(json.dumps(runs, indent=2) + "\n")


if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[1] / "weeks/week-11"
    if len(sys.argv) == 3 and sys.argv[1] == "--face":
        capture_face(folder, Path(sys.argv[2]))
    elif len(sys.argv) == 3 and sys.argv[1] == "--labels":
        capture_labels(folder, Path(sys.argv[2]))
    elif len(sys.argv) == 2:
        capture(folder, Path(sys.argv[1]))
    else:
        raise SystemExit("Usage: python tools/vision_yolo.py [--face|--labels] MODEL_FILE")
