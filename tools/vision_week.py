"""Build Week 11 and capture the detector results used in the HTML deck."""

import contextlib
import html
import io
import json
import re
import zipfile

import vision_exercises
import vision_gallery
import vision_library
import vision_tutorial
import vision_yolo


VERSION = "20261209-yolo-face"
DATE = "2026-12-10"
RELEASE = DATE + "T12:00:00+09:00"
DUE = "2026-12-16"
SLIDES = (
    "show-tell", "origin", "feret", "movie", "detroit", "airport",
    "three-questions", "match", "limits", "lab-compare", "tool-choice",
    "lab-haar", "lab-yunet", "lab-blaze", "lab-skimage", "lab-yolo", "lab-yolo-face", "face-comparison", "tune-libraries", "image-projects",
    "predict", "stages", "detect", "draw", "swap", "tune", "extend",
    "challenge", "project",
)
SPEC = dict(title="From faces to boxes", title_ja="顔を見つけるPython",
            date=DATE, due=DUE, slides=SLIDES)

BLEDSOE_DIAGRAM = "https://media.wired.com/photos/5e0fd872e3c859000832965f/master/w_1600,c_limit/WI020120_FF_WoodyBledsoe_03.jpg"
BLEDSOE_PHOTO = "https://media.wired.com/photos/5e0fd5ef190eac0008951e39/master/w_1600,c_limit/WI020120_FF_WoodyBledsoe_02.jpg"
MIT_DEMO = "https://vismod.media.mit.edu/vismod/demos/facerec/feret.html"
MIT_RESULT = "https://vismod.media.mit.edu/vismod/demos/facerec/Images/feret_photobook.gif"
MOVIE_CLIP = "https://www.youtube.com/watch?v=901lYbPmqu4"
MOVIE_FRAME = "https://i.ytimg.com/vi/901lYbPmqu4/hqdefault.jpg"
MALL_CLIP = "https://www.youtube.com/watch?v=oBaiKsYUdvg"
MALL_FRAME = "https://i.ytimg.com/vi/oBaiKsYUdvg/hqdefault.jpg"
DETROIT_VIDEO = "https://www.fox2detroit.com/news/father-arrested-after-license-matches-surveillance-in-detroit-facial-recognition-software-aclu-say.amp"
DETROIT_IMAGE = "https://fas.org/wp-content/uploads/2026/05/figure-01.png"
NARITA_GALLERY = "https://www.aviationwire.jp/archives/224608"
NARITA_CAMERA = "https://www.aviationwire.jp/wp-content/uploads/2021/04/210413_0198_rjaa_naa_nec_jal-640.jpg"
NARITA_GATE = "https://www.aviationwire.jp/wp-content/uploads/2021/04/210413_0590_rjaa_naa_nec_jal-640.jpg"
NASA = "https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.astronaut"

DETECT = '''import cv2

photo = "astronaut.png"
image = cv2.imread(photo)
if image is None:
    raise FileNotFoundError(photo)

gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
model = "haarcascade_frontalface_default.xml"
detector = cv2.CascadeClassifier(
    cv2.data.haarcascades + model
)
faces = detector.detectMultiScale(
    gray, 1.1, 5, minSize=(20, 20)
)
print(f"Face boxes in {photo}: {len(faces)}")'''

DRAW = '''for x, y, w, h in faces:
    top_left = (x, y)
    bottom_right = (x + w, y + h)
    cv2.rectangle(
        image, top_left, bottom_right, (0, 255, 0), 2
    )

cv2.imwrite("result.jpg", image)'''

FALLBACK = '''import csv

with open("detected-boxes.csv", encoding="utf-8", newline="") as file:
    boxes = list(csv.DictReader(file))

large = 0
for box in boxes:
    width = int(box["w"])
    if width >= 40:
        large += 1

print(f"{len(boxes)} saved boxes; {large} at least 40 pixels wide")'''

HOMEWORK = (
    "画像実験の記録と最終作品の1ページ計画をUNIPAへ提出。計画には対象者、入力、出力、必要ファイル、確認方法を3つ書く。",
    "Submit your image experiment and a one-page final project plan to UNIPA. Include the audience, input, output, needed files and three checks.",
)
ACTIVITY = (
    "画像か検出設定を1つ変え、結果画像と件数を比べる。OpenCVの準備ができない場合は配布済みの座標CSVで同じ比較を行う。",
    "Change the input image or one detector setting. Compare the annotated images and counts. Use the supplied detection CSV if OpenCV is unavailable.",
)


def capture_examples(folder):
    """Run the displayed Python and save the actual annotated images."""
    import cv2

    runs = [
        ("orbit", "astronaut.png", 1.1, 5, 20),
        ("group", "reitaku.jpg", 1.1, 5, 20),
        ("strict", "reitaku.jpg", 1.1, 8, 20),
        ("scales", "reitaku.jpg", 1.05, 5, 20),
        ("larger", "reitaku.jpg", 1.1, 5, 48),
    ]
    results = {}
    for key, photo, scale, neighbors, size in runs:
        source = DETECT.replace('"astronaut.png"', f'"{photo}"').replace(
            "gray, 1.1, 5, minSize=(20, 20)",
            f"gray, {scale}, {neighbors}, minSize=({size}, {size})",
        )
        namespace, stdout = {}, io.StringIO()
        with contextlib.chdir(folder), contextlib.redirect_stdout(stdout):
            exec(source, namespace)
            exec(DRAW.split('\n\n')[0], namespace)
        filename = f"demo-{key}.jpg"
        if not cv2.imwrite(str(folder / filename), namespace["image"], [cv2.IMWRITE_JPEG_QUALITY, 87]):
            raise OSError(f"Could not save {filename}")
        if key == "orbit":
            if not cv2.imwrite(str(folder / "demo-gray.png"), namespace["gray"]):
                raise OSError("Could not save demo-gray.png")
        results[key] = dict(photo=photo, output=filename, summary=stdout.getvalue().strip(),
                            scale=scale, neighbors=neighbors, size=size,
                            boxes=[tuple(map(int, row)) for row in namespace["faces"]])
    return results


