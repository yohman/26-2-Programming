"""Week 11's runnable lab in the existing course-page shell."""

import html

import vision_exercises
import vision_library
import vision_yolo


def code_assets(version):
    return (f'<link rel="stylesheet" href="vision.css?v={version}">'
            f'<script src="../../assets/course-decks.js?v={version}" defer></script>')


def image_download(bi, filename):
    url = filename + "?v=clean-profile" if filename == "astronaut.png" else filename
    return (f'<a href="{url}" download="{filename}">'
            +bi(f"{filename} をダウンロード", f"Download {filename}")+' ↓</a>')


def video_player(bi):
    return (
        '<video class="vision-video" controls playsinline preload="none" width="960" height="540" '
        'poster="video-boxes.jpg" aria-label="OpenCV YuNet face detection demo">'
        '<source src="video-boxes.mp4" type="video/mp4">'
        '<a href="video-boxes.mp4">' + bi("結果動画を開く", "Open the result video") + '</a></video>'
    )


def build(folder, c, version, release, detect, draw, runs, examples, exercise_results, yolo_results, yolo_face, yunet_group, video_code):
    bi, p = c.bi, c.p
    sections = []

    def add(anchor, ja, en, body):
        sections.append((anchor, ja, en, body))

    def asset(path, ja, en):
        return f'<a href="{path}">{bi(ja,en)} ↗</a>'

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
                 ("画像 <code>astronaut.png</code> をフォルダに保存。<code>face_demo.py</code> を新規作成する。",
                  "Save <code>astronaut.png</code> in the folder and create a new file called <code>face_demo.py</code>."),
                 ("<strong>Terminal → New Terminal</strong> で次のコマンドを実行。",
                  "Choose <strong>Terminal → New Terminal</strong> and run the command below."),
             ])+'<div class="lesson-links">'+image_download(bi, "astronaut.png")
             +image_download(bi, "reitaku.jpg")+'</div></div>'
             +'<pre class="vision-file-tree" data-no-copy>face-lab/\n├── astronaut.png\n└── face_demo.py</pre></div>'
             +p("Mac", "Mac")+c.code_html('python3 -m pip install "opencv-python<5"',language="shell")
             +p("Windows", "Windows")+c.code_html('python -m pip install "opencv-python<5"',language="shell")
             +explain("VS Codeの <strong>Python: Select Interpreter</strong> で使うPythonを選ぶ。実行にも、インストールと同じコマンド名（<code>python3</code> または <code>python</code>）を使う。",
                      "Use <strong>Python: Select Interpreter</strong> in VS Code to pick your Python. Use the same command name for installation and execution."))
    add("setup","準備","Set up VS Code",setup)

    add("first-run","顔を探して枠を描く","Find faces and draw boxes",
        script_start("face_demo.py")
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

    add("tune","検出の設定を変える","Tune one detector setting",
        p("集合写真のまま、次の呼び出しに置き換える。まず <code>minNeighbors</code> を 5 から 8 へ。",
          "Keep the group photo and replace the detection call. Start by changing <code>minNeighbors</code> from 5 to 8.")
        +c.code_html("faces = detector.detectMultiScale(\n    gray, scaleFactor=1.1,\n    minNeighbors=8, minSize=(20, 20)\n)")
        +'<div class="vision-tutorial-results">'+result(runs["group"],("基準","Baseline"))
        +result(runs["strict"],("より厳しく","Stricter"))+'</div>'
        +c.list_html([
            ("<code>minNeighbors=8</code> は重なる候補が多い枠を残す。","<code>minNeighbors=8</code> requires more supporting boxes around each detection."),
            ("<code>scaleFactor=1.05</code> なら、さらに細かく大きさを変えて探す。","<code>scaleFactor=1.05</code> checks more sizes."),
            ("<code>minSize=(48, 48)</code> なら、小さい顔は探さない。","<code>minSize=(48, 48)</code> skips smaller faces."),
        ])
        +'<details class="vision-reveal"><summary>'+bi("他の設定の実行結果","See the other two runs")+'</summary>'
        +explain("毎回、基準の設定に戻してから1つだけ変える。",
                 "Restore the baseline settings before trying each change.")
        +'<div class="vision-tutorial-results">'+result(runs["scales"],("細かい縮尺","Finer scales"))
        +result(runs["larger"],("大きい顔だけ","Larger faces only"))+'</div></details>')

    x, y, w, h = runs["orbit"]["boxes"][0]
    add("coordinates","枠の座標を出す","Print each box’s coordinates",
        p("ポートレートに戻す。スクリプトの最後に次のコードを足す。",
          "Switch back to the portrait. Add this at the bottom of your script.")
        +c.code_html('for x, y, w, h in faces:\n    print(f"left={x}, top={y}, width={w}, height={h}")')
        +f'<pre class="vision-console" data-no-copy>{html.escape(runs["orbit"]["summary"])}\nleft={x}, top={y}, width={w}, height={h}</pre>'
        +explain("縦横の位置とサイズはピクセル。左上が <code>(0, 0)</code>。",
                 "The values are in pixels. The upper-left corner of the image is <code>(0, 0)</code>."))

    installs = {
        "yunet": 'python3 -m pip install "opencv-python>=4.8,<5"',
        "blaze": "python3 -m pip install mediapipe Pillow",
        "skimage": "python3 -m pip install scikit-image Pillow",
    }
    models = {"yunet": vision_library.YUNET_MODEL, "blaze": vision_library.BLAZE_MODEL}
    for name, title, code, outputs, description in examples:
        filename = f"{name}.py"
        intro = p(*description) + script_start(filename)
        model = models.get(name)
        if model:
            model_filename = "yunet.onnx" if name == "yunet" else "blaze.tflite"
            intro += p(f'モデルを同じフォルダに <code>{model_filename}</code> として保存。',
                       f'Save the model beside your script as <code>{model_filename}</code>.')
            intro += asset(model,"モデルファイル","Model file")
        intro += p("Windowsでは <code>python</code> を使う。MediaPipeの比較を試す場合は別のPython環境で行うと、OpenCVのパッケージが重複しない。",
                   "Use <code>python</code> on Windows. For the MediaPipe comparison, use a separate Python environment to avoid installing two OpenCV packages together.") if name == "blaze" else ""
        intro += c.code_html(installs[name],language="shell")
        _, _, setting, change, caption = vision_exercises.TUNING[name]
        input_kind = vision_exercises.comparison_image(name)
        a, b = change.split(" → ")
        comparison = ('<details class="vision-reveal"><summary>'+bi(f"{setting} を変える ({change})",f"Change {setting} ({change})")+'</summary>'
                      +p(*caption)+c.code_html(vision_exercises.tuned_source(name))
                      +'<div class="vision-tutorial-results">'+result(outputs[input_kind],(a,a))
                      +result(exercise_results["tuned"][name],(b,b))+'</div></details>')
        add(name, title, title, intro+c.code_html(code)+run_script(filename)
            +'<div class="vision-tutorial-results">'+result(outputs["portrait"],("ポートレート","Portrait"))
            +result(outputs["group"],("集合写真","Group photo"))+'</div>'
            +explain("集合写真の結果は、入力ファイル名を <code>reitaku.jpg</code> に変更して実行。",
                     "To reproduce the group result, save <code>reitaku.jpg</code> beside your script and use it as the input.")
            +image_download(bi, "reitaku.jpg")
            +comparison)

    yolo_setup = (p("<code>people.py</code>、<code>reitaku.jpg</code>、<code>yolo11n.pt</code> を同じフォルダに置く。",
                    "Save <code>people.py</code>, <code>reitaku.jpg</code>, and <code>yolo11n.pt</code> in the same folder.")
                  +image_download(bi, "reitaku.jpg")+' · '
                  +asset(vision_yolo.MODEL,"YOLO11nモデル","YOLO11n model")
                  +c.code_html('python3 -m pip install ultralytics',language="shell")
                  +explain("標準モデルで <code>classes=[0]</code> は人物。顔の枠が必要なら顔専用のモデルを使う。",
                           "For the standard model, <code>classes=[0]</code> selects people. Use face-specific weights to detect faces."))
    add("yolo","YOLOで人物を探す","Find people with YOLO",
        yolo_setup+c.code_html(vision_yolo.CODE)
        +run_script("people.py")
        +result(yolo_results["standard"],("出力画像","Output"))
        +'<details class="vision-reveal"><summary>'+bi("confidence を 0.25 から 0.6 に変える",
                                                     "Change confidence from 0.25 to 0.6")+'</summary>'
        +c.code_html("confidence = 0.6")
        +'<div class="vision-tutorial-results">'+result(yolo_results["standard"],("0.25","0.25"))
        +result(yolo_results["strict"],("0.6","0.6"))+'</div></details>')

    add("yolo-face","YOLOで顔を探す","Find faces with YOLO",
        p("<code>faces.py</code>、<code>reitaku.jpg</code>、<code>yolo-face.onnx</code> を同じフォルダに置く。",
          "Keep <code>faces.py</code>, <code>reitaku.jpg</code>, and <code>yolo-face.onnx</code> in the same folder.")
        +image_download(bi, "reitaku.jpg")+' · '
        +asset(vision_yolo.FACE_MODEL,"顔検出モデルを開く","Open the face model")
        +explain("モデルを <code>yolo-face.onnx</code> として保存する。",
                 "Save the model as <code>yolo-face.onnx</code>.")
        +c.code_html("python3 -m pip install ultralytics onnx onnxruntime",language="shell")
        +c.code_html(vision_yolo.FACE_CODE)
        +run_script("faces.py")
        +'<div class="vision-tutorial-results">'
        +result(yolo_face,("YOLOv8n-face · conf 0.25","YOLOv8n-face · conf 0.25"))
        +result(yunet_group,("OpenCV YuNet · score 0.50","OpenCV YuNet · score 0.50"))+'</div>'
        +'<details class="vision-reveal"><summary>'+bi("比較に使ったOpenCVコード","OpenCV code used for comparison")+'</summary>'
        +explain("<code>yunet.py</code> として保存。<code>reitaku.jpg</code> と <code>yunet.onnx</code> を同じフォルダに置く。",
                 "Save as <code>yunet.py</code> and put <code>reitaku.jpg</code> and <code>yunet.onnx</code> beside it.")
        +asset(vision_library.YUNET_MODEL, "YuNetモデル", "YuNet model")
        +c.code_html(vision_library.YUNET.replace('"astronaut.png"', '"reitaku.jpg"'))
        +run_script("yunet.py")+'</details>')

    for key, task in vision_exercises.PROJECTS.items():
        filename = f"{key}.py"
        intro = p(*task["caption"]) + script_start(filename)
        if key == "cutout":
            intro += p("モデルを <code>selfie.tflite</code> として同じフォルダに保存。",
                       "Save the model beside the script as <code>selfie.tflite</code>.")
            intro += asset(vision_exercises.SELFIE_MODEL, "人物切り抜きモデル", "Selfie Segmenter model")
        install = {"edges": installs["yunet"], "cutout": installs["blaze"], "shadows": installs["skimage"]}[key]
        add(key, *task["title"], intro+c.code_html(install,language="shell")+c.code_html(task["code"])+run_script(filename)
            +'<div class="vision-tutorial-results">'
            +result({"output":"astronaut.png","summary":""},("入力画像","Input"))
            +result(exercise_results["projects"][key],(task["file"],task["file"]))+'</div>')

    remix = exercise_results["remix"]
    add("face-remix", "顔を絵文字や別の画像に置き換える", "Replace faces with an emoji or picture",
        p("顔の枠ごとに同じ画像を貼る。絵文字の見本 <code>smile.png</code> から試そう。",
          "Paste the same image into each detected face box. Start with the <code>smile.png</code> example.")
        +'<div class="vision-tutorial-results">'
        +result({"output":"reitaku.jpg","summary":""},("元の写真","Original photo"))
        +result(remix["emoji"],("絵文字に差し替え","After adding the emoji"))+'</div>'
        +p("次のファイルを同じフォルダに置く。モデル名は <code>yunet.onnx</code> にする。",
           "Put these files in the same folder. Save the model as <code>yunet.onnx</code>.")
        +'<div class="lesson-links">'
        +asset("replace_faces.py","replace_faces.py を開く","Open replace_faces.py")
        +image_download(bi, "reitaku.jpg")+image_download(bi, "smile.png")
        +asset(vision_library.YUNET_MODEL,"YuNetモデル","YuNet model")+'</div>'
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
        +result(remix["portrait"],("同じ顔に差し替え","After pasting the same portrait")))

    add("video", "動画で顔を探す", "Find faces in a video",
        p("授業で使った動画の冒頭7秒。1コマずつ読んで、写真と同じYuNetで顔の位置を探す。",
          "This seven-second clip starts last year’s video. Read it frame by frame and use the same YuNet detector as for photos.")
        +video_player(bi)
        +p("<code>face_video.py</code>、<code>video.mp4</code>、<code>yunet.onnx</code> を同じフォルダに置く。",
           "Put <code>face_video.py</code>, <code>video.mp4</code>, and <code>yunet.onnx</code> in the same folder.")
        +asset("video.mp4", "元動画", "Original clip")
        +asset(vision_library.YUNET_MODEL, "モデル（yunet.onnx として保存）", "Model (save as yunet.onnx)")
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
        ("models", "検出モデル", "Detection models", ("yunet", "blaze", "skimage", "yolo", "yolo-face")),
        ("media", "画像加工と動画", "Image edits and video", ("face-remix", "edges", "cutout", "shadows", "video")),
    )
    labels = {key: (ja, en) for key, ja, en, _ in sections}
    labels.update({
        "first-run": ("顔に枠を描く", "Draw face boxes"),
        "tune": ("検出の設定", "Tune the detector"),
        "coordinates": ("枠の座標", "Box coordinates"),
        "skimage": ("scikit-image · LBP", "scikit-image · LBP"),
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
