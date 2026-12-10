"""Curated Week 11 reference gallery from the 2025 Week 12 student work."""


def build(folder, c, version, release):
    bi, p = c.bi, c.p
    header = ('<header class="lecture-header"><a data-fixed-return href="challenge.html">← '
              +bi("チャレンジ","Challenge")+'</a><span class="lecture-mark">PRG / 26–2</span>'
              '<button id="language-toggle" class="language-toggle" type="button">EN</button></header>')

    def scene(number, alt, ja, en):
        return (f'<figure class="vision-evidence"><img src="student-villagers-{number}.webp" '
                f'width="1000" height="563" alt="{alt}"><figcaption>'
                +bi(ja, en)+'</figcaption></figure>')

    villagers = (
        '<section><h2>'+bi("Minecraftの村人を数える","Counting Minecraft villagers")+'</h2>'
        +'<div class="vision-student-scenes">'
        +scene(2, "Seventeen YOLO boxes in a Minecraft village square",
               "広場 · 17枠", "Village square · 17 boxes")
        +scene(5, "YOLO boxes around a Minecraft villager and a wall torch misidentified as a villager",
               "室内 · 松明にも枠が付いた", "Indoors · A torch got a box")
        +'</div>'
        +p("54枚の画像でYOLOを学習。遠くの村人は見落としやすく、室内では松明を村人と誤検出した。",
           "The student trained YOLO on 54 images. It tended to miss distant villagers and mistook a torch for one.")
        +'<details class="vision-reveal"><summary>'+bi("ほかの3シーンを見る","See three more scenes")+'</summary>'
        +'<div class="vision-student-scenes">'
        +scene(1, "Four YOLO boxes in a different Minecraft scene",
               "通り · 4枠", "Street · 4 boxes")
        +scene(3, "Single detection on a nearby villager with distant villagers unmarked",
               "近くの村人 · 1枠", "Nearby villager · 1 box")
        +scene(4, "One villager detection in a crowded outdoor scene seen from above",
               "少し高い場所から · 1枠", "View from above · 1 box")
        +'</div></details></section>'
    )
    crowds = (
        '<section><h2>'+bi("群衆と水中で顔を探す","Finding faces in crowds and underwater")+'</h2>'
        '<figure class="vision-student-numbers"><div><strong>6</strong><span>'+bi("群衆の写真1","Crowd photo 1")+'</span></div>'
        '<div><strong>27</strong><span>'+bi("群衆の写真2","Crowd photo 2")+'</span></div><figcaption>'
        +bi("提出Notebookに記録された検出数","Box counts recorded in the student’s notebook")+'</figcaption></figure>'
        '<h3>'+bi("水中の写真を比べる","Two underwater photos")+'</h3>'
        '<dl class="vision-student-observations"><div><dt>'+bi("泡と曇ったゴーグル","Bubbles and fogged goggles")+'</dt><dd>'
        +bi("顔を見落とした。右上の空間に2枠。","The face was missed. Two boxes appeared in empty space.")+'</dd></div>'
        '<div><dt>'+bi("顔がはっきり見える写真","A clearer view of the face")+'</dt><dd>'
        +bi("人の顔を検出。近くのクマノミには枠なし。","The person’s face got a box. The nearby clownfish had none.")
        +'</dd></div></dl>'
        +p("学生は検出した顔をぼかす処理も作った。","The student also wrote a step that blurs detected faces.")
        +'</section>'
    )
    diet_categories = (
        ("#168038", "正面・目が開いている", "Facing forward · eyes open"),
        ("#a87400", "正面・目を閉じている", "Facing forward · eyes closed"),
        ("#bf3838", "下を向いている", "Looking down"),
        ("#2766b1", "顔の状態が判別できない", "Face details unavailable"),
    )
    diet = (
        '<section class="vision-student-diet"><h2>'+bi("国会写真の「居眠り」を検出？","Sleeping politicians?")+'</h2>'
        '<div class="vision-student-diet-layout"><figure class="vision-evidence">'
        '<a href="https://github.com/nami9983/FACE/blob/main/result_inemuri1.jpg" target="_blank" rel="noopener">'
        '<img src="https://github.com/nami9983/FACE/blob/main/result_inemuri1.jpg?raw=true" '
        'alt="Student output showing color-coded boxes around people in a Diet photo" width="800" height="532" '
        'referrerpolicy="no-referrer"></a><figcaption>'
        +bi("学生の出力画像 · 3枚のうち1枚", "Saved student output · one of three photos")+'</figcaption></figure><div>'
        +p("YOLOで人物を見つけ、MediaPipeで目の開き方と顔の向きを推定。国会の写真3枚を色分けした。",
           "The student used YOLO to find people and MediaPipe to estimate eye closure and head direction in three Japanese Diet photos.")
        +'<ul class="vision-student-legend">'+''.join(
            f'<li style="--box-color:{color}">'+bi(ja,en)+'</li>' for color,ja,en in diet_categories
        )+'</ul>'
        +p("1枚の写真でわかるのは、その瞬間の目や顔の向きまで。居眠りかどうかは判断できない。",
           "A still image captures a moment of eye or head position. It cannot establish whether someone is asleep.")
        +'<a class="vision-source" href="https://github.com/nami9983/FACE/blob/main/FACE1.ipynb" target="_blank" rel="noopener">'
        +bi("元のNotebookで色分けされた写真を見る","See the annotated photos in the original notebook")+' ↗</a></div></div></section>'
    )
    head=c.page_head("Week 11 · Student work from 2025","course-pages.css","course-page.js",version)
    c.write(folder/"last-year.html",head+f'<link rel="stylesheet" href="vision.css?v={version}"></head>'
            +f'<body class="vision-tutorial vision-student-gallery" data-release="{release}">'+header
            +'<main id="course-page" hidden><h1>'+bi("2025年の学生作品","Student work from 2025")+'</h1>'
            +diet+'<div class="vision-gallery-grid">'+villagers+crowds+'</div></main></body></html>\n')
