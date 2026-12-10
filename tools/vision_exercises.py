"""Parameter experiments and image projects used in the Week 11 deck."""

import ast
import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from textwrap import indent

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

BLUR_PIXELS = '''# 顔の枠の中を切り出す
face = image[y1:y2, x1:x2]

# ぼかして元の場所に戻す
image[y1:y2, x1:x2] = cv2.GaussianBlur(face, (0, 0), strength)'''

REMIX_PIXELS = '''# 差し替え画像を顔の枠と同じサイズにする
patch = cv2.resize(sticker, (x2 - x1, y2 - y1))

# 枠の内側の画素を差し替える
image[y1:y2, x1:x2] = patch'''

EDIT_INPUT = '''from pathlib import Path

import cv2

folder = Path(__file__).resolve().parent
photo = "reitaku.jpg"
'''

EDIT_IMAGE = '''# 元の写真を読み込む
image = cv2.imread(str(folder / photo))
if image is None:
    raise FileNotFoundError(folder / photo)
'''

EDIT_BOXES = '''# YuNetで元の写真から顔の枠を検出する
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
'''


def edit_faces(settings, extra_input, pixels, action):
    return (EDIT_INPUT + settings + "\n\n" + EDIT_IMAGE + extra_input + "\n" + EDIT_BOXES + "\n"
            + indent(pixels, "        ") + '\n        edited += 1\n\n'
            + '# 元の写真とは別のファイルに保存する\n'
            + 'cv2.imwrite(str(folder / output), image)\n'
            + f'print(f"{action} face boxes: {{edited}}")')


BLUR_FACES = edit_faces('strength = 12\noutput = "blur.jpg"', "", BLUR_PIXELS, "Blurred")
REPLACE_FACES = edit_faces('sticker_file = "cat.png"\noutput = "remix.jpg"', '''
# 全員に使う画像を読み込む
sticker = cv2.imread(str(folder / sticker_file))
if sticker is None:
    raise FileNotFoundError(folder / sticker_file)
''', REMIX_PIXELS, "Replaced")

REMIX_CASES = {
    "blur-group": (BLUR_FACES, "reitaku.jpg", None, "blur.jpg"),
    "blur-portrait": (BLUR_FACES, "astronaut.png", None, "blur.jpg"),
    "remix-cat": (REPLACE_FACES, "reitaku.jpg", "cat.png", "remix.jpg"),
    "remix-portrait": (REPLACE_FACES, "reitaku.jpg", "face.jpg", "remix.jpg"),
    "remix-single-cat": (REPLACE_FACES, "astronaut.png", "cat.png", "remix.jpg"),
}


def capture_remix(folder, model):
    results = {}
    with TemporaryDirectory() as directory:
        work = Path(directory)
        shutil.copyfile(model, work / "yunet.onnx")
        for key, (code, photo, sticker, result_file) in REMIX_CASES.items():
            shutil.copyfile(folder / photo, work / photo)
            source = code.replace('photo = "reitaku.jpg"', f'photo = "{photo}"')
            if sticker:
                shutil.copyfile(folder / sticker, work / sticker)
                source = source.replace('sticker_file = "cat.png"', f'sticker_file = "{sticker}"')
            script = work / "edit_faces.py"
            script.write_text(source + "\n")
            run = subprocess.run([sys.executable, str(script)], check=True, capture_output=True, text=True)
            output = f"{key}.jpg"
            shutil.copyfile(work / result_file, folder / output)
            results[key] = {"output": output, "summary": run.stdout.strip()}
    return results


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

    results["remix"] = capture_remix(folder, models["yunet.onnx"])
    (folder / "vision-exercises.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("Usage: python tools/vision_exercises.py YUNET_MODEL BLAZEFACE_MODEL SELFIE_MODEL")
    models = dict(zip(("yunet.onnx", "blaze.tflite", "selfie.tflite"), map(Path, sys.argv[1:]), strict=True))
    capture(Path(__file__).resolve().parents[1] / "weeks/week-11", models)
