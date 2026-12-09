"""Build Week 11 and capture the detector results used in the HTML deck."""

import contextlib
import html
import io
import json
import re
import zipfile


VERSION = "20261209-face-lab"
DATE = "2026-12-10"
RELEASE = DATE + "T12:00:00+09:00"
DUE = "2026-12-16"
SLIDES = (
    "show-tell", "phone", "airport", "photos", "three-questions", "match",
    "models", "limits", "predict", "stages", "detect", "draw", "swap", "tune",
    "extend", "challenge", "project",
)
SPEC = dict(title="From faces to boxes", title_ja="顔を見つけるPython",
            date=DATE, due=DUE, slides=SLIDES)

FACE_ID = "https://support.apple.com/en-us/102381"
PHONE_ARTICLE = "https://www.apple.com/newsroom/2017/09/the-future-is-here-iphone-x/"
PHONE_IMAGE = "https://www.apple.com/newsroom/images/product/iphone/standard/iphonex_face_recognition_beach_inline.jpg.large.jpg"
AIRPORT_ARTICLE = "https://www.narita-airport.jp/html/faceexpress/en/index.html"
AIRPORT_IMAGE = "https://www.narita-airport.jp/html/faceexpress/img/original/face_express_image_about1_sp_en.jpg"
PHOTOS_ARTICLE = "https://machinelearning.apple.com/research/recognizing-people-photos"
PHOTOS_IMAGE = "https://mlr.cdn-apple.com/media/rec_people_fig1_752f897eed.jpg"
CASCADE = "https://docs.opencv.org/4.x/d1/de5/classcv_1_1CascadeClassifier.html"
MODELS = "https://docs.opencv.org/4.x/d0/dd4/tutorial_dnn_face.html"
MEDIAPIPE = "https://developers.google.com/edge/mediapipe/solutions/vision/face_detector"
NIST = "https://pages.nist.gov/frvt/html/frvt_demographics.html"
NASA = "https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.astronaut"

DETECT = '''import cv2

photo = "astronaut.png"
image = cv2.imread(photo)
if image is None:
    raise FileNotFoundError(photo)

gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
model = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
detector = cv2.CascadeClassifier(model)
faces = detector.detectMultiScale(gray, 1.1, 5, minSize=(20, 20))
print(f"Face boxes in {photo}: {len(faces)}")'''