def build(root, c):
    folder = root / "weeks/week-11"
    results = capture_examples(folder)
    library_results = json.loads((folder / "library-results.json").read_text())
    exercise_results = json.loads((folder / "vision-exercises.json").read_text())
    yolo_results = json.loads((folder / "yolo-results.json").read_text())
    yolo_face = json.loads((folder / "yolo-face-results.json").read_text())
    bi, p = c.bi, c.p
    slides = {}

    def slide(key, ja, en, body, layout=""):
        heading = "h1" if key == "show-tell" else "h2"
        slides[key] = (
            f'<section class="slide lesson-slide vision-slide {layout}" data-slide '
            f'data-ink-id="w11-vision-{key}" hidden><{heading}>{bi(ja, en)}</{heading}>{body}</section>'
        )

    def source(url, ja, en):
        return f'<a class="vision-source" href="{html.escape(url, quote=True)}">{bi(ja, en)} ↗</a>'

    def reveal(ja, en, body):
        return f'<details class="vision-reveal"><summary>{bi(ja, en)}</summary>{body}</details>'

    def picture(path, alt):
        return f'<img src="{html.escape(path, quote=True)}" alt="{html.escape(alt, quote=True)}" decoding="async">'

    def visual(image, alt, label, href=None):
        content = picture(image, alt)
        if href:
            content = f'<a href="{html.escape(href, quote=True)}" target="_blank" rel="noopener">{content}</a>'
        return '<figure class="vision-evidence">'+content+'<figcaption>'+bi(*label)+'</figcaption></figure>'

    def year(label):
        return '<p class="vision-year">'+label+'</p>'

    def lesson_links(items):
        return c.links(items, 11, "lecture.html")

    def picker(keys, labels, detail=False):
        buttons = []
        for index, (key, label) in enumerate(zip(keys, labels, strict=True)):
            pressed = "true" if index == 0 else "false"
            buttons.append(f'<button type="button" data-vision-choice="{key}" aria-pressed="{pressed}">{bi(*label)}</button>')
        first = results[keys[0]]
        return (
            '<div data-vision-lab><div class="vision-controls">'+"".join(buttons)+'</div>'
            '<div class="vision-split vision-results"><figure class="vision-result">'
            f'<img src="{first["output"]}" alt="Python output with green face boxes" data-vision-image>'
            '<figcaption><button type="button" class="vision-original" data-vision-original aria-pressed="false">'
            +bi("元画像を表示","Show original photo")+'</button></figcaption></figure>'
            '<div class="vision-diagnosis"><pre data-vision-code data-language="python"><code></code></pre>'
            f'<p class="vision-count" data-vision-summary aria-live="polite">{first["summary"]}</p>'
            +p('Pythonで実行した結果を表示。','Preview of a real Python run.','vision-note')
            +(p('枠が減った場所を見て、誤検出と見落としを区別しよう。','Check the boxes that disappeared. Were they false alarms or real faces?') if detail else '')
            +'</div></div></div>'
        )

    detected = results["orbit"]["output"]
    group = results["group"]["output"]
    misses = library_results["blaze"]["group"]["output"]

    slide("show-tell", "先週の .py を見せ合おう", "Show us your .py",
          '<div class="vision-terminal" aria-hidden="true">$ python3 <strong>train.py</strong></div>'
          +'<div class="vision-ascii" aria-label="ASCII train">[==][==][__]&gt;o</div>'
          +p("実行 → 1か所変える → もう一度", "Run → change one thing → run again", "lesson-lead")
          +lesson_links([("../week-10/challenge.html#examples", "先週の実行例", "Last week’s examples")]), "vision-opening")

    slide("origin", "人が測る。機械が比べる。", "People measure. Computers compare.",
          '<div class="vision-split vision-history">'+visual(
              BLEDSOE_DIAGRAM, "A photographed diagram from Bledsoe’s early research showing marked points on a face",
              ("ブレッドソーの計測図 · 写真 Dan Winters / WIRED", "Bledsoe’s measurement diagram · Photo Dan Winters / WIRED"),
              BLEDSOE_DIAGRAM)
          +'<div>'+year("1960s")+p("目と目の間はどれくらい？","How far apart are the eyes?","lesson-lead")
          +reveal("実験に使った顔", "Reveal a face from the study",
                  visual(BLEDSOE_PHOTO, "A photograph of Woody Bledsoe from the 1965 study",
                         ("1965年の実験写真 · Dan Winters / WIRED", "1965 study photo · Dan Winters / WIRED"), BLEDSOE_PHOTO))
          +'</div></div>')

    slide("feret", "顔で写真を検索する", "Search by face",
          '<div class="vision-split vision-history">'+visual(
              MIT_RESULT, "The original MIT Photobook interface showing ranked face-search results",
              ("実際の検索画面 · MIT Media Lab", "Original search results · MIT Media Lab"), MIT_DEMO)
          +'<div>'+year("1990s · Photobook")
          +p("左上の1枚で検索。残りは似ている順。","Top left is the query. The rest are ranked by similarity.","lesson-lead")
          +source(MIT_DEMO,"MITの検索例を見る","See MIT’s face search in action")+'</div></div>')

    slide("movie", "映画では、目が身分証になる", "In the movie, eyes are an ID",
          '<div class="vision-picture-pair">'
          +visual(MALL_FRAME, "A frame from Minority Report’s mall scene", ("広告が名前を呼ぶ ▶","Ads call people by name ▶"), MALL_CLIP)
          +visual(MOVIE_FRAME, "A frame from Minority Report’s spider-robot scene", ("目のスキャンから逃げる ▶","Evading the eye scanners ▶"), MOVIE_CLIP)
          +'</div>'+p("2002 · マイノリティ・リポート","2002 · Minority Report","vision-note"))

    slide("detroit", "同じ人に見える？", "Do these photos show the same person?",
          '<div class="vision-split vision-history">'+visual(
              DETROIT_IMAGE, "The surveillance image searched by police and the Robert Williams photo returned as a candidate",
              ("左：防犯カメラ　右：検索候補 · Federation of American Scientists",
               "Left: surveillance image. Right: candidate photo. · Federation of American Scientists"), DETROIT_IMAGE)
          +'<div>'+year("2020 · Detroit")
          +p("候補に出たロバート・ウィリアムズは、映像の人物とは別人だった。",
             "The search returned Robert Williams. The surveillance video showed a different person.","lesson-lead")
          +source(DETROIT_VIDEO,"事件の報道映像","Watch the news footage")+'</div></div>')

    slide("airport", "成田の顔パス", "Face Express at Narita",
          '<div class="vision-picture-pair">'
          +visual(NARITA_CAMERA, "A staff member demonstrates face recognition at a Narita self-service check-in kiosk",
                  ("チェックイン機で顔を登録","Enroll at the kiosk"), NARITA_GALLERY)
          +visual(NARITA_GATE, "A staff member demonstrates face verification at a Narita boarding gate",
                  ("搭乗口でも顔を照合","Verify again at the boarding gate"), NARITA_GALLERY)
          +'</div>'+source(NARITA_GALLERY,"成田での実演を写真で見る","See the photo walkthrough at Narita"))

    slide("three-questions", "顔を使った3つの問い", "Three questions about a face",
          '<div class="vision-questions vision-image-reveals">'
          +reveal("どこに顔がある？", "Where is a face?",
                  visual(detected, "The face in the NASA portrait marked by OpenCV",
                         ("検出 · 顔の位置に枠","Detection · a box at the face")))
          +reveal("登録した本人？", "Is this the enrolled person?",
                  visual(NARITA_GATE, "Face Express recognition being demonstrated at a Narita boarding gate",
                         ("照合 · 1対1","Verification · one face against one reference")))
          +reveal("候補の中の誰？", "Who could it be?",
                  visual(MIT_RESULT, "Original ranked face results returned by MIT Photobook",
                         ("識別 · 1対多","Identification · one face against many")))
          +'</div>')

    slide("match", "顔 → 数字 → 照合", "Face → numbers → match",
          '<div class="vision-flow">'
          +visual(detected, "A face box drawn on the original portrait", ("顔の位置を探す","Locate the face"))
          +'<figure class="vision-evidence"><div class="vision-embedding" role="img" aria-label="Illustration of a feature vector">'
          +'<code>[ 0.8, −0.3, 0.5, … ]</code></div><figcaption>'
          +bi("数字の並びに変える（模式図）","Encode features as numbers (illustration)")+'</figcaption></figure>'
          +visual(MIT_RESULT,"MIT’s Photobook ranked gallery",("似ている顔を探す","Find similar faces"))
          +'</div>')

    slide("limits", "同じ写真。違う結果。", "Same photo. Different results.",
          '<div class="vision-picture-pair">'
          +visual(group, "The group photograph with 37 OpenCV Haar detection boxes",
                  ("OpenCV Haar · 37枠","OpenCV Haar · 37 boxes"))
          +reveal("別の検出器では？", "Reveal a second detector",
                  visual(misses, "The same group photograph with no detections from short-range BlazeFace",
                         ("BlazeFace（近距離用）· 0枠","BlazeFace (short range) · 0 boxes")))
          +'</div>'+p("写っている人は同じ。枠はいくつ正しい？",
                        "The people are the same. How many boxes are right?", "vision-note"))

    slide("lab-compare", "同じ写真を、4つの方法で", "Same photos. Four detectors.",
          '<div class="vision-inputs"><figure>'+picture("astronaut.png", "Astronaut portrait")
          +'<figcaption>'+bi("顔が大きい写真","A close portrait")+'</figcaption></figure><figure>'
          +picture("reitaku.jpg","Reitaku group photo")
          +'<figcaption>'+bi("顔が小さい集合写真","A group with small faces")+'</figcaption></figure></div>'
          +p("緑の枠が付いた場所を見よう。枠の数だけで良し悪しは決まらない。",
             "Look at where the boxes land. More boxes can mean more faces found, more mistakes, or both.", "vision-note"))

    table = (
        ("OpenCV", ("集合写真の顔検出・輪郭抽出","Group-photo detection and edge extraction"),
         ("今回の集合写真はYuNet。まずHaarで始めるならモデル同梱。",
          "YuNet gave the strongest visual result here. Haar is the simplest setup."),
         ("YuNetはONNXモデルが必要。","YuNet needs an ONNX model.")),
        ("MediaPipe", ("カメラに近い顔・人物の切り抜き","Close-up faces and person cutouts"),
         ("顔の特徴点や人物の領域を取り出せる。","Get face landmarks or separate a person from the background."),
         ("タスクごとにモデルが必要。近距離用の顔モデルは集合写真が苦手。",
          "Each task needs a model. The short-range face model struggled with this group.")),
        ("scikit-image", ("明るさ・色・画像の比較","Brightness, color and image experiments"),
         ("数値や画像を加工しやすい。LBPモデルも同梱。","Easy to process pixel arrays, with a built-in LBP detector."),
         ("今回のLBPは正面の顔向け。","The LBP detector is designed for frontal faces.")),
        ("Ultralytics YOLO", ("人物・物体を探す／独自の対象を学習","Detect objects or train for your own targets"),
         ("画像のどこに何があるかを返す。村人などの独自クラスにも使える。",
          "Returns where and what the objects are, including custom targets after training."),
         ("検出できるクラスは重みで決まる。顔検出には専用の重みが必要。",
          "The weights determine the classes. Use face-specific weights for face boxes.")),
    )
    slide("tool-choice", "何を作るかで選ぶ", "Choose for the job",
          '<div class="vision-table-wrap"><table class="vision-table"><thead><tr>'
          +''.join('<th scope="col">'+bi(a,b)+'</th>' for a,b in (("ライブラリ","Library"),("使う場面","Choose it for"),
                 ("長所","Strength"),("準備・注意","Setup and trade-offs")))+'</tr></thead><tbody>'
          +''.join('<tr><th scope="row">'+name+'</th>'+''.join('<td>'+bi(*pair)+'</td>' for pair in cols)+'</tr>' for name,*cols in table)
          +'</tbody></table></div>'
          +p("麗澤の集合写真では、見比べるとOpenCVのYuNetが最もよく顔を捉えた。",
             "OpenCV YuNet gave the best visual result on this Reitaku photo.", "vision-note")
          +lesson_links([("face-lab.html","VS Codeで試す","Try in VS Code")]))

    haar_runs = {name: results[key] for name, key in (("portrait","orbit"),("group","group"))}
    examples = (
        ("haar","OpenCV · Haar Cascade", DETECT+"\n\n"+DRAW, haar_runs,
         ("明暗のパターンを調べる。モデルはOpenCVに同梱。","Looks for light-and-dark patterns. OpenCV includes the model.")),
        ("yunet","OpenCV · YuNet", vision_library.YUNET, library_results["yunet"],
         ("ニューラルネットで枠・顔の特徴点・スコアを返す。","A neural detector returns boxes, landmarks and a score.")),
        ("blaze","MediaPipe · BlazeFace", vision_library.BLAZE, library_results["blaze"],
         ("緑の枠と、目・鼻などの6つの点。集合写真は近距離用モデルには難しい。",
          "Green boxes plus six landmarks around the eyes, nose and other points. A distant group is a hard test for this short-range model.")),
        ("skimage","scikit-image · LBP Cascade", vision_library.SKIMAGE, library_results["skimage"],
         ("周囲との明るさの違いを比べる。結果は座標を持つ辞書のリスト。",
          "Compares local brightness patterns and returns a list of dictionaries with coordinates.")),
    )
    for name, title, code, runs, description in examples:
        outputs = '<div class="vision-library-outputs">'
        for variant, label in (("portrait",("ポートレート","Portrait")),("group",("集合写真","Group photo"))):
            run = runs[variant]
            outputs += ('<figure><a href="'+run["output"]+'" target="_blank" rel="noopener">'
                        +picture(run["output"],title+" face detection result (open full size)")
                        +'</a><figcaption>'+bi(*label)+'<br><code>'+html.escape(run["summary"])+'</code></figcaption></figure>')
        outputs += '</div>'
        snippet = c.code_html(code)
        if name == "haar":
            snippet = c.code_html(DETECT)+reveal("枠を描くコード", "Show the drawing code", c.code_html(DRAW))
        if name == "blaze":
            before, draw = code.split("\n\nimage = Image.open",1)
            snippet = (c.code_html(before.replace("from PIL import Image, ImageDraw\n",""))
                       +reveal("枠と点を描くコードを開く","Show the drawing code",
                               c.code_html("from PIL import Image, ImageDraw\n\nimage = Image.open"+draw)))
        slide("lab-"+name, title, title,
              p(*description,"vision-note")+'<div class="vision-library-layout"><div>'+snippet+'</div>'
              +outputs+'</div>'+lesson_links(
                  [("face-lab.html#"+("first-run" if name == "haar" else name),"コードと画像を見る","Open code and results")]))

    standard_yolo = yolo_results["standard"]
    slide("lab-yolo", "YOLOで人物を探す", "Find people with YOLO",
          p("標準のYOLO11nでは <code>classes=[0]</code> が人物。",
             "In the standard YOLO11n model, <code>classes=[0]</code> selects people.", "vision-note")
          +'<div class="vision-library-layout"><div>'+c.code_html(vision_yolo.CODE)+'</div>'
          +'<div>'+visual(standard_yolo["output"],"YOLO11n detected people outlined on the Reitaku group photo",
                         ("人物の枠 · "+standard_yolo["summary"],standard_yolo["summary"]),standard_yolo["output"])
          +lesson_links([("face-lab.html#yolo","YOLOを試す","Run YOLO"),
                         ("last-year.html","2025年のYOLO作品","2025 YOLO projects")])+'</div></div>')

    slide("lab-yolo-face", "YOLOで顔を探す", "Find faces with YOLO",
          '<div class="vision-library-layout"><div>'+c.code_html(vision_yolo.FACE_CODE)+'</div>'
          +'<div>'+visual(yolo_face["output"],"Face boxes returned by YOLOv8n-face on the Reitaku photo",
                         ("顔専用モデル · "+yolo_face["summary"],"Face-specific model · "+yolo_face["summary"]),
                         yolo_face["output"])
          +lesson_links([("face-lab.html#yolo-face","モデルと実行手順","Model and setup")])+'</div></div>')

    yunet_group = library_results["yunet"]["group"]
    slide("face-comparison", "同じ写真、2つの顔検出", "Same photo, two face detectors",
          '<div class="vision-picture-pair">'
          +visual(yolo_face["output"],"YOLOv8n-face output on reitaku.jpg",
                  ("YOLOv8n-face · "+yolo_face["summary"]+" · conf 0.25",
                   "YOLOv8n-face · "+yolo_face["summary"]+" · conf 0.25"), yolo_face["output"])
          +visual(yunet_group["output"],"OpenCV YuNet output on reitaku.jpg",
                  ("OpenCV YuNet · "+yunet_group["summary"]+" · score 0.50",
                   "OpenCV YuNet · "+yunet_group["summary"]+" · score 0.50"), yunet_group["output"])
          +'</div>'+p("囲まれた顔は同じ？",
                        "Did they find the same faces?", "lesson-lead")
          +lesson_links([("face-lab.html#yolo-face","両方のコード","Both scripts")]))

    catalog = {"yunet": "OpenCV", "blaze": "MediaPipe", "skimage": "scikit-image"}

    def switcher(items):
        controls, panels = [], []
        for index, (key, label, body) in enumerate(items):
            pressed = "false" if index else "true"
            hidden = " hidden" if index else ""
            controls.append(f'<button type="button" data-vision-select="{key}" aria-pressed="{pressed}">{label}</button>')
            panels.append(f'<section data-vision-panel="{key}"{hidden}>{body}</section>')
        return ('<div data-vision-switch><div class="vision-controls">'+''.join(controls)
                +'</div>'+''.join(panels)+'</div>')

    tunes = []
    for name, label in catalog.items():
        _, _, _, change, caption = vision_exercises.TUNING[name]
        photo = vision_exercises.comparison_image(name)
        baseline = library_results[name][photo]
        variant = exercise_results["tuned"][name]
        values = change.split(" → ")
        figures = '<div class="vision-picture-pair">'+''.join(
            visual(run["output"],f"{label} detection output", (heading,heading),run["output"])
            for run, heading in (
                (baseline, values[0]+" · "+baseline["summary"]),
                (variant, values[1]+" · "+variant["summary"]),
            )
        )+'</div>'
        controls = ('<div class="vision-library-layout"><div>'
                    +p(*caption,"vision-note")+c.code_html(vision_exercises.tuning_block(name))
                    +lesson_links([("face-lab.html#"+name,"全コード","Full code")])+'</div>'+figures+'</div>')
        tunes.append((name,label,controls))
    yolo_figures = '<div class="vision-picture-pair">'+''.join(
        visual(run["output"],"YOLO detection result", (f'{run["threshold"]} · {run["summary"]}',)*2,run["output"])
        for run in yolo_results.values()
    )+'</div>'
    tunes.append(("yolo","YOLO",'<div class="vision-library-layout"><div>'
                  +p("confidence を上げると、スコアが低い枠が消える。",
                     "Increase confidence to drop lower-scoring boxes.","vision-note")
                  +c.code_html('confidence = 0.6')
                  +lesson_links([("face-lab.html#yolo","全コード","Full code")])+'</div>'+yolo_figures+'</div>'))
    slide("tune-libraries", "設定を1つだけ変える", "Change one setting",
          switcher(tunes)+p("同じ写真を使い、枠が変わった場所を見る。",
                            "Use the same image and look at which boxes changed.", "vision-note"))

    projects = []
    for name, task in vision_exercises.PROJECTS.items():
        result = exercise_results["projects"][name]
        rendered = ('<div class="vision-library-layout"><div>'
                    +p(*task["title"],"lesson-lead")+c.code_html(task["code"])+'</div>'
                    '<div>'+visual(result["output"],task["title"][1],(task["file"],task["file"]),result["output"])
                    +p(*task["caption"],"vision-note")
                    +lesson_links([("face-lab.html#"+name,"実行手順","Run this example")])+'</div></div>')
        projects.append((name,task["name"],rendered))
    slide("image-projects", "画像から何を作れる？", "What can you make from one image?",
          switcher(projects))

    slide("predict", "Pythonでできる？", "Can we do this with Python?",
          '<div class="vision-split vision-case"><figure>'+picture("astronaut.png","Public-domain NASA astronaut portrait")
          +source(NASA,"NASAの写真（scikit-image）","NASA photo via scikit-image")+'</figure><div>'
          +p("この写真から顔の位置を返す、小さなプログラムを作る。何個の枠が出る？",
             "Let’s write a short program that finds face locations in this image. How many boxes will it return?", "lesson-lead")
          +reveal("作業の順番", "Reveal the steps",
                  p("画像を読む。白黒にする。モデルに渡す。戻った座標に枠を描く。",
                    "Read the image. Convert it to grayscale. Run the detector. Draw the boxes it returns."))+'</div></div>',"vision-editorial")
    slide("stages", "1枚の画像から、緑の枠まで", "From pixels to a green box",
          '<div class="vision-stages">'+''.join(
              '<figure>'+picture(path,alt)+'<figcaption>'+bi(ja,en)+'</figcaption></figure>'
              for path,alt,ja,en in (
                  ("astronaut.png","Original NASA photo","画像を読む","Read the image"),
                  ("demo-gray.png","Grayscale image used by the detector","明るさを調べる","Check the grayscale image"),
                  (results["orbit"]["output"],"Result with green OpenCV rectangle","座標に枠を描く","Draw at the returned coordinates"),
              )
          )+'</div>'+p("中央の白黒画像をモデルに渡す。戻った <code>(x, y, w, h)</code> を使い、元のカラー画像に枠を描く。",
                       "The model sees the grayscale image. Use its <code>(x, y, w, h)</code> coordinates to draw on the original color image.","vision-note"))
    slide("detect", "画像を読んで、顔を探す", "Read the image and find faces",
          c.code_html(DETECT, results["orbit"]["summary"]+"\n")
          +p("<code>imread()</code> は画像を読む。<code>detectMultiScale()</code> は顔の枠を返す。<code>len()</code> で枠の数を数える。",
             "<code>imread()</code> loads pixels. <code>detectMultiScale()</code> returns boxes. <code>len()</code> counts those boxes.", "vision-note")
          +reveal("OpenCVの準備", "OpenCV setup",
                  c.code_html('python3 -m pip install "opencv-python<5"',language="shell")
                  +p('Windowsでは <code>python</code>、Notebookでは <code>%pip install "opencv-python&lt;5"</code>。',
                     'On Windows use <code>python</code>. In a notebook use <code>%pip install "opencv-python&lt;5"</code>.'))
          +lesson_links([("face-lab.html#first-run","VS Codeで実行","Run it in VS Code")]))
    slide("draw", "緑の枠を描いて保存", "Draw green boxes and save",
          '<div class="vision-split vision-results"><div>'+c.code_html(DRAW)
          +p("<code>x, y</code> は左上。幅 <code>w</code> と高さ <code>h</code> を足すと右下。OpenCVの色は青・緑・赤の順。",
             "<code>x, y</code> mark the top left. Add width <code>w</code> and height <code>h</code> for the other corner. OpenCV uses blue, green, red order.")
          +p("<code>result.jpg</code>","<code>result.jpg</code>","vision-note")+'</div>'
          '<figure class="vision-result">'+picture(results["orbit"]["output"],"Python output with green face boxes")
          +'<figcaption>'+html.escape(results["orbit"]["summary"])+'</figcaption></figure></div>'
          +lesson_links([("face_demo.py","全コードを開く","Open the full script")]))
    slide("swap", "ファイル名だけ変える", "Swap the image",
          p("画像のファイル名を1つ変える。同じコードで何個の枠が返る？",
            "Change the filename and run the same code. How many boxes will it return?", "lesson-lead")
          +picker(("orbit","group"),(("宇宙飛行士","Astronaut"),("麗澤の写真","Reitaku photo"))))
    slide("tune", "同じ画像で、設定を1つ変える", "One photo, one setting at a time",
          picker(("group","strict","scales","larger"),
                 (("基準","Baseline"),("より厳しく","Stricter"),("細かい縮尺","Finer scales"),("大きい顔だけ","Larger faces")), True)
          +reveal("3つの設定の意味", "What the settings do",
                  p("<code>scaleFactor</code> が小さいほど多くの縮尺を試す。<code>minNeighbors</code> が大きいほど候補に強い裏付けを求める。<code>minSize</code> 未満の顔は探さない。",
                    "A smaller <code>scaleFactor</code> checks more scales. Higher <code>minNeighbors</code> requires more overlapping candidates. <code>minSize</code> skips smaller windows."))
          +lesson_links([("face-lab.html#tune","変更前後の画像を見る","See the before-and-after images")]))
    slide("extend", "件数だけでなく、枠の位置も出す", "Print a box-by-box summary",
          c.code_html('for x, y, w, h in faces:\n    print(f"left={x}, top={y}, width={w}, height={h}")',
                      ''.join(f"left={x}, top={y}, width={w}, height={h}\n" for x,y,w,h in results["orbit"]["boxes"]))
          +p("前のプログラムの最後に追加。件数が同じでも、枠の場所が違うことがある。",
             "Add this at the end of the program. Two runs can return the same count and still mark different locations.", "lesson-lead")
          +reveal("次に変えるなら？","What could you change next?",
                  p("小さい枠を除く、大きさ順に並べる、CSVに保存する。目的に合わせて1つ選ぶ。",
                    "Try filtering small boxes, sorting by size or saving the coordinates to CSV.")))
    slide("challenge", "30分で、検出器を確かめる", "30 minutes to check the detector",
          p(*ACTIVITY,"lesson-lead")
          +p("予想を書き、変更は1つに絞る。枠の数と画像を見比べて、見落としか誤検出を記録する。",
             "Write a prediction. Make one change. Compare the boxes by eye and document a miss or false alarm when you find one.")
          +lesson_links([("face-lab.html","OpenCVコード集","OpenCV walkthrough"),
                         ("challenge.html","チャレンジと必要ファイル","Challenge and files"),
                         ("practice.ipynb","実行例Notebook","Worked-example notebook"),
                         ("last-year.html","2025年の学生作品","Student work from 2025")]),"vision-warm")
    slide("project", "最終作品の1ページ計画", "A one-page final project plan",
          p(*HOMEWORK,"lesson-lead")
          +p("締切は12月16日 23:59（日本時間）。","Due December 16 at 23:59 JST.")
          +lesson_links([("../../final-project.html","最終作品の要項","Final project requirements")]))

    assert tuple(slides) == SLIDES
    header = ('<header class="lecture-header"><a id="lecture-return" href="../../agenda.html?open=11#week-11">← '
              +bi("授業予定","Agenda")+'</a><span class="lecture-mark">PRG / 26–2</span>'
              '<button id="language-toggle" class="language-toggle" type="button">EN</button></header>')
    nav = ('<nav class="slide-controls" aria-label="Slide navigation"><div class="slide-nav-group">'
           '<button id="previous-slide" type="button">←</button><span id="slide-count"></span>'
           '<button id="next-slide" type="button">→</button></div>'
           '<button id="slide-fullscreen" class="slide-fullscreen" type="button" aria-pressed="false">⛶</button></nav>')
    head = c.page_head("Week 11 · "+SPEC["title"],"course-decks.css","course-decks.js",VERSION)
    assets = ('<link rel="stylesheet" href="../../assets/slide-annotations.css">'
              '<script src="../../assets/slide-annotations.js" defer></script>'
              '<script src="../../assets/slide-swipe.js" defer></script>'
              f'<link rel="stylesheet" href="vision.css?v={VERSION}"><script src="vision.js?v={VERSION}" defer></script>')
    data = json.dumps(results,ensure_ascii=False).replace("</","<\\/")
    c.write(folder/"lecture.html", head+assets+'</head>'
            f'<body class="lecture-page course-deck vision-deck" data-week="11" data-release="{RELEASE}">'+header+
            '<main><div id="slides-view" class="view">'+nav+'<div class="slide-stage">'+''.join(slides.values())+
            '</div></div></main><script id="lesson-data" type="application/json">{}</script>'
            f'<script id="vision-data" type="application/json">{data}</script></body></html>\n')
    c.write(folder/"face_demo.py",DETECT+'\n\n'+DRAW+'\n')
    build_materials(root, folder, c, header, results)
    vision_tutorial.build(folder, c, VERSION, RELEASE, DETECT, DRAW, results, examples, exercise_results, yolo_results, yolo_face, yunet_group)
    vision_gallery.build(folder, c, VERSION, RELEASE)


