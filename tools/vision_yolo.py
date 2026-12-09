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
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python tools/vision_yolo.py PATH_TO_YOLO11N")
    capture(Path(__file__).resolve().parents[1] / "weeks/week-11", Path(sys.argv[1]))
