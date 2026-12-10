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


VERSION = "20261209-video-challenge"
DATE = "2026-12-10"
RELEASE = DATE + "T12:00:00+09:00"
DUE = "2026-12-16"
SLIDES = (
    "show-tell", "movie", "airport", "london", "brussels", "detroit", "three-questions", "match",
    "predict", "stages", "detect", "draw", "swap", "tune", "extend",
    "limits", "lab-yunet", "lab-blaze", "lab-skimage", "lab-yolo", "lab-yolo-face",
    "face-comparison", "tool-choice", "tune-libraries", "image-projects",
    "challenge", "homework", "project", "project-checks", "video-code", "video-result",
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
ACTIVITY = (
    "顔検出器が迷う場面を探そう。画像か設定を1つ変え、2つの結果を友だちに見せて、枠を一緒に確かめる。",
    "Find a case that trips up the detector. Change one image or setting, then show both results to a classmate and inspect the boxes together.",
)
CHALLENGE_STEPS = (
    ("5分 · 予想", "5 min · Predict",
     "何を変えると、見落としや誤検出が起きそう？",
     "What change might cause a missed face or a false box?"),
    ("15分 · 実験", "15 min · Test",
     "2回実行し、画像と枠の数を残す。変えるのは1つだけ。",
     "Run twice and save the two images and box counts. Keep the rest the same."),
    ("10分 · 見せ合い", "10 min · Compare",
     "友だちと見比べ、気づいた枠を1つ示す。次に試すことをメモ。",
     "Compare with a classmate. Point to one box worth checking and note what to try next."),
)
HOMEWORK = (
    "授業の比較を1つの実験レポートにまとめ、結果2つ・気づいたこと・友だちの指摘を残す。"
    "最終作品の1ページ計画（使う人または問い・入力・出力・必要ファイル・テスト3つ）と一緒にUNIPAへ。",
    "Turn your in-class comparison into a short report with two results, a finding, and one piece of peer feedback. "
    "Submit it to UNIPA with a one-page final project plan covering the user or question, input, output, needed files, and three checks.",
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
        namespace = {"__file__": str(folder / "face_demo.py")}
        stdout = io.StringIO()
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
    bi, p = c.bi, c.p
    slides = {}

    def slide(key, ja, en, body, layout=""):
        heading = "h1" if key == "show-tell" else "h2"
        slides[key] = (
            f'<section class="slide lesson-slide vision-slide {layout}" data-slide '
            f'data-ink-id="w11-vision-{key}" hidden><{heading}>{bi(ja, en)}</{heading}>{body}</section>'
        )

    def source(url, ja, en):
        return f'<a class="vision-source" href="{html.escape(url, quote=True)}" target="_blank" rel="noopener">{bi(ja, en)} ↗</a>'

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
            +p('この部分を <code>face_demo.py</code> で置き換えて実行。', 'Replace this part in <code>face_demo.py</code> and run the script again.', 'vision-note')
            +(p('枠が減った場所を見て、誤検出と見落としを区別しよう。','Check the boxes that disappeared. Were they false alarms or real faces?') if detail else '')
            +'</div></div></div>'
        )

    detected = results["orbit"]["output"]
    group = results["group"]["output"]
    misses = library_results["blaze"]["group"]["output"]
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

    slide("limits", "同じ写真。違う結果。", "Same photo. Different results.",
          '<div class="vision-picture-pair">'
          +visual(group, "The group photograph with 37 OpenCV Haar detection boxes",
                  ("OpenCV Haar · 37枠","OpenCV Haar · 37 boxes"))
          +reveal("別の検出器では？", "Reveal a second detector",
                  visual(misses, "The same group photograph with no detections from short-range BlazeFace",
                         ("BlazeFace（近距離用）· 0枠","BlazeFace (short range) · 0 boxes")))
          +'</div>'+p("写っている人は同じ。枠はいくつ正しい？",
                        "The people are the same. How many boxes are right?", "vision-note"))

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

    examples = (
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
        if name == "blaze":
            before, draw = code.split("\n\nimage = Image.open",1)
            snippet = (c.code_html(before.replace("from PIL import Image, ImageDraw\n",""))
                       +reveal("枠と点を描くコードを開く","Show the drawing code",
                               p("上のコードの下に追加。", "Add this below the detection code.", "vision-note")
                               +c.code_html("from PIL import Image, ImageDraw\n\nimage = Image.open"+draw)))
        slide("lab-"+name, title, title,
              p(*description,"vision-note")+'<div class="vision-library-layout"><div>'+snippet+'</div>'
              +outputs+'</div>'+lesson_links(
                  [("face-lab.html#"+name,"コードと画像を見る","Open code and results")]))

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
          +'</div></div>',"vision-editorial")
    slide("stages", "顔を探す2つの方法", "Two ways to find a face",
          detector_paths(bi, p, picture, results["orbit"]["output"],
                         library_results["yunet"]["portrait"]["output"]))
    slide("detect", "画像を読んで、顔を探す", "Read the image and find faces",
          c.code_html(DETECT, results["orbit"]["summary"]+"\n")
          +p("<code>imread()</code> は画像を読む。<code>detectMultiScale()</code> は顔の枠を返す。<code>len()</code> で枠の数を数える。",
             "<code>imread()</code> loads pixels. <code>detectMultiScale()</code> returns boxes. <code>len()</code> counts those boxes.", "vision-note")
          +reveal("OpenCVの準備", "OpenCV setup",
                  c.code_html('python3 -m pip install "opencv-python<5"',language="shell")
                  +p('Windowsでは <code>python</code>、Notebookでは <code>%pip install "opencv-python&lt;5"</code>。',
                     'On Windows use <code>python</code>. In a notebook use <code>%pip install "opencv-python&lt;5"</code>.'))
          +lesson_links([("face-lab.html#first-run","VS Codeで実行","Run it in VS Code"),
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
          +lesson_links([("face_demo.py","全コードを開く","Open the full script")]))
    slide("swap", "ファイル名だけ変える", "Swap the image",
          p("<code>face_demo.py</code> の画像名を変えて再実行。枠はいくつ出る？",
            "Change the filename in <code>face_demo.py</code> and run it again. How many boxes will it return?", "lesson-lead")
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
             "Add this at the end of the program. Next, compare where a different detector puts its boxes.", "lesson-lead")
          +reveal("次に変えるなら？","What could you change next?",
                  p("小さい枠を除く、大きさ順に並べる、CSVに保存する。目的に合わせて1つ選ぶ。",
                    "Try filtering small boxes, sorting by size or saving the coordinates to CSV.")))
    slide("challenge", "顔検出器をだませる？", "Can you fool the detector?",
          p("顔が消える条件を探す。顔に見える物に枠をつけるのもあり。",
            "Make a face disappear from the results, or see if a face-like object gets a box.", "lesson-lead")
          +challenge_phases
          +p("横顔・明るさ・小さな顔。迷ったら、麗澤の写真で <code>minSize</code> を変える。",
             "Try a side profile, lighting, or smaller faces. To get started, change <code>minSize</code> on the Reitaku photo.", "vision-note")
          +lesson_links([("challenge.html","手順とファイル","Instructions and files"),
                         ("challenge.html#saved-boxes","OpenCVが動かない場合","Use the saved boxes instead")]))
    slide("homework", "今日の実験を、提出できる形に", "Turn today’s test into your submission",
          '<dl class="vision-list vision-project-list">'
          +'<dt>'+bi("実験レポート", "Experiment report")+'</dt><dd>'
          +bi("結果2つ、わかったこと、友だちの指摘を1つ。",
              "Two results, what you found, and one piece of peer feedback.")+'</dd>'
          +'<dt>'+bi("最終作品の計画", "Final project plan")+'</dt><dd>'
          +bi("1ページ。使う人か問い、入力と出力、必要ファイル、テスト3つ。",
              "One page. Name the user or question, input and output, needed files, and three checks.")+'</dd></dl>'
          +p("Week 11の宿題 · 12月16日 23:59 JST · UNIPA",
             "Week 11 homework · December 16 at 11:59 PM JST · UNIPA", "vision-note")
          +lesson_links([("challenge.html#homework","提出の詳細","Submission details")]))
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
          +bi("動くNotebookまたは.py、必要ファイル、README、テストと振り返り。",
              "Runnable notebook or .py, needed files, a README, test evidence, and a brief reflection.")+'</dd>'
          +'<dt>'+bi("自分で説明", "Explain your work")+'</dt><dd>'
          +bi("コード2か所と、理由のある修正1つ。AIを使った場合は、提案をどう判断したか。",
              "Two short passages of code and one revision you can explain. If you used AI, explain how you evaluated its help.")+'</dd></dl>'
          +p("今週は計画 → 来週は動く機能1つ → 1月は友だちとテスト・修正。",
             "Plan this week → show one working feature next week → peer-test and revise in January.", "vision-note")
          +p("2027年1月13日（水）23:59 JST · UNIPA · 成績の20%",
             "UNIPA · Wednesday, January 13, 2027 at 11:59 PM JST · 20% of the course grade", "lesson-lead")
          +lesson_links([("../../final-project.html","最終作品の要項・採点基準","Full requirements and rubric")]))

    slide("video-code", "動画は、画像の連続", "A video is a sequence of images",
          '<div class="vision-split vision-video-code"><div>'+c.code_html(video_loop)+'</div><div>'
          +p("<code>while</code> で次のコマへ。<code>for</code> で、そのコマの顔に枠を描く。",
             "<code>while</code> moves through the frames. <code>for</code> draws each face box in the current frame.", "lesson-lead")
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
    deck_version = "20261210-detector-paths"
    head = c.page_head("Week 11 · "+SPEC["title"],"course-decks.css","course-decks.js",deck_version)
    assets = ('<link rel="stylesheet" href="../../assets/slide-annotations.css">'
              '<script src="../../assets/slide-annotations.js" defer></script>'
              '<script src="../../assets/slide-swipe.js" defer></script>'
              f'<link rel="stylesheet" href="vision.css?v={deck_version}"><script src="vision.js?v={deck_version}" defer></script>')
    data = json.dumps(results,ensure_ascii=False).replace("</","<\\/")
    c.write(folder/"lecture.html", head+assets+'</head>'
            f'<body class="lecture-page course-deck vision-deck" data-week="11" data-release="{RELEASE}">'+header+
            '<main><div id="slides-view" class="view">'+nav+'<div class="slide-stage">'+''.join(slides[key] for key in SLIDES)+
            '</div></div></main><script id="lesson-data" type="application/json">{}</script>'
            f'<script id="vision-data" type="application/json">{data}</script></body></html>\n')
    c.write(folder/"face_demo.py",DETECT+'\n\n'+DRAW+'\n')
    build_materials(root, folder, c, header, results)
    vision_tutorial.build(folder, c, VERSION, RELEASE, DETECT, DRAW, results, examples, exercise_results, yolo_results, yolo_face, yunet_group, video_code)
    vision_gallery.build(folder, c, deck_version, RELEASE)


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
    body = p(*ACTIVITY) + f'<h2>{bi("30分のチャレンジ","The 30-minute challenge")}</h2>'
    body += c.list_html([
        (f"<strong>{ja}</strong>　{ja_detail}", f"<strong>{en}</strong> — {en_detail}")
        for ja, en, ja_detail, en_detail in CHALLENGE_STEPS
    ])
    body += p("自分の写真なら、横顔・明るさ・距離などから1つだけ変える。麗澤の写真なら、例えば <code>minSize=(20, 20)</code> を <code>(48, 48)</code> に。",
              "With your own photos, change one thing such as the angle, lighting, or distance. With the Reitaku photo, try changing <code>minSize=(20, 20)</code> to <code>(48, 48)</code>.")
    body += f'<h2>{bi("OpenCVで試す","Run OpenCV")}</h2>'
    body += p("練習ファイルを同じフォルダに置く。<code>face_demo.py</code> の画像名を変えて実行すると、件数を表示し <code>result.jpg</code> に保存する。2回目の前に最初の結果画像の名前を変えておく。",
              "Put the script and images together. Set the image filename in <code>face_demo.py</code> and run it to print the count and save <code>result.jpg</code>. Rename the first result so the second run preserves it.")
    body += c.code_html('python3 -m pip install "opencv-python<5"\npython3 face_demo.py',language="shell")
    body += p('Windowsでは <code>python3</code> の代わりに <code>python</code>。Notebookなら <code>%pip install "opencv-python&lt;5"</code>。',
              'On Windows use <code>python</code>. To install from a notebook, use <code>%pip install "opencv-python&lt;5"</code>.')
    body += f'<h2 id="saved-boxes">{bi("OpenCVなしで進める","Work with the saved boxes")}</h2>'
    body += p("<code>detected-boxes.csv</code> をNotebookと同じフォルダに置く。幅20px以上と40px以上を比べ、結果には「保存済み座標」と記す。"
              "結果画像でどんな枠が消えるかを確認し、気づきを共有する。この方法でも同じ評価。",
              "Put <code>detected-boxes.csv</code> beside your notebook. Compare minimum widths of 20 and 40 pixels, and label them as saved detections. "
              "Use the result image to check which boxes the filter removes, and share what you find. This route earns the same credit.")
    body += c.code_html(FALLBACK)+c.links(resources + [
        ("detected-faces.jpg","保存済みの枠の画像","Image showing the saved boxes"),
        ("last-year.html","2025年の学生作品を見る","See student work from 2025"),
    ],11,"challenge.html")
    body += f'<h2 id="homework">{bi("宿題・提出","Homework and submission")}</h2>'+p(*HOMEWORK)
    body += p("実験の結果画像や件数（保存済み座標の場合はその出力）を添える。授業に参加できなかった場合は、あとで試してもらうか、次に何を確かめたいかを書く。",
              "Include the two result images and counts, or the saved-box output. If you missed the in-class review, show someone your results later or say what you would ask them to check.")
    body += p("締切は12月16日 23:59 JST。","Due December 16 at 11:59 PM JST.")
    body += c.links([("../../final-project.html","最終作品の要項","Final project requirements")],11,"challenge.html")
    head = c.page_head("Week 11 · Face detection challenge","course-pages.css","course-page.js",VERSION)
    c.write(folder/"challenge.html",head+vision_tutorial.code_assets(VERSION)+f'</head><body class="course-challenge vision-challenge" data-release="{RELEASE}">'+header+
            '<main id="course-page" hidden><h1>'+bi("顔検出器をだませる？","Can you fool the detector?")+'</h1>'+body+
            c.links([("lecture.html","講義スライド","Lecture slides")],11,"challenge.html")+'</main></body></html>\n')
    stdout = io.StringIO()
    with contextlib.chdir(folder), contextlib.redirect_stdout(stdout):
        exec(FALLBACK,{})
    detect_cell = c.codecell(DETECT.replace("Path(__file__).resolve().parent", "Path.cwd()"),
                             results["orbit"]["summary"]+"\n", 1)
    draw_cell = c.codecell(DRAW, count=2)
    for cell in (detect_cell, draw_cell):
        cell["metadata"]["tags"] = ["opencv"]
    practice = [
        c.mdcell("# 顔を見つけるPython / From faces to boxes\n\n"
                 'OpenCV route: install with `%pip install "opencv-python<5"`. Put both input images beside this notebook. '
                 'Open the notebook in the folder with the images and run the cells in order.'),
        c.mdcell("## 顔を探す / Detect faces"),
        detect_cell,
        c.mdcell("## 枠を描いて保存 / Draw and save"),
        draw_cell,
        c.mdcell("Open `result.jpg` to check the output.\n\n![Actual detector output](demo-orbit.jpg)"),
        c.mdcell("## 配布済み座標で試す / Use cached boxes\n\nPut `detected-boxes.csv` beside the notebook. Run the cell, then change the minimum width and compare."),
        c.codecell(FALLBACK,stdout.getvalue(),3),
    ]
    for name in ("practice.ipynb","week-11-in-class-modules.ipynb"):
        c.notebook(folder/name,practice)
    challenge = [
        c.mdcell("# 顔検出器をだませる？ / Can you fool the detector?\n\n氏名 / Name:\n\n"
                 "## 予想 / Prediction\n何を1つ変える？ どの枠が変わりそう？\n\n"
                 "## 結果 / Results\n変更前と変更後の画像・枠の数（または保存済み座標の結果）。\n\n"
                 "## 見せ合い / Peer check\n友だちが気づいた枠は？ 次は何を試す？"),
        c.codecell("# ここに試したコードを書く / Your experiment"),
        c.mdcell("## 最終作品の1ページ計画 / One-page final project plan\n"
                 "- 使う人か問い / User or question\n- 入力と出力 / Input and output\n- 必要ファイル / Needed files\n"
                 "- テスト3つ / Three checks"),
    ]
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
                   overview="Run last week’s Python projects, compare face detectors, try to fool one, and watch YuNet detect faces in a video.",
                   overview_ja="先週のPython作品を実行。顔検出器を比較し、どこで間違うかを実験。最後は動画のデモ。")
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
- [動画で顔を探す / Video face detection](weeks/week-11/face-lab.html#video) {support}
- [実行例 / Worked examples](weeks/week-11/practice.ipynb) {fundamentals}
- [Challenge and files](weeks/week-11/challenge.html) {challenge}
- [Homework and submission](weeks/week-11/challenge.html#homework) {homework}
- [Student work from 2025](weeks/week-11/last-year.html) {support}
- [Final Project Requirements](content/final-project.md) {support}
"""
    c.write(path,"---"+front.rstrip()+"\n---\n"+body)
