"""Week 11's runnable lab in the existing course-page shell."""

import html

import vision_exercises
import vision_yolo


def code_assets(version):
    return (f'<link rel="stylesheet" href="vision.css?v={version}">'
            f'<script src="../../assets/course-decks.js?v={version}" defer></script>')


def image_download(bi, filename):
    url = filename + "?v=clean-profile" if filename == "astronaut.png" else filename
    return (f'<a href="{url}" download="{filename}">'
            +bi(f"{filename} をダウンロード", f"Download {filename}")+'</a>')


def video_player(bi):
    return (
        '<video class="vision-video" controls playsinline preload="none" width="960" height="540" '
        'poster="video-boxes.jpg" aria-label="OpenCV YuNet face detection demo">'
        '<source src="video-boxes.mp4" type="video/mp4">'
        '<a href="video-boxes.mp4">' + bi("結果動画を開く", "Open the result video") + '</a></video>'
    )


def build(folder, c, version, release, detect, draw, runs, exercise_results, yolo_face, yolo_labels, yolo_objects, yunet_group, video_code):
    bi, p = c.bi, c.p
    sections = []

    def add(anchor, ja, en, body):
        sections.append((anchor, ja, en, body))

    def download(path, ja, en, filename=None):
        filename = filename or path
        return (f'<a class="vision-resource" href="{html.escape(path, quote=True)}" '
                f'download="{html.escape(filename, quote=True)}">{bi(ja,en)}</a>')

    def result(run, label):
        summary = '<br><code>'+html.escape(run["summary"])+'</code>' if run["summary"] else ""
        return ('<figure class="vision-tutorial-result"><img src="'
                +run["output"]+'" alt="Output from the face detector">'
                '<figcaption>'+bi(*label)+'<br><code>'+html.escape(run["summary"])+'</code></figcaption></figure>')

    def explain(ja, en):
        return p(ja, en, "vision-note")

    def script_start(filename):
        return (
            p(f'<code>{filename}</code> を作り、同じフォルダに <code>astronaut.png</code> を保存。',
              f'Create <code>{filename}</code> and save <code>astronaut.png</code> beside it.')
            +image_download(bi, "astronaut.png")
        )

    def run_script(filename):
        return (c.code_html(f"python3 {filename}", language="shell")
                +explain(f"Windowsでは <code>python {filename}</code>。",
                         f"On Windows use <code>python {filename}</code>."))

    setup = ('<div class="vision-setup-grid"><div>'
             +c.list_html([
                 ("VS Codeで <strong>File → Open Folder</strong>。新規フォルダを開く。",
                  "In VS Code, choose <strong>File → Open Folder</strong> and open a new folder."),
                 ("画像 <code>astronaut.png</code> と <code>yunet.onnx</code> をフォルダに保存。<code>face_demo.py</code> を新規作成する。",
                  "Save <code>astronaut.png</code> and <code>yunet.onnx</code> in the folder and create a new file called <code>face_demo.py</code>."),
                 ("<strong>Terminal → New Terminal</strong> で次のコマンドを実行。",
                  "Choose <strong>Terminal → New Terminal</strong> and run the command below."),
             ])+'<div class="lesson-links">'+image_download(bi, "astronaut.png")
             +image_download(bi, "reitaku.jpg")
             +download("yunet.onnx", "YuNetモデルをダウンロード", "Download the YuNet model")+'</div></div>'
             +'<pre class="vision-file-tree" data-no-copy>face-lab/\n├── astronaut.png\n├── yunet.onnx\n└── face_demo.py</pre></div>'
             +p("Mac", "Mac")+c.code_html('python3 -m pip install "opencv-python>=4.8,<5"',language="shell")
             +p("Windows", "Windows")+c.code_html('python -m pip install "opencv-python>=4.8,<5"',language="shell")
             +explain("VS Codeの <strong>Python: Select Interpreter</strong> で使うPythonを選ぶ。実行にも、インストールと同じコマンド名（<code>python3</code> または <code>python</code>）を使う。",
                      "Use <strong>Python: Select Interpreter</strong> in VS Code to pick your Python. Use the same command name for installation and execution."))
    add("setup","準備","Set up VS Code",setup)

    add("first-run","顔を探して枠を描く","Find faces and draw boxes",
        script_start("face_demo.py")
        +'<div class="vision-file-links">'
        +download("yunet.onnx", "YuNetモデルをダウンロード", "Download the YuNet model")
        +download("face_demo.py", "face_demo.py をダウンロード", "Download face_demo.py")+'</div>'
        +explain("下のコードを貼り付けて、ターミナルから実行。",
                 "Paste the code into the file and run it from the terminal.")
        +c.code_html(detect+"\n\n"+draw)
        +run_script("face_demo.py")
        +result(runs["orbit"],("result.jpg をVS Codeで開く","Open result.jpg in VS Code"))
        +explain("<code>imread</code> で画像を読む。検出器は <code>x, y, w, h</code> を返す。<code>for</code> で枠を描き、<code>imwrite</code> で保存する。",
                 "<code>imread</code> opens the photo. The detector returns <code>x, y, w, h</code>. The loop draws each box, then <code>imwrite</code> saves the picture."))

    add("swap","別の画像を試す","Swap the input photo",
        p("集合写真を同じフォルダに <code>reitaku.jpg</code> として保存。次の1行を変えて再実行。",
          "Save the group photo beside the script as <code>reitaku.jpg</code>. Replace this one line and run again.")
        +image_download(bi, "reitaku.jpg")
        +c.code_html('photo = "reitaku.jpg"')
        +result(runs["group"],("集合写真での出力","Group photo result"))
        +explain("同じ名前の <code>result.jpg</code> が更新される。前の画像を残すなら、保存名を変える。",
                 "Running again replaces <code>result.jpg</code>. Change the save filename to keep both versions."))

    add("tune","YuNetのしきい値を変える","Tune the YuNet threshold",
        p("集合写真のまま、<code>face_demo.py</code> の <code>score</code> を0.50から0.85に変える。",
          "Keep the group photo and change <code>score</code> in <code>face_demo.py</code> from 0.50 to 0.85.")
        +c.code_html("score = 0.85")
        +'<div class="vision-tutorial-results">'+result(yunet_group,("0.50","0.50"))
        +result(exercise_results["tuned"]["yunet"],("0.85","0.85"))+'</div>'
        +explain("値を上げると、スコアの高い枠だけが残る。",
                 "A higher threshold keeps only higher-scoring boxes."))

    x, y, w, h = runs["orbit"]["boxes"][0]
    add("coordinates","枠の座標を出す","Print each box’s coordinates",
        p("ポートレートに戻す。スクリプトの最後に次のコードを足す。",
          "Switch back to the portrait. Add this at the bottom of your script.")
        +c.code_html('for x, y, w, h in faces:\n    print(f"left={x}, top={y}, width={w}, height={h}")')
        +f'<pre class="vision-console" data-no-copy>{html.escape(runs["orbit"]["summary"])}\nleft={x}, top={y}, width={w}, height={h}</pre>'
        +explain("縦横の位置とサイズはピクセル。左上が <code>(0, 0)</code>。",
                 "The values are in pixels. The upper-left corner of the image is <code>(0, 0)</code>."))

    add("yolo-face","別の方法：YOLOで顔を探す","Alternative: detect faces with YOLO",
        p("<code>faces.py</code>、<code>reitaku.jpg</code>、<code>yolo-face.onnx</code> を同じフォルダに置く。",
          "Keep <code>faces.py</code>, <code>reitaku.jpg</code>, and <code>yolo-face.onnx</code> in the same folder.")
        +'<div class="vision-file-links">'+image_download(bi, "reitaku.jpg")
        +download(vision_yolo.FACE_MODEL + "?download=true", "YOLO顔モデルをダウンロード", "Download the YOLO face model", "yolo-face.onnx")+'</div>'
        +explain("モデルを <code>yolo-face.onnx</code> として保存する。",
                 "Save the model as <code>yolo-face.onnx</code>.")
        +c.code_html("python3 -m pip install ultralytics onnx onnxruntime",language="shell")
        +c.code_html(vision_yolo.FACE_CODE)
        +run_script("faces.py")
        +'<div class="vision-tutorial-results">'
        +result(yolo_face,("YOLOv8n-face · conf 0.25","YOLOv8n-face · conf 0.25"))
        +result(yunet_group,("OpenCV YuNet · score 0.50","OpenCV YuNet · score 0.50"))+'</div>'
        )

    add("yolo-labels", "YOLOの枠に名前とスコアを出す", "Label YOLO detections with names and scores",
        p("YOLO11nで写真の人物を探す。枠に <code>person</code> と検出スコアを表示する。",
          "Use YOLO11n to find a person in the photo and label the box with <code>person</code> and its confidence.")
        +result(yolo_labels,("ラベル付きの実行結果","Actual labeled output"))
        +p("スクリプト・画像・モデルを同じフォルダに置く。",
           "Put the script, image, and model in the same folder.")
        +'<div class="vision-file-links">'
        +download("yolo_labels.py","yolo_labels.py をダウンロード","Download yolo_labels.py")
        +image_download(bi, "astronaut.png")
        +download(vision_yolo.MODEL,"YOLO11nモデルをダウンロード","Download the YOLO11n model","yolo11n.pt")+'</div>'
        +c.code_html("python3 -m pip install ultralytics",language="shell")
        +c.code_html(vision_yolo.LABEL_CODE)
        +run_script("yolo_labels.py")
        +explain("<code>people-labels.jpg</code> を開く。<code>classes=[0]</code> が人物を選ぶ。"
                 "<code>conf=False</code> にすると、枠とクラス名だけを表示する。",
                 "Open <code>people-labels.jpg</code>. <code>classes=[0]</code> selects people. "
                 "Set <code>conf=False</code> to keep the box and class name without the score."))

    add("yolo-objects", "1枚の写真から複数の物を探す", "Detect several objects in one photo",
        p("同じYOLO11nを使い、人物だけに絞る <code>classes=[0]</code> を外す。",
          "Use the same YOLO11n model. Omit the person-only <code>classes=[0]</code> filter.")
        +result(yolo_objects,("クラス名とスコアを表示","Class labels and confidence scores"))
        +vision_yolo.DESK_CREDIT
        +p("次の3ファイルを同じフォルダに置く。",
           "Put these three files in the same folder.")
        +'<div class="vision-file-links">'
        +download("yolo_objects.py","yolo_objects.py をダウンロード","Download yolo_objects.py")
        +image_download(bi, "desk.jpg")
        +download(vision_yolo.MODEL,"YOLO11nモデルをダウンロード","Download the YOLO11n model","yolo11n.pt")+'</div>'
        +c.code_html("python3 -m pip install ultralytics",language="shell")
        +c.code_html(vision_yolo.OBJECTS_CODE)
        +run_script("yolo_objects.py")
        +explain("<code>desk-labels.jpg</code> を開く。次は <code>conf=0.50</code> に変えて、消える枠を確かめよう。",
                 "Open <code>desk-labels.jpg</code>. Try <code>conf=0.50</code> and check which box disappears."))

    edges = vision_exercises.PROJECTS["edges"]
    add("edges", *edges["title"], p(*edges["caption"]) + script_start("edges.py")
        +c.code_html(edges["code"])+run_script("edges.py")
        +'<div class="vision-tutorial-results">'
        +result({"output":"astronaut.png","summary":""},("入力画像","Input"))
        +result(exercise_results["projects"]["edges"],("edges.png","edges.png"))+'</div>')

    remix = exercise_results["remix"]
    add("face-blur", "顔の枠の中をぼかす", "Blur faces",
        p("YuNetで見つけた枠を1つずつ切り出し、ぼかした画像を元の場所に戻す。",
          "Crop each box YuNet finds, blur the crop, and paste it back in the same spot.")
        +'<div class="vision-tutorial-results">'
        +result(runs["group"],("YuNetの顔の枠","YuNet face boxes"))
        +result(remix["blur-group"],("顔の枠をぼかした結果","Blurred face boxes"))+'</div>'
        +p("次のファイルを同じフォルダに置く。",
           "Put these files in the same folder.")
        +'<div class="lesson-links">'
        +download("blur_faces.py","blur_faces.py をダウンロード","Download blur_faces.py")
        +image_download(bi, "reitaku.jpg")
        +download("yunet.onnx","YuNetモデルをダウンロード","Download the YuNet model")+'</div>'
        +c.code_html('python3 -m pip install "opencv-python>=4.8,<5"',language="shell")
        +c.code_html(vision_exercises.BLUR_FACES)
        +run_script("blur_faces.py")
        +explain("<code>blur.jpg</code> を開く。<code>strength</code> を変えると、ぼかしの強さが変わる。公開前には見落とした顔がないか確認する。",
                 "Open <code>blur.jpg</code>. Change <code>strength</code> to adjust the blur. Check for missed faces before sharing."))
    add("face-remix", "顔をネコや別の画像に置き換える", "Replace faces with a cat or another image",
        p("顔の枠ごとに同じ画像を貼る。ネコの画像 <code>cat.png</code> から試そう。",
          "Paste the same image into each detected face box. Start with the <code>cat.png</code> example.")
        +'<div class="vision-tutorial-results">'
        +result({"output":"reitaku.jpg","summary":""},("元の写真","Original photo"))
        +result(remix["remix-cat"],("ネコに差し替え","After adding the cat"))+'</div>'
        +p("次のファイルを同じフォルダに置く。",
           "Put these files in the same folder.")
        +'<div class="lesson-links">'
        +download("replace_faces.py","replace_faces.py をダウンロード","Download replace_faces.py")
        +image_download(bi, "reitaku.jpg")+image_download(bi, "cat.png")
        +download("yunet.onnx","YuNetモデルをダウンロード","Download the YuNet model")+'</div>'
        +c.code_html('python3 -m pip install "opencv-python>=4.8,<5"',language="shell")
        +c.code_html(vision_exercises.REPLACE_FACES)
        +run_script("replace_faces.py")
        +explain("<code>remix.jpg</code> ができる。顔が見つからない場所はそのまま残る。",
                 "Open the saved <code>remix.jpg</code>. Locations without a detection stay as they were.")
        +'<h3>'+bi("別の画像で試す", "Try another image")+'</h3>'
        +p("<code>sticker_file</code> を1行変えて再実行。自分の画像を使うなら、そのファイル名を指定する。"
           "前の結果を残すなら <code>output</code> も変える。",
           "Change <code>sticker_file</code> and run again. To use your own picture, enter its filename. "
           "Give <code>output</code> a new filename to keep the previous result.")
        +image_download(bi, "face.jpg")
        +c.code_html('sticker_file = "face.jpg"')
        +result(remix["remix-portrait"],("同じ顔に差し替え","After pasting the same portrait")))

    add("video", "動画で顔を探す", "Find faces in a video",
        p("授業で使った動画の冒頭7秒。1コマずつ読んで、写真と同じYuNetで顔の位置を探す。",
          "This seven-second clip starts last year’s video. Read it frame by frame and use the same YuNet detector as for photos.")
        +p("<code>face_video.py</code>、<code>video.mp4</code>、<code>yunet.onnx</code> を同じフォルダに置く。",
           "Put <code>face_video.py</code>, <code>video.mp4</code>, and <code>yunet.onnx</code> in the same folder.")
        +explain("静止画と同じ <code>yunet.onnx</code> を使う。動画を1コマずつ検出する。",
                 "Reuse the same <code>yunet.onnx</code> from the photo demo and run it on each frame.")
        +'<div class="vision-file-links">'
        +download("video.mp4", "元動画をダウンロード", "Download the original video")
        +download("yunet.onnx", "YuNetモデルをダウンロード", "Download the YuNet model")
        +download("face_video.py", "face_video.py をダウンロード", "Download face_video.py")+'</div>'
        +video_player(bi)
        +c.code_html('python3 -m pip install "opencv-python>=4.8,<5"', language="shell")
        +c.code_html(video_code.rstrip())
        +c.code_html("python3 face_video.py", language="shell")
        +explain("Windowsは <code>python face_video.py</code>。処理が終わると、同じフォルダに無音の "
                 "<code>video-boxes.mp4</code> ができる。ブラウザ用の見本はH.264に変換済み。",
                 "On Windows use <code>python face_video.py</code>. The silent <code>video-boxes.mp4</code> is saved "
                 "beside the script. The preview is encoded as H.264 for browsers.")
        +p("<code>score</code> を <code>0.60</code> から <code>0.70</code> に変えて、背景に出る枠が減るか試そう。",
           "Try changing <code>score</code> from <code>0.60</code> to <code>0.70</code>. Do fewer boxes appear in the background?"))

    groups = (
        ("start", "はじめに", "Start here", ("setup", "first-run", "swap")),
        ("inspect", "設定と結果", "Tune and inspect", ("tune", "coordinates")),
        ("media", "画像加工と動画", "Image edits and video", ("face-blur", "face-remix", "edges", "video")),
        ("alternative", "別のライブラリ", "Alternative library", ("yolo-face", "yolo-labels", "yolo-objects")),
    )
    labels = {key: (ja, en) for key, ja, en, _ in sections}
    labels.update({
        "first-run": ("顔に枠を描く", "Draw face boxes"),
        "tune": ("検出の設定", "Tune the detector"),
        "coordinates": ("枠の座標", "Box coordinates"),
        "yolo-face": ("YOLOの顔検出", "YOLO face detection"),
        "yolo-labels": ("YOLOのラベルとスコア", "YOLO labels and scores"),
        "yolo-objects": ("YOLOで複数の物を探す", "YOLO multi-object detection"),
        "face-remix": ("顔を差し替える", "Replace faces"),
    })

    nav_groups = []
    for group, ja, en, keys in groups:
        heading_id = f"vision-group-{group}"
        links = "".join(f'<li><a href="#{key}">{bi(*labels.pop(key))}</a></li>' for key in keys)
        nav_groups.append(
            f'<section class="vision-toc-group" aria-labelledby="{heading_id}">'
            f'<h2 id="{heading_id}">{bi(ja, en)}</h2><ul>{links}</ul></section>'
        )
    assert not labels, f"Unlisted tutorial topics: {', '.join(labels)}"
    toc = ('<details class="vision-toc" open><summary>'+bi("コード例を選ぶ", "Choose an example")+'</summary>'
           '<nav aria-label="Code examples / コード例" data-vision-toc>'+''.join(nav_groups)+'</nav></details>')
    panels = "".join(f'<section id="{key}" data-vision-topic><h2 tabindex="-1">{bi(ja,en)}</h2>{body}</section>'
                     for key,ja,en,body in sections)
    header = ('<header class="lecture-header"><a data-fixed-return href="lecture.html">← '+bi("講義スライド","Lecture slides")
              +'</a><span class="lecture-mark">PRG / 26–2</span>'
              '<button id="language-toggle" class="language-toggle" type="button">EN</button></header>')
    version += "-sidebar-flat-code"
    head = c.page_head("Week 11 · Face detection in VS Code","course-pages.css","course-page.js",version)
    c.write(folder/"face-lab.html",head
            +code_assets(version)+f'<script src="vision.js?v={version}" defer></script></head>'
            +f'<body class="vision-tutorial" data-release="{release}">'+header
            +'<main id="course-page" hidden><h1>'+bi("VS Codeで顔検出","Face detection in VS Code")+'</h1>'
            +'<div class="vision-tutorial-grid">'+toc
            +'<article data-code-wrap aria-label="Selected example">'+panels+'</article></div></main></body></html>\n')
