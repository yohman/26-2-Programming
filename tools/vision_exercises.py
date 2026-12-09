"""Parameter experiments and image projects used in the Week 11 deck."""

import ast
import contextlib
import io
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from vision_library import LIBRARIES


SELFIE_MODEL = (
    "https://storage.googleapis.com/mediapipe-models/image_segmenter/"
    "selfie_segmenter/float16/latest/selfie_segmenter.tflite"
)

TUNING = {
    "yunet": (
        '    model, "", (width, height), 0.5',
        '    model, "", (width, height), 0.85',
        "score threshold",
        "0.5 → 0.85",
        ("高くすると、強い候補だけが残る。", "A higher score threshold keeps stronger candidates."),
    ),
    "blaze": (
        "    min_detection_confidence=0.5,",
        "    min_detection_confidence=0.95,",
        "min_detection_confidence",
        "0.5 → 0.95",
        ("ポートレートでも、基準を上げすぎると顔を見落とす。", "A strict threshold can reject even a clear portrait."),
    ),
    "skimage": (
        "    min_size=(30, 30), max_size=(200, 200)",
        "    min_size=(44, 44), max_size=(200, 200)",
        "min_size",
        "30 → 44 px",
        ("大きくすると、小さい顔を探さなくなる。", "A larger minimum size skips smaller faces."),
    ),
}

EDGES = '''from pathlib import Path

import cv2

folder = Path(__file__).resolve().parent
gray = cv2.imread(str(folder / "astronaut.png"), cv2.IMREAD_GRAYSCALE)

low = 60
high = 140
edges = cv2.Canny(gray, low, high)
cv2.imwrite(str(folder / "edges.png"), edges)'''

CUTOUT = '''from pathlib import Path

import mediapipe as mp
from PIL import Image

folder = Path(__file__).resolve().parent
image = mp.Image.create_from_file(str(folder / "astronaut.png"))

options = mp.tasks.vision.ImageSegmenterOptions(
    base_options=mp.tasks.BaseOptions(
        model_asset_path=str(folder / "selfie.tflite")
    ),
    output_confidence_masks=True,
)
with mp.tasks.vision.ImageSegmenter.create_from_options(options) as segmenter:
    result = segmenter.segment(image)

confidence = result.confidence_masks[0].numpy_view().squeeze()
alpha = ((confidence >= 0.5) * 255).astype("uint8")
cutout = Image.fromarray(image.numpy_view()).convert("RGBA")
cutout.putalpha(Image.fromarray(alpha))
cutout.save(folder / "cutout.png")'''

SHADOWS = '''from pathlib import Path

from skimage import exposure, io

folder = Path(__file__).resolve().parent
image = io.imread(folder / "astronaut.png")

gamma = 0.55
brighter = exposure.adjust_gamma(image, gamma)
io.imsave(folder / "brighter.png", brighter)'''

PROJECTS = {
    "edges": {
        "name": "OpenCV",
        "title": ("写真から輪郭を取り出す", "Extract outlines"),
        "code": EDGES,
        "file": "edges.png",
        "caption": ("明るさが急に変わる場所を線にする。", "Turn sudden brightness changes into lines."),
    },
    "cutout": {
        "name": "MediaPipe",
        "title": ("人物だけを切り抜く", "Cut a person out"),
        "code": CUTOUT,
        "file": "cutout.png",
        "caption": ("人物の画素を残し、背景を透明にする。", "Keep the person’s pixels and make the background transparent."),
    },
    "shadows": {
        "name": "scikit-image",
        "title": ("暗い部分を明るくする", "Lift the shadows"),
        "code": SHADOWS,
        "file": "brighter.png",
        "caption": ("gamma を 1 より小さくすると暗い階調が明るくなる。", "Setting gamma below 1 brightens darker tones."),
    },
}


def comparison_image(library):
    return "portrait" if library == "blaze" else "group"


def tuned_source(library):
    before, after, *_ = TUNING[library]
    source, _ = LIBRARIES[library]
    if source.count(before) != 1:
        raise ValueError(f"Expected one parameter to change in {library}")
    if comparison_image(library) == "group":
        source = source.replace('"astronaut.png"', '"reitaku.jpg"')
    return source.replace(before, after)


def tuning_block(library):
    source = tuned_source(library)
    name = {"yunet": "detector", "blaze": "options", "skimage": "faces"}[library]
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == name for target in node.targets
        ):
            return ast.get_source_segment(source, node)
    raise ValueError(f"Could not find the detector setup for {library}")


def capture(folder, models):
    """Execute the teaching code with the stated inputs and write the real images."""
    folder = folder.resolve()
    models = {name: path.resolve() for name, path in models.items()}
    results = {"tuned": {}, "projects": {}}
    with TemporaryDirectory() as directory, contextlib.chdir(directory):
        work = Path(directory)
        for name in ("astronaut.png", "reitaku.jpg"):
            shutil.copyfile(folder / name, work / name)
        for name, path in models.items():
            shutil.copyfile(path, work / name)

        def run(source, output, variant):
            script = work / f"{variant}.py"
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                exec(compile(source, str(script), "exec"), {"__file__": str(script)})
            archive_name = f"{variant}{Path(output).suffix}"
            shutil.copyfile(work / output, folder / archive_name)
            return {"output": archive_name, "summary": stdout.getvalue().strip()}

        for library in TUNING:
            results["tuned"][library] = run(tuned_source(library), f"{library}.jpg", f"tune-{library}")
        for key, task in PROJECTS.items():
            results["projects"][key] = run(task["code"], task["file"], f"project-{key}")

    (folder / "vision-exercises.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("Usage: python tools/vision_exercises.py YUNET_MODEL BLAZEFACE_MODEL SELFIE_MODEL")
    models = dict(zip(("yunet.onnx", "blaze.tflite", "selfie.tflite"), map(Path, sys.argv[1:]), strict=True))
    capture(Path(__file__).resolve().parents[1] / "weeks/week-11", models)
