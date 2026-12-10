"""Build Week 11 and capture the detector results used in the HTML deck."""

import base64
import contextlib
import csv
import html
import io
import json
import re
import zipfile

import vision_exercises
import vision_gallery
import vision_tutorial
import vision_yolo


DECK_VERSION = "20261210-face-blur"
CHALLENGE_VERSION = "20261210-open-project"
LECTURE_VERSION = "20261210-project-results"
DATE = "2026-12-10"
RELEASE = DATE + "T12:00:00+09:00"
DUE = "2026-12-16"
SLIDES = (
    "show-tell", "movie", "airport", "london", "brussels", "detroit", "three-questions", "match",
    "predict", "stages", "detect", "draw", "run-script", "swap", "face-comparison", "yolo-labels", "yolo-objects", "tune", "extend",
    "face-blur", "face-remix", "face-remix-code", "video-result", "video-code",
    "run-notebook", "past-projects", "past-project-minecraft", "past-project-faces",
    "challenge", "homework", "project-intro", "project", "project-checks",
)
SPEC = dict(title="From faces to boxes", title_ja="顔を見つけるPython",
            date=DATE, due=DUE, slides=SLIDES)

BLEDSOE_DIAGRAM = "https://media.wired.com/photos/5e0fd872e3c859000832965f/master/w_1600,c_limit/WI020120_FF_WoodyBledsoe_03.jpg"
MIT_DEMO = "https://vismod.media.mit.edu/vismod/demos/facerec/feret.html"
MIT_RESULT = "https://vismod.media.mit.edu/vismod/demos/facerec/Images/feret_photobook.gif"
MOVIE_CLIP = "https://www.youtube.com/watch?v=901lYbPmqu4"
MOVIE_FRAME = "https://i.ytimg.com/vi/901lYbPmqu4/mqdefault.jpg"
MALL_CLIP = "https://www.youtube.com/watch?v=oBaiKsYUdvg"
MALL_FRAME = "https://i.ytimg.com/vi/oBaiKsYUdvg/mqdefault.jpg"
NARITA_VIDEO = "https://www.youtube.com/watch?v=FQWEcAWLxa4"
NARITA_GUIDE = "https://www.narita-airport.jp/html/faceexpress/ja/index.html"
NARITA_CAMERA = "https://www.aviationwire.jp/wp-content/uploads/2021/04/210413_0198_rjaa_naa_nec_jal-640.jpg"
NARITA_GATE = "https://www.aviationwire.jp/wp-content/uploads/2021/04/210413_0590_rjaa_naa_nec_jal-640.jpg"
HANEDA_VIDEO = "https://www.youtube.com/watch?v=CsnzrLurP00"
HANEDA_FRAME = "https://i.ytimg.com/vi/CsnzrLurP00/mqdefault.jpg"
LONDON_VIDEO = "https://www.youtube.com/watch?v=h7XQ3K1EBlY"
LONDON_FRAME = "https://i.ytimg.com/vi/h7XQ3K1EBlY/maxresdefault.jpg"
LONDON_POLICY = "https://www.met.police.uk/police-forces/metropolitan-police/areas/about-us/about-the-met/facial-recognition-technology/"
BRUSSELS_VIDEO = "https://www.youtube.com/watch?v=EIWXPP1KPHk"
BRUSSELS_ORIGINAL = "https://www.theguardian.com/world/video/2016/mar/28/brussels-bombing-suspect-airport-cctv-video"
BRUSSELS_ARTICLE = "https://www.brusselstimes.com/brussels/37264/the-man-in-the-hat-identified-thanks-to-fbi-software/"
BRUSSELS_FRAME = "https://api.brusselstimes.com/wp-content/uploads/2016/04/k2_items_src_86ba837db3442742cdc94a4b3902235d.jpg"
DETROIT_VIDEO = "https://www.youtube.com/watch?v=Tfgi9A9PfLU"
DETROIT_FRAME = "https://i.ytimg.com/vi/Tfgi9A9PfLU/mqdefault.jpg"
DETROIT_IMAGE = "https://fas.org/wp-content/uploads/2026/05/figure-01.png"
NASA = "https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.astronaut"

DETECT = '''from pathlib import Path

import cv2

folder = Path(__file__).resolve().parent
photo = "astronaut.png"
image = cv2.imread(str(folder / photo))
if image is None:
    raise FileNotFoundError(folder / photo)

height, width = image.shape[:2]
model = folder / "yunet.onnx"
score = 0.5
detector = cv2.FaceDetectorYN.create(str(model), "", (width, height), score)
_, matches = detector.detect(image)
faces = [] if matches is None else matches[:, :4].astype(int)
print(f"Face boxes in {photo}: {len(faces)}")'''

DRAW = '''for x, y, w, h in faces:
    top_left = (x, y)
    bottom_right = (x + w, y + h)
    cv2.rectangle(
        image, top_left, bottom_right, (0, 255, 0), 2
    )

cv2.imwrite(str(folder / "result.jpg"), image)'''

FALLBACK = '''import csv

with open("detected-boxes.csv", encoding="utf-8", newline="") as file:
    boxes = list(csv.DictReader(file))

for min_width in (20, 40):
    kept = 0
    for box in boxes:
        if int(box["w"]) >= min_width:
            kept += 1
    print(f"Width ≥ {min_width} px: {kept} of {len(boxes)} saved boxes")'''

VIDEO_LOOP_JA = "# 動画を1コマずつ読み、顔の枠を描いて保存する"
CHALLENGE_TITLE = ("何を作る？ 何を調べる？", "What will you build or investigate?")
HOMEWORK_TITLE = ("自由制作レポート", "Open-ended Python report")
ACTIVITY = (
    "授業で学んだことをヒントに、作ってみたいものや調べたいことに挑戦しよう。テーマも素材も自由。授業で扱っていないツールやライブラリも使えます。",
    "Use what you’ve learned to build something or explore a question that interests you. Choose your own topic and inputs, and try tools or libraries beyond class.",
)
CHALLENGE_IDEAS = (
    "例えば、動画に自分で考えた効果をつける、APIのデータを調べる、ミニゲームを作る。",
    "For example, design a video effect, investigate data from an API, or make a mini-game.",
)
CHALLENGE_STEPS = (
    ("テーマを決める", "Choose a direction",
     "何を作りたい？ 何を調べたい？ 自分の目的をMarkdownに書く。",
     "What would you like to make or find out? Describe your goal in Markdown."),
    ("試して見せる", "Build and show it",
     "使う素材や方法を選び、コードを試す。結果が伝わる形でNotebookに残す。",
     "Choose your inputs and approach, run your code, and show the result clearly in the notebook."),
    ("わかったことを書く", "Reflect",
     "試して発見したことや工夫したことを書く。授業で始めたNotebookを宿題で仕上げる。",
     "Note what you discovered or a choice you made. Finish the notebook you started in class for homework."),
)
REPORT_FILENAME = "<code>yoh_report.ipynb</code>"
HOMEWORK = (
    f"授業のNotebookを仕上げ、ファイル名の先頭に下の名前を付けてUNIPAに提出（例 {REPORT_FILENAME}）。"
    "目的、実行したコード、結果、わかったことを入れる。",
    f"Finish your in-class notebook and submit one <code>.ipynb</code> to UNIPA with your first name in the filename, for example {REPORT_FILENAME}. "
    "Include your purpose, executed code, your results, and what you learned.",
)
NOTEBOOK_DISPLAY = '''from IPython.display import Image, display

display(Image(filename="result.jpg"))'''
NOTEBOOK_SETUP = (
    f"VS CodeでNotebookを作成し、ファイル名の先頭に下の名前を付ける（例 {REPORT_FILENAME}）。"
    "Pythonカーネルを選ぶ。",
    f"Create a notebook in VS Code. Start the filename with your first name, for example {REPORT_FILENAME}. "
    "Select a Python kernel.",
)