def build_materials(root, folder, c, header, results):
    bi, p = c.bi, c.p
    resources = [
        ("face-lab.html","VS Codeの手順と実行例","VS Code walkthrough and examples"),
        ("starter-files.zip","練習ファイル一式","Starter pack"),
        ("face_demo.py","短いPythonスクリプト","Minimal Python script"),
        ("astronaut.png","入力画像1","Input image 1"),
        ("reitaku.jpg","入力画像2（麗澤）","Input image 2 (Reitaku)"),
        ("detected-boxes.csv","配布済みの検出座標","Cached detection CSV"),
        ("practice.ipynb","実行例Notebook","Worked-example notebook"),
        ("challenge-starter.ipynb","記録用Notebook","Challenge notebook"),
    ]
    body = c.links([("last-year.html","2025年の学生作品を見る","See student work from 2025")],11,"challenge.html")+p(*ACTIVITY)+f'<h2>{bi("OpenCVで試す","Run OpenCV")}</h2>'
    body += p("練習ファイルを同じフォルダに置く。<code>face_demo.py</code> を実行すると、件数を表示して <code>result.jpg</code> を保存する。",
              "Put the scripts and images in one folder. Run <code>face_demo.py</code> to print the count and save <code>result.jpg</code>.")
    body += c.code_html('python3 -m pip install "opencv-python<5"\npython3 face_demo.py',language="shell")
    body += p('Windowsでは <code>python3</code> の代わりに <code>python</code>。Notebookから入れる場合は <code>%pip install "opencv-python&lt;5"</code>。',
              'On Windows use <code>python</code>. In a notebook, install with <code>%pip install "opencv-python&lt;5"</code>.')
    body += f'<h2>{bi("30分のチャレンジ","The 30-minute challenge")}</h2>'
    body += c.list_html([
        ("変更する前に、結果を予想して書く。","Write a prediction before running."),
        ("画像または設定を1つ変え、変更前後の件数と画像を保存する。","Change one image or setting and record both counts and annotated images."),
        ("枠を見比べ、見落としや誤検出があれば場所と理由の予想を書く。","Inspect the boxes and note where you see a miss or false alarm and what may have caused it."),
    ])
    body += f'<h2>{bi("OpenCVなしで進める","Work with the saved detections")}</h2>'
    body += p("配布済みの座標CSVを読み、幅の条件を変えて比較する。元の検出を再実行した場合と区別して、結果を「保存済み座標」と記す。",
              "Read the supplied CSV and compare two width filters. Label the results as saved detections. This route earns the same credit.")
    body += c.code_html(FALLBACK)+c.links(resources,11,"challenge.html")
    body += f'<h2 id="homework">{bi("宿題・提出","Homework and submission")}</h2>'+p(*HOMEWORK)
    body += p("締切は12月16日 23:59（日本時間）。","Due December 16 at 23:59 JST.")
    head = c.page_head("Week 11 · Face detection challenge","course-pages.css","course-page.js",VERSION)
    c.write(folder/"challenge.html",head+vision_tutorial.code_assets(VERSION)+f'</head><body class="course-challenge vision-challenge" data-release="{RELEASE}">'+header+
            '<main id="course-page" hidden><h1>'+bi("顔検出チャレンジ","Face detection challenge")+'</h1>'+body+
            c.links([("lecture.html","講義スライド","Lecture slides")],11,"challenge.html")+'</main></body></html>\n')
    stdout = io.StringIO()
    with contextlib.chdir(folder), contextlib.redirect_stdout(stdout):
        exec(FALLBACK,{})
    practice = [
        c.mdcell("# 顔を見つけるPython / From faces to boxes\n\n"
                 'OpenCV route: install with `%pip install "opencv-python<5"`. Put both input images beside this notebook. '
                 'Run the code in `face_demo.py` or paste the two blocks below into code cells.'),
        c.mdcell("## Detect\n\n```python\n"+DETECT+"\n```\n\n```text\n"+results["orbit"]["summary"]+"\n```"),
        c.mdcell("## Draw and save\n\n```python\n"+DRAW+"\n```\n\n![Actual detector output](demo-orbit.jpg)"),
        c.mdcell("## 配布済み座標で試す / Use cached boxes\n\nPut `detected-boxes.csv` beside the notebook. Run the cell, then change the minimum width and compare."),
        c.codecell(FALLBACK,stdout.getvalue(),1),
    ]
    for name in ("practice.ipynb","week-11-in-class-modules.ipynb"):
        c.notebook(folder/name,practice)
    challenge = [c.mdcell("# 顔検出チャレンジ / Face detection challenge\n\n氏名 / Name:\n\n"
                          "## 予想 / Prediction\n\n## 1つの変更 / One change\n\n## 比較 / Before and after\n\n"
                          "## 確認 / Check the image or saved boxes"), c.codecell("# Your code")]
    c.notebook(folder/"challenge-starter.ipynb",challenge)
    c.notebook(folder/"challenge-face-detection.ipynb",practice+challenge)
    files = [name for name,_,_ in resources if not name.endswith((".zip", ".html"))]
    files += ["demo-orbit.jpg","challenge-face-detection.ipynb","detect_faces.py","detected-faces.jpg"]
    with zipfile.ZipFile(folder/"starter-files.zip","w") as bundle:
        for name in files:
            item = zipfile.ZipInfo("week-11/"+name,date_time=(2026,12,9,0,0,0))
            item.compress_type = zipfile.ZIP_DEFLATED
            bundle.writestr(item,(folder/name).read_bytes())
    update_agenda(root,c)


