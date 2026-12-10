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

LABEL_CODE = '''from pathlib import Path

from ultralytics import YOLO

folder = Path(__file__).resolve().parent
model = YOLO(str(folder / "yolo11n.pt"))

# 画像に写っている人物だけを検出する
result = model.predict(
    str(folder / "astronaut.png"),
    classes=[0], conf=0.25, device="cpu", verbose=False,
)[0]

''' + LABEL_SAVE


def capture_labels(folder, weights):
    """Save the real labeled output and the text on its boxes."""
    with TemporaryDirectory() as name:
        work = Path(name)
        shutil.copyfile(folder / "astronaut.png", work / "astronaut.png")
        shutil.copyfile(weights, work / "yolo11n.pt")
        script = str(work / "yolo_labels.py")
        scope = {"__file__": script}
        exec(compile(LABEL_CODE, script, "exec"), scope)
        result = scope["result"]
        labels = [f"{result.names[int(box.cls.item())]} {box.conf.item():.2f}" for box in result.boxes]
        output = "people-labels.jpg"
        shutil.copyfile(work / output, folder / output)
    data = {"output": output, "summary": " · ".join(labels)}
    (folder / "yolo-labels-results.json").write_text(json.dumps(data, indent=2) + "\n")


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