def capture_examples(folder):
    """Run the displayed Python and save the actual annotated images."""
    import cv2

    folder = folder.resolve()
    results = {}
    for key, photo, filename in (
        ("orbit", "astronaut.png", "demo-orbit.jpg"),
        ("group", "reitaku.jpg", "detected-faces.jpg"),
    ):
        source = DETECT.replace('"astronaut.png"', f'"{photo}"')
        namespace = {"__file__": str(folder / "face_demo.py")}
        stdout = io.StringIO()
        with contextlib.chdir(folder), contextlib.redirect_stdout(stdout):
            exec(source, namespace)
            exec(DRAW.split("\n\n")[0], namespace)
        if not cv2.imwrite(str(folder / filename), namespace["image"], [cv2.IMWRITE_JPEG_QUALITY, 87]):
            raise OSError(f"Could not save {filename}")
        boxes = [tuple(map(int, row)) for row in namespace["faces"]]
        results[key] = dict(photo=photo, output=filename, summary=stdout.getvalue().strip(), boxes=boxes)
        if key == "group":
            with (folder / "detected-boxes.csv").open("w", encoding="utf-8", newline="") as file:
                writer = csv.writer(file, lineterminator="\n")
                writer.writerow(("x", "y", "w", "h"))
                writer.writerows(boxes)
    return results


def detector_paths(bi, p, picture, haar_output, yunet_output):
    def frame(path, alt, label, marks=""):
        return ('<figure><div class="vision-detector-photo">'+picture(path, alt)+marks
                +'</div><figcaption>'+bi(*label)+'</figcaption></figure>')

    def route(name, before, after, note):
        return ('<div class="vision-detector-path"><h3>'+name+'</h3>'
                '<div class="vision-detector-steps">'+before
                +'<span class="vision-detector-arrow" aria-hidden="true">→</span>'
                +after+'</div>'+p(*note, "vision-note")+'</div>')

    haar = route(
        "Haar",
        frame("demo-gray.png", "Grayscale portrait with the darker eye area and lighter cheek marked",
              ("グレースケールに変換", "Convert to grayscale"),
              '<span class="vision-tone vision-tone-dark" aria-hidden="true"></span>'
              '<span class="vision-tone vision-tone-light" aria-hidden="true"></span>'),
        frame(haar_output, "Haar face box drawn on the color portrait",
              ("元のカラー画像に枠を描く", "Draw on the original color photo")),
        ("目の周りは暗く、頬は明るい。Haarはこうした明るさの差を手がかりにする。",
         "The eye area is darker than the cheek. Haar looks for contrasts in brightness like this."),
    )
    yunet = route(
        "YuNet",
        frame("astronaut.png", "Original color portrait used directly as input to YuNet",
              ("カラー画像をそのまま入力", "Use the color image directly")),
        frame(yunet_output, "YuNet face box drawn on the color portrait",
              ("検出した位置に枠を描く", "Draw a box at the detected location")),
        ("YuNetにはカラー画像をそのまま渡せる。グレーへの変換は不要。",
         "YuNet accepts the color image directly and needs no grayscale conversion."),
    )
    return '<div class="vision-detector-paths">'+haar+yunet+'</div>'