def update_agenda(root,c):
    path = root/"content/weeks/11-objects-modules.md"
    front = path.read_text().split("---",2)[1]
    entries = dict(title=SPEC["title"],title_ja=SPEC["title_ja"],
                   overview="Python show-and-tell, a brief history of face recognition, four detector demos, and a hands-on OpenCV face detection lab.",
                   overview_ja="先週のPython作品発表、顔認識の歴史とライブラリ比較、OpenCVで顔を見つける実験。")
    for key,value in entries.items():
        front = re.sub(r"^"+key+r":.*$",key+": "+value,front,flags=re.M)
    sections = [
        ("In-Class Notebook",("画像を読んで顔の枠を表示。画像を入れ替え、検出の設定を一つずつ試す。",
                             "Load an image, draw face boxes, then swap the picture and change one detector setting at a time.")),
        ("In-Class Challenge",ACTIVITY),
        ("Take-Home Assignment",HOMEWORK),
    ]
    body = "".join(f"## {name}\nEN: {en}\nJP: {ja}\n" for name,(ja,en) in sections)
    body += """## Resources
- [Week 11 Lecture — From faces to boxes](weeks/week-11/lecture.html) {lecture}
- [VS Code code lab](weeks/week-11/face-lab.html) {support}
- [実行例 / Worked examples](weeks/week-11/practice.ipynb) {fundamentals}
- [Challenge and files](weeks/week-11/challenge.html) {challenge}
- [Homework and submission](weeks/week-11/challenge.html#homework) {homework}
- [Student work from 2025](weeks/week-11/last-year.html) {support}
- [Final Project Requirements](content/final-project.md) {support}
"""
    c.write(path,"---"+front.rstrip()+"\n---\n"+body)