DRAW = '''for x, y, w, h in faces:
    cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)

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
        ("group", "vision-input.jpg", 1.1, 5, 20),
        ("strict", "vision-input.jpg", 1.1, 8, 20),
        ("scales", "vision-input.jpg", 1.05, 5, 20),
        ("larger", "vision-input.jpg", 1.1, 5, 48),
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
    bi, p = c.bi, c.p
    slides = {}

    def slide(key, ja, en, body, layout=""):
        heading = "h1" if key == "show-tell" else "h2"
        slides[key] = (
            f'<section class="slide lesson-slide vision-slide {layout}" data-slide '
            f'data-ink-id="w11-vision-{key}" hidden><{heading}>{bi(ja, en)}</{heading}>{body}</section>'
        )

    def source(url, ja, en):
        return f'<a class="vision-source" href="{url}">{bi(ja, en)} ↗</a>'

    def reveal(ja, en, body):
        return f'<details class="vision-reveal"><summary>{bi(ja, en)}</summary>{body}</details>'

    def picture(path, alt):
        return f'<img src="{path}" alt="{html.escape(alt, quote=True)}" decoding="async">'

    def case(image, alt, ja, en, why, article, extra=""):
        media = f'<figure>{picture(image, alt)}{article}</figure>'
        return '<div class="vision-split vision-case">'+media+'<div>'+p(ja,en,"lesson-lead")+why+extra+'</div></div>'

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
            '<div class="vision-diagnosis"><pre data-vision-code></pre>'
            f'<p class="vision-count" data-vision-summary aria-live="polite">{first["summary"]}</p>'
            +p('Pythonで実行した結果を表示。','Preview of a real Python run.','vision-note')
            +(p('枠が減った場所を見て、誤検出と見落としを区別しよう。','Check the boxes that disappeared. Were they false alarms or real faces?') if detail else '')
            +'</div></div></div>'
        )

    slide("show-tell", "先週の .py を見せ合おう", "Show us your .py",
          p("ターミナルで自分の作品を実行。引数を1つ変えて、もう一度。",
            "Run your own script in the terminal. Change one argument and run it again.", "lesson-lead")
          +'<div class="vision-prompt">'+p("1人1分。どのコードで見た目や動きが変わった？",
                                         "One minute per person. Which line changed what we saw?")+'</div>'
          +lesson_links([("../week-10/challenge.html#examples", "先週の実行例", "Last week’s examples")]), "vision-dark")

    slide("phone", "スマホのロック解除", "Unlocking a phone",
          case(PHONE_IMAGE, "Apple’s Face ID product demonstration", "スマホに顔を向けると、ロックが開く。",
               "Look at the phone and it unlocks.",
               reveal("何と照合する？", "What does it compare?",
                      p("Face IDは赤外線画像と深度の情報を使い、登録した顔のデータと照合する。",
                        "Face ID uses infrared and depth information to check against the face enrolled on the device.")),
               source(PHONE_ARTICLE, "Appleの実演画像", "Apple demonstration"),
               source(FACE_ID, "Face IDのしくみ", "How Face ID works")), "vision-editorial")
    slide("airport", "成田で顔が搭乗手続きに", "A face at the boarding gate",
          case(AIRPORT_IMAGE, "Narita Airport’s Face Express passport and face check illustration",
               "成田空港のFace Expressでは、顔で搭乗手続きを進められる。",
               "At Narita, Face Express can use a face during boarding procedures.",
               reveal("最初に何と照合する？", "What gets checked first?",
                      p("チェックイン機でパスポート写真とその場の顔を照合。その後、登録した顔を搭乗手続きに使う。",
                        "The kiosk compares a live image with the passport photo. The enrolled face is then used during boarding procedures.")),
               source(AIRPORT_ARTICLE, "成田空港 Face Express", "Narita Airport Face Express")), "vision-editorial")
    slide("photos", "写真アプリの人物アルバム", "Finding someone in Photos",
          case(PHOTOS_IMAGE, "Apple research figure showing people groups, search and memories in Photos",
               "別の日の写真を見ても、同じ人物の写真をまとめられる。",
               "An album can group photos of the same person across different days.",
               reveal("名前はどこから？", "Where does the name come from?",
                      p("似た人物画像をグループにまとめ、ユーザーがそのグループに名前を付ける。",
                        "The app groups similar appearances. The user can give that group a name.")),
               source(PHOTOS_ARTICLE, "Appleの研究記事と図1", "Apple research article and Figure 1")), "vision-editorial")

    slide("three-questions", "顔を使った3つの問い", "Three questions about a face",
          '<div class="vision-questions">'
          +reveal("どこに顔がある？", "Where is a face?",
                  p("検出。写真から顔らしい位置を枠で返す。","Detection returns boxes around likely faces."))
          +reveal("登録した本人？", "Does it match this person?",
                  p("照合（1対1）。今の顔を、登録写真など1つの参照と比べる。","Verification compares a face with one stored reference."))
          +reveal("候補の中の誰？", "Who could it be?",
                  p("識別（1対多）。登録済みの候補を検索し、基準を満たす候補があるか調べる。",
                    "Identification searches an enrolled gallery for candidates that meet a matching threshold."))
          +'</div>', "vision-dark")
    slide("match", "照合はどう動く？", "How does a face match work?",
          '<ol class="vision-steps">'+''.join('<li>'+bi(a,b)+'</li>' for a,b in (
              ("画像から顔の位置を探す","Find the face in the image"),
              ("顔を切り出し、向きをそろえる","Crop and align the face"),
              ("顔の特徴を数字の並びにする","Encode its features as numbers"),
              ("登録した特徴と比べ、判定基準を適用","Compare with an enrolled reference and apply a threshold"),
          ))+'</ol>'
          +p("この数字の並びを特徴ベクトル（embedding）と呼ぶ。照合方法の一例をOpenCVで確認できる。",
             "The list of numbers is a feature vector, or embedding. OpenCV documents one way to build and compare it.","vision-note")
          +source(MODELS,"OpenCVの実装例","OpenCV implementation"))
    slide("models", "Pythonで使える道具", "Tools we can use from Python",
          '<dl class="vision-list">'
          '<dt>OpenCV Haar Cascade</dt><dd>'+bi("明暗のパターンを段階的に調べる顔検出器。今回使う。",
                                                   "A classic detector that tests light and dark patterns in stages. We use it today.")+'</dd>'
          '<dt>OpenCV YuNet / SFace</dt><dd>'+bi("YuNetは顔の位置を検出。SFaceは照合用の特徴を作る。",
                                                   "YuNet detects faces. SFace extracts features for matching.")+'</dd>'
          '<dt>MediaPipe / BlazeFace</dt><dd>'+bi("画像や動画で顔の枠と目・鼻などの点を返す。",
                                                    "Finds boxes and key points, such as eyes and noses, in images and video.")+'</dd></dl>'
          +source(CASCADE,"Haarの資料","Haar docs")+source(MODELS,"YuNetとSFace","YuNet and SFace")+source(MEDIAPIPE,"MediaPipeの資料","MediaPipe docs"))
    slide("limits", "どんな場面で外れる？", "Where does it fail?",
          p("暗い・遠い・横向き・顔が隠れる。どれならこの検出器が苦手そう？",
            "Dark, distant, turned sideways or partly hidden. Which might cause a miss?", "lesson-lead")
          +reveal("検出と照合のエラー", "Reveal the mistakes",
                  p("検出の誤検出は、顔でない場所への枠。見落としは、顔に枠が付かないこと。照合では別人を同じ人と判定することもある。",
                    "A detector can draw a box around something else or miss a real face. A matcher can also mistake two different people for the same person.")
                  +p("条件や集団によって照合の誤り方は変わる。写真を使うときは許可・用途・保存場所を確認する。",
                     "Matching error rates can vary with image quality, the algorithm and the group tested. For class, use the supplied images or photos you have permission to use."))
          +source(NIST,"NISTの比較研究","NIST evaluation"), "vision-warm")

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
          +lesson_links([("face_demo.py","全コード","Full script")]))
    slide("draw", "緑の枠を描いて保存", "Draw green boxes and save",
          '<div class="vision-split vision-results"><div>'+c.code_html(DRAW)
          +p("<code>x, y</code> は左上。幅 <code>w</code> と高さ <code>h</code> を足すと右下。OpenCVの色は青・緑・赤の順。",
             "<code>x, y</code> mark the top left. Add width <code>w</code> and height <code>h</code> for the other corner. OpenCV uses blue, green, red order.")
          +reveal("実際の出力", "Reveal the output",
                  p("保存先は <code>result.jpg</code>。次のスライドで画像を変えて試す。",
                    "The script saves <code>result.jpg</code>. The next slide lets you try another image."))+'</div>'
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
          +source(CASCADE,"OpenCVの引数一覧","OpenCV parameter reference"))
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
          +lesson_links([("challenge.html","チャレンジと必要ファイル","Challenge and files"),
                         ("practice.ipynb","実行例Notebook","Worked-example notebook")]),"vision-warm")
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


def build_materials(root, folder, c, header, results):
    bi, p = c.bi, c.p
    resources = [
        ("starter-files.zip","練習ファイル一式","Starter pack"),
        ("face_demo.py","短いPythonスクリプト","Minimal Python script"),
        ("astronaut.png","入力画像1","Input image 1"),
        ("vision-input.jpg","入力画像2（麗澤）","Input image 2 (Reitaku)"),
        ("detected-boxes.csv","配布済みの検出座標","Cached detection CSV"),
        ("practice.ipynb","実行例Notebook","Worked-example notebook"),
        ("challenge-starter.ipynb","記録用Notebook","Challenge notebook"),
    ]
    body = p(*ACTIVITY)+f'<h2>{bi("OpenCVで試す","Run OpenCV")}</h2>'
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
    c.write(folder/"challenge.html",head+f'</head><body class="course-challenge" data-release="{RELEASE}">'+header+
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
    files = [name for name,_,_ in resources if name!="starter-files.zip"]
    files += ["demo-orbit.jpg","challenge-face-detection.ipynb","detect_faces.py","reitaku.jpg","detected-faces.jpg"]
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
                   overview="Python show-and-tell, face recognition in daily life, and a hands-on OpenCV face detection lab.",
                   overview_ja="先週のPython作品発表、身近な顔認証、OpenCVで顔を見つける実験。")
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
- [実行例 / Worked examples](weeks/week-11/practice.ipynb) {fundamentals}
- [Challenge and files](weeks/week-11/challenge.html) {challenge}
- [Homework and submission](weeks/week-11/challenge.html#homework) {homework}
- [Final Project Requirements](content/final-project.md) {support}
"""
    c.write(path,"---"+front.rstrip()+"\n---\n"+body)