def build(root, c):
    folder = root / "weeks/week-11"
    results = capture_examples(folder)
    library_results = json.loads((folder / "library-results.json").read_text())
    exercise_results = json.loads((folder / "vision-exercises.json").read_text())
    yolo_results = json.loads((folder / "yolo-results.json").read_text())
    yolo_face = json.loads((folder / "yolo-face-results.json").read_text())
    yolo_labels = json.loads((folder / "yolo-labels-results.json").read_text())
    yolo_objects = json.loads((folder / "yolo-objects-results.json").read_text())
    bi, p = c.bi, c.p
    slides = {}

    def slide(key, ja, en, body, layout=""):
        heading = "h1" if key == "show-tell" else "h2"
        slides[key] = (
            f'<section class="slide lesson-slide vision-slide {layout}" data-slide '
            f'data-ink-id="w11-vision-{key}" hidden><{heading}>{bi(ja, en)}</{heading}>{body}</section>'
        )

    def source(url, ja, en):
        return f'<a class="vision-source" href="{html.escape(url, quote=True)}" target="_blank" rel="noopener">{bi(ja, en)}</a>'

    def reveal(ja, en, body):
        return f'<details class="vision-reveal"><summary>{bi(ja, en)}</summary>{body}</details>'

    def picture(path, alt):
        return f'<img src="{html.escape(path, quote=True)}" alt="{html.escape(alt, quote=True)}" decoding="async">'

    def visual(image, alt, label, href=None):
        content = picture(image, alt)
        if href:
            content = f'<a href="{html.escape(href, quote=True)}" target="_blank" rel="noopener">{content}</a>'
        return '<figure class="vision-evidence">'+content+'<figcaption>'+bi(*label)+'</figcaption></figure>'

    def clip(image, alt, label, url):
        return ('<figure class="vision-evidence vision-clip"><a href="'+html.escape(url, quote=True)
                +'" target="_blank" rel="noopener">'+picture(image, alt)
                +'<span class="vision-clip-label"><span class="vision-play" aria-hidden="true">▶</span>'
                +bi(*label)+'</span></a></figure>')

    def lesson_links(items):
        return c.links(items, 11, "lecture.html", arrows=False)

    detected = results["orbit"]["output"]
    video_code = (folder / "face_video.py").read_text()
    video_loop = video_code.split(VIDEO_LOOP_JA + "\n", 1)[1].split("\ncap.release()", 1)[0].rstrip()
    challenge_phases = '<ol class="vision-phases">' + "".join(
        '<li><strong>' + bi(ja, en) + '</strong>' + p(ja_detail, en_detail) + '</li>'
        for ja, en, ja_detail, en_detail in CHALLENGE_STEPS
    ) + '</ol>'

    slide("show-tell", "先週の .py を見せ合おう", "Show us your .py",
          '<div class="vision-terminal" aria-hidden="true">$ python3 <strong>train.py</strong></div>'
          +'<div class="vision-ascii" aria-label="ASCII train">[==][==][__]&gt;o</div>'
          +p("2人の作品を実行。どの入力を変えると結果が変わる？",
             "Run two classmates’ scripts. Which input changes the result?", "lesson-lead")
          +lesson_links([("../../gallery.html?week=10", "みんなの作品", "Student gallery")]), "vision-opening")

    slide("movie", "広告があなたの名前を呼んだら？", "What if a billboard called you by name?",
          '<div class="vision-scenes">'
          +clip(MALL_FRAME, "John Anderton walks past personalized mall advertisements",
                ("モールの広告 · 約40秒", "Personalized ads at the mall · About 40 seconds"), MALL_CLIP)
          +clip(MOVIE_FRAME, "A spider robot searches an apartment in Minority Report",
                ("スパイダー・ロボットの捜索", "The spider robots search an apartment"), MOVIE_CLIP)
          +'</div>'+p("2002 · マイノリティ・リポート。映画の装置は目を読み取る。",
                       "2002 · Minority Report. The scanners in the film read eyes.", "vision-note"))

    slide("airport", "成田では、顔で搭乗できる", "At Narita, your face can get you on board",
          '<div class="vision-picture-pair">'
          +visual(NARITA_CAMERA, "A traveler registers at the Narita airport check-in machine",
                  ("チェックイン機で顔写真を登録", "Register a face photo at check-in"))
          +visual(NARITA_GATE, "A passenger demonstrates facial recognition at the Narita boarding gate",
                  ("搭乗口でカメラに顔を向ける", "Look at the camera at the boarding gate"))
          +'</div>'+p("Face Express · 使うかどうかは自分で選べる。",
                      "Face Express · Travelers choose whether to use it.", "vision-note")
          +source(NARITA_VIDEO, "成田空港の公式動画（日本語）▶", "Narita Airport’s official video (Japanese) ▶")
          +source(NARITA_GUIDE, "空港の写真つき案内", "Airport photo guide"))

    slide("london", "街を歩くだけで照合される", "What if walking down the street triggered a search?",
          '<div class="vision-case-spread">'
          +clip(LONDON_FRAME, "Metropolitan Police video preview of live facial recognition deployments",
                ("ロンドン警視庁の実際の映像 · 最初の33秒", "Met Police footage · Watch the first 33 seconds"), LONDON_VIDEO)
          +'<div>'+p("ロンドン · 2025", "London · 2025", "vision-case-date")
          +p("街頭カメラの顔を、警察のリストとリアルタイムで照合。候補が出ると警察官に知らせる。",
             "Street cameras compare faces against a police watchlist in real time and alert officers to a possible match.", "lesson-lead")
          +source(LONDON_POLICY, "ロンドン警視庁の説明", "Met Police explanation")+'</div></div>')

    slide("brussels", "テロ捜査で、防犯カメラの顔を照合", "A face match in a counterterrorism investigation",
          '<div class="vision-case-spread">'
          +clip(BRUSSELS_FRAME, "Airport CCTV showing the suspect whom Belgian police were trying to identify",
                ("ベルギー警察が公開した防犯カメラ映像 · BBC", "Police CCTV footage · BBC"), BRUSSELS_VIDEO)
          +'<div>'+p("ブリュッセル空港 · 2016", "Brussels Airport · 2016", "vision-case-date")
          +p("空港でのテロ事件後、捜査員は顔認識を使い、拘束した人物が映像の人物かを確かめた。",
             "After the airport attack, investigators used face recognition to help confirm that a man already in custody was the person in the footage.", "lesson-lead")
          +source(BRUSSELS_ORIGINAL, "空港内の短い映像 ▶", "Short airport clip ▶")
          +source(BRUSSELS_ARTICLE, "照合結果の報道", "Reporting on the match")+'</div></div>')

    slide("detroit", "この2枚、同じ人？", "Do these photos show the same person?",
          '<div class="vision-case-spread">'
          +visual(DETROIT_IMAGE, "A shop security camera image and the photo of Robert Williams returned as a candidate",
                  ("左：店の防犯カメラ　右：顔認識の候補", "Left: shop CCTV. Right: face recognition candidate."),
                  DETROIT_IMAGE)
          +'<div>'+p("デトロイト · 2020", "Detroit · 2020", "vision-case-date")
          +reveal("警察はどう判断した？", "What did the police decide?",
                  p("ロバート・ウィリアムズは別人だった。警察は彼を逮捕し、約30時間拘束した。",
                    "Robert Williams was the wrong person. Police arrested him and detained him for about 30 hours.")
                  +clip(DETROIT_FRAME, "Robert Williams in a video about his wrongful arrest",
                        ("本人の証言 · ACLU", "Hear from Robert Williams · ACLU"), DETROIT_VIDEO))
          +'</div></div>')

    slide("three-questions", "顔を使った3つの問い", "Three questions about a face",
          '<div class="vision-questions vision-image-reveals">'
          +reveal("どこに顔がある？", "Where is a face?",
                  visual(detected, "The face in the NASA portrait marked by OpenCV",
                         ("検出 · 顔の位置に枠","Detection · a box at the face")))
          +reveal("パスポートの本人？", "Does this face match the passport?",
                  clip(HANEDA_FRAME, "A traveler tries the Haneda Airport immigration gate",
                       ("羽田の入国審査 · 旅券写真との1対1照合", "Haneda immigration · One-to-one passport check"), HANEDA_VIDEO))
          +reveal("候補の中の誰？", "Who could it be?",
                  visual(DETROIT_IMAGE, "A police CCTV query and the face the system returned",
                         ("警察の画像検索 · 1対多","Police face search · One face against many")))
          +'</div>')

    slide("match", "顔 → 数字 → 照合", "Face → numbers → match",
          '<div class="vision-flow">'
          +visual(detected, "A face box drawn on the original portrait", ("顔の位置を探す","Locate the face"))
          +'<figure class="vision-evidence"><div class="vision-embedding" role="img" aria-label="Illustration of a feature vector">'
          +'<code>[ 0.8, −0.3, 0.5, … ]</code></div><figcaption>'
          +bi("数字の並びに変える（模式図）","Encode features as numbers (illustration)")+'</figcaption></figure>'
          +visual(MIT_RESULT,"MIT’s Photobook ranked gallery",("似ている顔を探す","Find similar faces"))
          +'</div>'+p("ここからは最初のステップ。顔がある場所をPythonで探そう。",
                      "Start with the first step. Use Python to find where a face is.", "vision-note")
          +reveal("1960年代にはどう測った？", "How did researchers measure faces in the 1960s?",
                  visual(BLEDSOE_DIAGRAM, "Woody Bledsoe’s early manual facial measurement diagram",
                         ("初期の顔の計測図 · 写真 Dan Winters / WIRED",
                          "Early facial measurements · Photo Dan Winters / WIRED"), BLEDSOE_DIAGRAM)))

    yunet_group = library_results["yunet"]["group"]
    comparison_runs = (
        (yunet_group["output"], "OpenCV · YuNet", "62枠", "62 face boxes"),
        (yolo_face["output"], "Ultralytics · YOLOv8n-face", "62枠", "62 face boxes"),
        ("demo-group.jpg", "OpenCV · Haar", "37枠", "37 face boxes"),
        (library_results["blaze"]["group"]["output"], "MediaPipe · BlazeFace", "0枠", "0 face boxes"),
        (library_results["skimage"]["group"]["output"], "scikit-image · LBP", "33枠", "33 face boxes"),
        (yolo_results["standard"]["output"], "Ultralytics · YOLO11n", "人物19枠", "19 person boxes"),
    )
    comparison = '<div class="vision-comparison-grid">'+''.join(
        visual(path, f"{name} output on the Reitaku group photo",
               (f"<strong>{name}</strong> · {ja}", f"<strong>{name}</strong> · {en}"), path)
        for path, name, ja, en in comparison_runs
    )+'</div>'
    slide("face-comparison", "同じ集合写真、6つの結果", "One group photo, six results",
          comparison+p("授業のコードは OpenCV YuNet。顔以外を探すときは、目的に合うモデルを選ぶ。",
                       "We’ll code with OpenCV YuNet. Choose a model trained for the thing you want to find.", "vision-note")
          +lesson_links([("face-lab.html#yolo-face","YOLOの顔検出コード（任意）","Optional YOLO face example")]),
          "vision-comparison")

    slide("yolo-labels", "YOLOの枠に名前とスコアを出す", "Show names and scores on YOLO boxes",
          '<div class="vision-split vision-results"><div>'
          +p("<code>labels=True</code> で「何を検出したか」、<code>conf=True</code> でそのスコアも表示する。",
             "<code>labels=True</code> shows the object class. <code>conf=True</code> adds its confidence score.", "lesson-lead")
          +c.code_html(vision_yolo.LABEL_SAVE)
          +p("<code>person</code> は人物クラス。数字は、この枠の検出スコア。",
             "<code>person</code> is the object class. The number is the confidence for this box.", "vision-note")
          +lesson_links([("face-lab.html#yolo-labels","全コードとモデル","Full code and model")])+'</div>'
          +visual(yolo_labels["output"],"YOLO person box with the model’s confidence shown in its label",
                  (yolo_labels["summary"],yolo_labels["summary"]),yolo_labels["output"])+'</div>')

    slide("yolo-objects", "机の上に、何が見つかる？", "What does YOLO find on the desk?",
          '<div class="vision-split vision-object-slide"><div>'
          +p("<code>classes</code> を省くと、モデルが知っている全クラスが対象になる。",
             "Omit <code>classes</code> to look for everything in the model’s set of classes.", "lesson-lead")
          +c.code_html(vision_yolo.OBJECTS_PREDICT)
          +p("同じ写真なのに、なぜスマホのスコアは低い？",
             "Why might the phone get a lower score in the same photo?", "vision-note")
          +lesson_links([("face-lab.html#yolo-objects","全コードと写真","Full code and photo")])+'</div><div>'
          +visual(yolo_objects["output"],"YOLO detects a mouse, laptop and cell phone with confidence labels",
                  (yolo_objects["summary"],yolo_objects["summary"]),yolo_objects["output"])
          +vision_yolo.DESK_CREDIT+'</div></div>')

    def switcher(items):
        controls, panels = [], []
        for index, (key, label, body) in enumerate(items):
            pressed = "false" if index else "true"
            hidden = " hidden" if index else ""
            controls.append(f'<button type="button" data-vision-select="{key}" aria-pressed="{pressed}">{label}</button>')
            panels.append(f'<section data-vision-panel="{key}"{hidden}>{body}</section>')
        return ('<div data-vision-switch><div class="vision-controls">'+''.join(controls)
                +'</div>'+''.join(panels)+'</div>')

    remix = exercise_results["remix"]
    slide("face-blur", "顔の枠の中だけぼかす", "Blur just the face boxes",
          '<div class="vision-split vision-results"><div>'
          +p("YuNetで顔の位置を見つける。<code>for</code> で顔を1つずつぼかす。",
             "Find the face boxes with YuNet. Blur one face at a time in a <code>for</code> loop.", "lesson-lead")
          +c.code_html("strength = 12\n\n"+vision_exercises.BLUR_PIXELS)
          +p("<code>strength</code> を大きくすると、ぼかしが強くなる。",
             "Raise <code>strength</code> for a stronger blur.", "vision-note")
          +lesson_links([("face-lab.html#face-blur","集合写真の結果と全コード","Group photo and full code")])
          +'</div><div class="vision-picture-pair vision-remix-closeup">'
          +visual("lab-yunet-portrait.jpg","Original astronaut with a face box",
                  ("顔の枠", "Face box"), "lab-yunet-portrait.jpg")
          +visual(remix["blur-portrait"]["output"],"Same astronaut with just the face box blurred",
                  ("枠の中をぼかす", "Blurred face box"), remix["blur-portrait"]["output"])
          +'</div></div>')
    group_photo = visual("reitaku.jpg", "Original Reitaku group photo", ("元の写真", "Original photo"), "reitaku.jpg")
    variants = []
    for key, label, alt in (
        ("remix-cat", ("ネコ", "Cat"), "Reitaku group photo with cat stickers over detected faces"),
        ("remix-portrait", ("同じ顔", "Same portrait"), "Reitaku group photo with the astronaut portrait over detected faces"),
    ):
        run = remix[key]
        count = run["summary"].split()[-1]
        result = visual(run["output"], alt, (f"{count}枠を差し替え", f"{count} boxes replaced"), run["output"])
        variants.append((key, bi(*label), '<div class="vision-picture-pair">'+group_photo+result+'</div>'))
    slide("face-remix", "全員、同じ顔に。", "Give everyone the same face",
          switcher(variants)
          +p("YuNetが見つけた枠だけ、同じ画像で上書きする。",
             "Paste the same image into each box YuNet finds.", "vision-note")
          +lesson_links([("face-lab.html#face-remix","使った画像とコード","Images and code")]))

    slide("face-remix-code", "枠の中だけ差し替える", "Replace the pixels inside the box",
          '<div class="vision-split vision-results"><div>'
          +p("<code>for</code> で顔の枠を1つずつ取り出す。",
             "Use a <code>for</code> loop to handle one face box at a time.", "lesson-lead")
          +c.code_html(vision_exercises.REMIX_PIXELS)
          +p("<code>resize</code> は (幅, 高さ)。画像の切り出しは <code>[yの範囲, xの範囲]</code>。",
             "<code>resize</code> takes (width, height). The image slice uses <code>[y range, x range]</code>.", "vision-note")
          +lesson_links([("face-lab.html#face-remix","全コードと実行手順","Full code and setup")])
          +'</div><div class="vision-picture-pair vision-remix-closeup">'
          +visual("lab-yunet-portrait.jpg","Original astronaut with a face box",
                  ("顔の枠", "Face box"), "lab-yunet-portrait.jpg")
          +visual(remix["remix-single-cat"]["output"],"Same astronaut with the face box replaced by a cat sticker",
                  ("差し替えた結果", "Replacement result"), remix["remix-single-cat"]["output"])
          +'</div></div>')

    slide("predict", "Pythonでできる？", "Can we do this with Python?",
          '<div class="vision-split vision-case"><figure>'+picture("astronaut.png","Public-domain NASA astronaut portrait")
          +source(NASA,"NASAの写真（scikit-image）","NASA photo via scikit-image")+'</figure><div>'
          +p("この写真から顔の位置を返す、小さなプログラムを作る。何個の枠が出る？",
             "Let’s write a short program that finds face locations in this image. How many boxes will it return?", "lesson-lead")
          +'</div></div>',"vision-editorial")
    slide("stages", "顔を探す2つの方法", "Two ways to find a face",
          detector_paths(bi, p, picture, "demo-haar-portrait.jpg",
                         library_results["yunet"]["portrait"]["output"]))
    slide("detect", "画像を読んで、顔を探す", "Read the image and find faces",
          c.code_html(DETECT, results["orbit"]["summary"]+"\n")
          +p("<code>yunet.onnx</code> が顔検出モデル。<code>detect()</code> で得た各結果の最初の4つが枠の位置と大きさ。",
             "<code>yunet.onnx</code> is the face model. The first four values returned for each detection give the box position and size.", "vision-note")
          +reveal("OpenCVの準備", "OpenCV setup",
                  c.code_html('python3 -m pip install "opencv-python>=4.8,<5"',language="shell")
                  +p('Windowsでは <code>python</code>、Notebookでは <code>%pip install "opencv-python&gt;=4.8,&lt;5"</code>。',
                     'On Windows use <code>python</code>. In a notebook use <code>%pip install "opencv-python&gt;=4.8,&lt;5"</code>.'))
          +lesson_links([("yunet.onnx","YuNetモデルをダウンロード","Download the YuNet model"),
                         ("face-lab.html#first-run","VS Codeで実行","Run it in VS Code"),
                         ("practice.ipynb","Notebookで実行","Run it in a notebook")]))
    slide("draw", "緑の枠を描いて保存", "Draw green boxes and save",
          '<div class="vision-split vision-results"><div>'
          +p("前のスライドのコードに続けて書く。", "Add this below the code on the previous slide.", "vision-note")
          +c.code_html(DRAW)
          +p("<code>x, y</code> は左上。幅 <code>w</code> と高さ <code>h</code> を足すと右下。OpenCVの色は青・緑・赤の順。",
             "<code>x, y</code> mark the top left. Add width <code>w</code> and height <code>h</code> for the other corner. OpenCV uses blue, green, red order.")
          +p("<code>result.jpg</code>","<code>result.jpg</code>","vision-note")+'</div>'
          '<figure class="vision-result">'+picture(results["orbit"]["output"],"Python output with green face boxes")
          +'<figcaption>'+html.escape(results["orbit"]["summary"])+'</figcaption></figure></div>'
          +lesson_links([("face_demo.py","face_demo.py をダウンロード","Download face_demo.py")]))
    slide("run-script", "ターミナルで .py を実行", "Run a .py file in the terminal",
          '<div class="vision-split vision-results"><div>'
          +p("<code>face_demo.py</code> 、<code>astronaut.png</code>、<code>yunet.onnx</code> を同じフォルダに置く。",
             "Put <code>face_demo.py</code>, <code>astronaut.png</code>, and <code>yunet.onnx</code> in the same folder.", "lesson-lead")
          +c.code_html("python3 face_demo.py", results["orbit"]["summary"]+"\n", language="shell")
          +p("Windowsでは <code>python face_demo.py</code>。ターミナルに件数が出て、<code>result.jpg</code> ができる。",
             "On Windows use <code>python face_demo.py</code>. The terminal shows the count and the script saves <code>result.jpg</code>.", "vision-note")
          +lesson_links([("face_demo.py","face_demo.py をダウンロード","Download face_demo.py"),("face-lab.html#first-run","準備と実行","Setup and run")])
          +'</div>'+visual(detected,"Result saved by face_demo.py",("result.jpg","result.jpg"))+'</div>')
    slide("run-notebook", "自分の実験をNotebookに残す", "Record your experiment in a notebook",
          '<div class="vision-split vision-results"><div>'
          +p(*NOTEBOOK_SETUP, "vision-note")
          +p("この顔検出の例では、画像と <code>yunet.onnx</code> をNotebookと同じフォルダに置く。",
             "For this face detection example, put the image and <code>yunet.onnx</code> next to the notebook.", "vision-note")
          +'<div class="vision-markdown-example"><small>Markdown</small><strong>'
          +bi("問い　宇宙飛行士の顔は見つかる？", "Question · Can the detector find the astronaut’s face?")
          +'</strong></div>'
          +p("Pythonセルに検出と描画のコードを書く。ファイル位置の行は <code>folder = Path.cwd()</code> に変える。",
             "Put the detection and drawing code in Python cells. Use <code>folder = Path.cwd()</code> for the image folder.", "vision-note")
          +c.code_html(NOTEBOOK_DISPLAY)
          +p("<code>Run All</code> で実行。結果を見て、わかったことをMarkdownに書く。",
             "Use <code>Run All</code>, then add a Markdown cell explaining what you found.", "vision-note")
          +lesson_links([("practice.ipynb","実行済みNotebookを見る","Open the executed notebook")])
          +'</div>'+visual(detected,"Notebook output displaying the detected face",("Notebookの出力 · 1枠","Notebook output · 1 box"))+'</div>')
    slide("swap", "同じコードで集合写真を試す", "Run the same code on a group photo",
          '<div class="vision-split vision-results"><div>'
          +p("<code>face_demo.py</code> で画像名を1行変えて再実行。",
             "Change one line in <code>face_demo.py</code> and run it again.", "lesson-lead")
          +c.code_html('photo = "reitaku.jpg"')
          +lesson_links([("face-lab.html#swap","実行手順","Run this example")])+'</div>'
          +visual(yunet_group["output"],"YuNet face boxes on the Reitaku group photo",
                  ("YuNet · 62枠","YuNet · 62 face boxes"),yunet_group["output"])+'</div>')
    tuned = exercise_results["tuned"]["yunet"]
    slide("tune", "検出のしきい値を変える", "Change the detection threshold",
          c.code_html("score = 0.85")
          +'<div class="vision-picture-pair">'
          +visual(yunet_group["output"],"YuNet group photo with the default threshold",
                  ("0.50 · 62枠","0.50 · 62 boxes"),yunet_group["output"])
          +visual(tuned["output"],"Same photo with a stricter YuNet threshold",
                  ("0.85 · 57枠","0.85 · 57 boxes"),tuned["output"])+'</div>'
          +p("値を上げると、スコアの高い枠だけが残る。",
             "Raise the threshold to keep only higher-scoring boxes.", "vision-note"))
    slide("extend", "件数だけでなく、枠の位置も出す", "Print a box-by-box summary",
          c.code_html('for x, y, w, h in faces:\n    print(f"left={x}, top={y}, width={w}, height={h}")',
                      ''.join(f"left={x}, top={y}, width={w}, height={h}\n" for x,y,w,h in results["orbit"]["boxes"]))
          +p("まず宇宙飛行士の写真で1つの枠を確認。この4つの値が、ぼかす場所を決める。",
             "Check one box on the astronaut photo. These four values tell us exactly where to blur.", "lesson-lead")
          +reveal("次に変えるなら？","What could you change next?",
                  p("小さい枠を除く、大きさ順に並べる、CSVに保存する。目的に合わせて1つ選ぶ。",
                    "Try filtering small boxes, sorting by size or saving the coordinates to CSV.")))
    slide("past-projects", "国会写真を色分け", "Color-coding Diet photos",
          visual(vision_gallery.DIET_PHOTO+"?raw=true",
                 "Student output with color-coded boxes on a Diet photo",
                 ("2025年の学生作品 · 目の開き方と顔の向きを色分け",
                  "2025 student project · The colors mark eye closure and head direction"),
                 vision_gallery.DIET_PHOTO),
          "vision-past-result")
    slide("past-project-minecraft", "Minecraftの村人を数える", "Counting Minecraft villagers",
          visual("student-villagers-2.webp","Seventeen YOLO boxes in a Minecraft village square",
                 ("2025年の学生作品 · 自分で学習させたYOLOで17枠",
                  "2025 student project · 17 boxes from a student-trained YOLO model"),
                 "student-villagers-2.webp"),
          "vision-past-result")
    slide("past-project-faces", "群衆と水中の顔を探す", "Finding faces in crowds and underwater",
          '<figure class="vision-student-numbers vision-past-counts">'
          '<div><strong>6</strong><span>'+bi("群衆の写真1","Crowd photo 1")+'</span></div>'
          '<div><strong>27</strong><span>'+bi("群衆の写真2","Crowd photo 2")+'</span></div>'
          '<figcaption>'+bi("2025年の学生作品 · 記録された検出数。水中の写真でも試した。",
                            "2025 student project · Recorded face-box counts. The student also tested underwater photos.")
          +'</figcaption></figure>'
          +lesson_links([("last-year.html","2025年の作品ギャラリー","2025 project gallery")]),
          "vision-past-result")
    slide("challenge", *CHALLENGE_TITLE,
          p(*ACTIVITY, "lesson-lead")
          +challenge_phases
          +p(*CHALLENGE_IDEAS, "vision-note")
          +lesson_links([("challenge.html","チャレンジ","Challenge"),("last-year.html","2025年の作品","2025 projects")]))
    slide("homework", "授業で始めたNotebookを仕上げる", "Finish the notebook you started in class",
          p(*HOMEWORK, "lesson-lead")
          +p("12月16日 23:59 JST · UNIPA", "December 16 at 11:59 PM JST · UNIPA", "vision-note")
          +lesson_links([("challenge.html#homework","提出の詳細","Submission details")]))
    slide("project-intro", "最終作品", "Final project",
          p("これまでに学んだPythonで、何を作る？",
            "What will you build with the Python you’ve learned?", "vision-project-question"),
          "vision-project-hero")
    slide("project", "最終作品｜誰のために、何を作る？", "Final project · What will you make, and for whom?",
          p("データ調査か、小さな道具・ゲームを一つ。これまでの課題を改良してもOK。",
            "Make one data investigation, small tool, or game. You can build on a weekly assignment.", "lesson-lead")
          +'<dl class="vision-list vision-project-list">'
          +'<dt>'+bi("例", "Example")+'</dt><dd>'
          +bi("通学する人向けに、二つの都市の雨予報を比べて、傘がいる日を表示する。",
              "A tool for commuters that compares two cities’ rain forecasts and flags days to bring an umbrella.")+'</dd>'
          +'<dt>'+bi("コードの条件", "Required Python")+'</dt><dd>'
          +bi("異なる入力や設定2つで実行。意味のあるループと条件分岐、引数と戻り値を持つ関数。",
              "Run with two inputs or settings. Use a meaningful loop and condition, and a function with a parameter and a return value.")+'</dd></dl>'
          +p("画像認識・GUI・ライブAPIは任意。", "Image recognition, a GUI, and live APIs are optional.", "vision-note"))
    slide("project-checks", "最終作品｜どう確かめて、何を出す？", "Final project · Test and submit",
          '<dl class="vision-list vision-project-list">'
          +'<dt>'+bi("テスト3つ", "Three checks")+'</dt><dd>'
          +bi("普通の入力、端のケースや失敗する入力、人や資料との照合。",
              "A normal input, an edge or failure case, and a result checked with a person or source.")+'</dd>'
          +'<dt>'+bi("提出物", "Submit")+'</dt><dd>'
          +bi("動くNotebookまたは.py、必要ファイル、README、テスト、修正と振り返り。AIを使った場合は、提案をどう確かめたかも書く。",
              "Runnable notebook or .py, needed files, a README, tests, one revision, and a brief reflection. If you used AI, say how you checked its help.")+'</dd>'
          +'<dt>'+bi("コードを二か所説明", "Explain two code excerpts")+'</dt><dd>'
          +bi("ループなら何を順に処理する？ 関数なら何を受け取り、何を返す？ 結果を作品のどこで使う？ 自分のコードで説明する。",
              "What does your loop go through? What goes into your function and what comes back? Use your own code to explain how your project uses each result.")+'</dd></dl>'
          +p("12/10 テーマを決める → 12/17 機能を一つ動かす → 1/7 クラスメイトに試してもらい、修正。提出は完成版のみ。",
             "Dec 10: choose an idea → Dec 17: get one feature working → Jan 7: peer-test and revise. Submit only the finished project.", "vision-note")
          +p("2027年1月13日（水）23:59 JST · UNIPA · 成績の20%",
             "UNIPA · Wednesday, January 13, 2027 at 11:59 PM JST · 20% of the course grade", "lesson-lead")
          +lesson_links([("../../final-project.html","最終作品の要項・採点基準","Full requirements and rubric")]))

    slide("video-code", "動画は、画像の連続", "A video is a sequence of images",
          '<div class="vision-split vision-video-code"><div>'+c.code_html(video_loop)+'</div><div>'
          +p("写真と同じYuNetを使う。<code>while</code> で次のコマを読み、<code>for</code> でそのコマの顔に枠を描く。",
             "Use the same YuNet model as for photos. <code>while</code> reads the next frame and <code>for</code> draws its face boxes.", "lesson-lead")
          +c.code_html("python3 face_video.py",language="shell")
          +p("Windowsは <code>python face_video.py</code>。", "On Windows use <code>python face_video.py</code>.", "vision-note")
          +lesson_links([("face-lab.html#video","全コード・モデル・素材","Full code, model, and clip")])
          +'</div></div>')
    slide("video-result", "ポスターにも枠がつく？", "Does the poster get a face box too?",
          vision_tutorial.video_player(bi)
          +p("OpenCV YuNet · 24コマ/秒 · 顔の場所を1コマずつ検出",
             "OpenCV YuNet · 24 fps · Face locations detected frame by frame", "vision-note")
          +lesson_links([("face-lab.html#video","コードと元動画","Code and original clip")]))

    assert slides.keys() == set(SLIDES)
    header = ('<header class="lecture-header"><a id="lecture-return" href="../../agenda.html?open=11#week-11">← '
              +bi("授業予定","Agenda")+'</a><span class="lecture-mark">PRG / 26–2</span>'
              '<button id="language-toggle" class="language-toggle" type="button">EN</button></header>')
    nav = ('<nav class="slide-controls" aria-label="Slide navigation"><div class="slide-nav-group">'
           '<button id="previous-slide" type="button">←</button><span id="slide-count"></span>'
           '<button id="next-slide" type="button">→</button></div>'
           '<button id="slide-fullscreen" class="slide-fullscreen" type="button" aria-pressed="false">⛶</button></nav>')
    deck_version = LECTURE_VERSION
    head = c.page_head("Week 11 · "+SPEC["title"],"course-decks.css","course-decks.js",deck_version)
    assets = ('<link rel="stylesheet" href="../../assets/slide-annotations.css">'
              '<script src="../../assets/slide-annotations.js" defer></script>'
              '<script src="../../assets/slide-swipe.js" defer></script>'
              f'<link rel="stylesheet" href="vision.css?v={deck_version}"><script src="vision.js?v={deck_version}" defer></script>')
    c.write(folder/"lecture.html", head+assets+'</head>'
            f'<body class="lecture-page course-deck vision-deck" data-week="11" data-release="{RELEASE}">'+header+
            '<main><div id="slides-view" class="view">'+nav+'<div class="slide-stage">'+''.join(slides[key] for key in SLIDES)+
            '</div></div></main><script id="lesson-data" type="application/json">{}</script>'
            '</body></html>\n')
    c.write(folder/"face_demo.py",DETECT+'\n\n'+DRAW+'\n')
    c.write(folder/"blur_faces.py",vision_exercises.BLUR_FACES+"\n")
    c.write(folder/"replace_faces.py",vision_exercises.REPLACE_FACES+"\n")
    build_materials(root, folder, c, header, results)
    c.write(folder/"yolo_labels.py",vision_yolo.LABEL_CODE+"\n")
    c.write(folder/"yolo_objects.py",vision_yolo.OBJECTS_CODE+"\n")
    vision_tutorial.build(folder, c, LECTURE_VERSION, RELEASE, DETECT, DRAW, results, exercise_results,
                          yolo_face, yolo_labels, yolo_objects, yunet_group, video_code)
    vision_gallery.build(folder, c, DECK_VERSION, RELEASE)


def build_materials(root, folder, c, header, results):
    bi, p = c.bi, c.p
    image_files = ("astronaut.png", "reitaku.jpg")
    resources = [
        ("face-lab.html","VS Codeの手順と実行例","VS Code walkthrough and examples"),
        ("starter-files.zip","練習ファイル一式","Starter pack"),
        ("face_demo.py","短いPythonスクリプト","Minimal Python script"),
        ("astronaut.png","入力画像1","Input image 1"),
        ("reitaku.jpg","入力画像2（麗澤）","Input image 2 (Reitaku)"),
        ("detected-boxes.csv","配布済みの検出座標","Cached detection CSV"),
        ("practice.ipynb","実行例Notebook","Worked-example notebook"),
    ]
    version = CHALLENGE_VERSION
    hero = (
        '<div class="vision-challenge-hero"><div><h1>'+bi(*CHALLENGE_TITLE)+'</h1>'
        +p(*ACTIVITY, "lesson-lead")
        +'<nav class="lesson-links" aria-label="Page sections">'
        +'<a href="#start">'+bi("Notebookを作る","Start the notebook")+'</a>'
        +'<a href="#homework">'+bi("提出方法","How to submit")+'</a></nav></div>'
        +'<figure class="vision-evidence"><img src="remix-cat.jpg" width="1200" height="800" '
        'alt="Group photo with cat stickers in the face boxes detected by YuNet">'
        '<figcaption><strong>'+bi("作例｜集合写真の顔をネコに","Example · Give each detected face a cat sticker")+'</strong>'
        +'<br>'+bi("YuNetが見つけた62枠を差し替えた。","The script replaced the 62 boxes YuNet found.")
        +'</figcaption></figure></div>'
    )
    steps = (
        '<section class="vision-challenge-steps" aria-labelledby="report-steps"><h2 id="report-steps">'
        +bi("Notebookに書く3つのこと","Three things to put in your notebook")
        +'</h2><ol>'+''.join(
            '<li><span class="vision-cell-kind">'+kind+'</span><h3>'+bi(ja,en)+'</h3>'+p(ja_detail,en_detail)+'</li>'
            for (ja,en,ja_detail,en_detail),kind in zip(CHALLENGE_STEPS, ("Markdown","Python","Markdown"), strict=True)
        )+'</ol>'+p(*CHALLENGE_IDEAS)+'</section>'
    )
    setup = (
        '<section class="vision-challenge-setup" aria-labelledby="start"><h2 id="start">'
        +bi("Notebookを始める","Start your notebook")+'</h2>'+p(*NOTEBOOK_SETUP)
        +p("下の教材は、顔検出を試したい人向けの作例です。",
           "The materials below are examples for anyone who wants to try face detection.")
        +c.links([("starter-files.zip","練習ファイル一式をダウンロード","Download starter files"),
                  ("face-lab.html","VS Codeのコード例","VS Code code samples"),
                  ("practice.ipynb","実行例Notebook","Worked-example notebook")],11,"challenge.html",arrows=False)
        +'<details class="vision-reveal"><summary>'+bi("ファイルを個別にダウンロード","Download individual files")+'</summary>'
        +'<div class="lesson-links">'+''.join(vision_tutorial.image_download(bi, name) for name in image_files)+'</div>'
        +c.links([("yunet.onnx","YuNetモデルをダウンロード","Download the YuNet model"),
                  ("face_demo.py","face_demo.py をダウンロード","Download face_demo.py")],11,"challenge.html",arrows=False)
        +'</details><details class="vision-reveal" id="saved-boxes"><summary>'
        +bi("OpenCVが動かない場合","If OpenCV is unavailable")+'</summary>'
        +p("配布の写真で「大きな顔の枠はいくつ？」などの問いを立てる。結果に「保存済み座標」と記す。",
           "Ask a question such as “How many large face boxes are there?” Label your results as saved detections.")
        +c.links([("detected-boxes.csv","配布済みの検出座標","Cached detection CSV"),
                  ("detected-faces.jpg","YuNetの保存済み画像","Image with the saved YuNet boxes")],11,"challenge.html",arrows=False)
        +c.code_html(FALLBACK)+'</details></section>'
    )
    submission = (
        '<section class="vision-challenge-submit" aria-labelledby="homework"><h2 id="homework">'
        +bi("宿題・提出","Homework and submission")+'</h2>'
        +f'<time datetime="{DUE}T23:59:00+09:00">'+bi("12月16日 23:59 JST","December 16 · 11:59 PM JST")+'</time>'
        +p("授業で始めたNotebookを仕上げて、<code>Run All</code> で実行し、出力を残して保存。",
           "Finish the notebook you started in class. Run all cells and save with the outputs visible.")
        +p("目的、使ったコード、結果、わかったことを残す。データや素材を使った場合は出典も書く。",
           "Include your goal, code, results, and what you learned. Credit any data or materials you used.")
        +p(f"Notebookのファイル名の先頭に下の名前を付ける（例 {REPORT_FILENAME}）。"
           "<strong><code>.ipynb</code> を1つ</strong> UNIPAへ。",
           f"Start the filename with your first name, for example {REPORT_FILENAME}, "
           "and submit <strong>one <code>.ipynb</code></strong> to UNIPA.")
        +'</section>'
    )
    related = c.links([("lecture.html","講義スライド","Lecture slides"),
                       ("last-year.html","2025年の学生作品","2025 student work"),
                       ("../../final-project.html","最終作品の要項","Final project requirements")],11,"challenge.html",arrows=False)
    head = c.page_head("Week 11 · "+HOMEWORK_TITLE[1],"course-pages.css","course-page.js",version)
    c.write(folder/"challenge.html",head+vision_tutorial.code_assets(version)+f'</head><body class="course-challenge vision-challenge" data-release="{RELEASE}">'+header
            +'<main id="course-page" hidden>'+hero+steps+'<div class="vision-challenge-details">'+setup+submission+'</div>'
            +related+'</main></body></html>\n')
    stdout = io.StringIO()
    with contextlib.chdir(folder), contextlib.redirect_stdout(stdout):
        exec(FALLBACK,{})
    detect_cell = c.codecell(DETECT.replace("Path(__file__).resolve().parent", "Path.cwd()"),
                             results["orbit"]["summary"]+"\n", 1)
    draw_cell = c.codecell(DRAW, count=2)
    display_cell = c.codecell(NOTEBOOK_DISPLAY, count=3)
    image = base64.b64encode((folder/results["orbit"]["output"]).read_bytes()).decode("ascii")
    display_cell["outputs"] = [dict(output_type="display_data", metadata={},
                                    data={"image/jpeg": image, "text/plain": "<IPython.display.Image object>"})]
    for cell in (detect_cell, draw_cell, display_cell):
        cell["metadata"]["tags"] = ["opencv"]
    install_cell = c.codecell('%pip install "opencv-python>=4.8,<5"')
    install_cell["metadata"]["tags"] = ["install"]
    practice = [
        c.mdcell('# 宇宙飛行士の顔は見つかる？ / Can we find the astronaut’s face?\n\n'
                 '`astronaut.png` と `yunet.onnx` をNotebookと同じフォルダに置き、上から実行する。\n\n'
                 'Put `astronaut.png` and `yunet.onnx` beside this notebook and run the cells in order.'),
        install_cell,
        c.mdcell("## 顔を探す / Detect faces\n画像を読み、顔の枠の数を数える。 / Load the image and count the face boxes."),
        detect_cell,
        c.mdcell("## 結果を表示 / Show the result\n元のカラー画像に緑の枠を描き、保存した画像を表示する。 / Draw the boxes on the color photo, then show the saved image."),
        draw_cell,
        display_cell,
        c.mdcell("## わかったこと / Finding\n1つの枠が顔と重なった。この写真では顔を1つ見つけた。 / The one box overlaps the astronaut’s face."),
        c.mdcell("## OpenCVが使えない場合 / Saved YuNet boxes\n`detected-boxes.csv` を同じフォルダに置く。 / Put the CSV beside the notebook."),
        c.codecell(FALLBACK,stdout.getvalue(),4),
    ]
    clean_practice = [
        dict(cell, outputs=[], execution_count=None) if cell["cell_type"] == "code" else cell
        for cell in practice
    ]
    c.notebook(folder/"practice-preview.ipynb",practice)
    for name in ("practice.ipynb","week-11-in-class-modules.ipynb"):
        c.notebook(folder/name,clean_practice)
    challenge = [
        c.mdcell("# 自由制作レポート / Open-ended Python report\n\n"
                 "## 目的 / Purpose\n何を作りたい？ 何を調べたい？ / What would you like to build or find out?"),
        c.codecell("# コードを試し、結果を見せる / Run your code and show the result"),
        c.mdcell("## わかったこと / Reflection\n試して何を発見した？ どんな工夫をした？ / What did you discover or decide along the way?"),
    ]
    c.notebook(folder/"challenge-starter.ipynb",challenge)
    c.notebook(folder/"challenge-face-detection.ipynb",clean_practice+challenge)
    files = [name for name,_,_ in resources if not name.endswith((".zip", ".html"))]
    files += ["yunet.onnx","yunet-LICENSE.txt","demo-orbit.jpg","detected-faces.jpg"]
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
                   overview="Run last week’s Python projects, explore face detection in photos and video, then start a Python project of your choice.",
                   homework_title=HOMEWORK_TITLE[1], homework_title_ja=HOMEWORK_TITLE[0],
                   overview_ja="先週のPython作品を実行。写真や動画の顔検出を試し、自分で選んだテーマにPythonで挑戦する。")
    for key,value in entries.items():
        front = re.sub(r"^"+key+r":.*$",key+": "+value,front,flags=re.M)
    sections = [
        ("In-Class Notebook",("新しいNotebookを作り、Markdownで目的を書き、Pythonのコードと結果を残す。実行例を試すには、画像とモデルをNotebookと同じフォルダに保存する。",
                             "Create a notebook with your goal in Markdown, Python code, and visible results. To run the worked example, save the image and model in the same folder as the notebook.")),
        ("In-Class Challenge",ACTIVITY),
        ("Take-Home Assignment",HOMEWORK),
    ]
    body = "".join(f"## {name}\nEN: {en}\nJP: {ja}\n" for name,(ja,en) in sections)
    body = body.replace("<code>", "`").replace("</code>", "`")
    body += """## Resources
- [Week 11 Lecture — From faces to boxes](weeks/week-11/lecture.html) {lecture}
- [VS Code code lab](weeks/week-11/face-lab.html) {support}
- [動画で顔を探す / Video face detection](weeks/week-11/face-lab.html#video) {support}
- [実行例 / Worked examples](weeks/week-11/practice.ipynb) {fundamentals}
- [astronaut.png](weeks/week-11/astronaut.png) {notebook-asset}
- [yunet.onnx](weeks/week-11/yunet.onnx) {notebook-asset}
- [Challenge and files](weeks/week-11/challenge.html) {challenge}
- [Homework and submission](weeks/week-11/challenge.html#homework) {homework}
- [Student work from 2025](weeks/week-11/last-year.html) {support}
- [Final Project Requirements](content/final-project.md) {support}
"""
    c.write(path,"---"+front.rstrip()+"\n---\n"+body)
