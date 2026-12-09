"""Curated Week 11 reference gallery from the 2025 Week 12 student work."""

def build(folder, c, version, release):
    bi, p = c.bi, c.p
    header = ('<header class="lecture-header"><a data-fixed-return href="challenge.html">← '
              +bi("チャレンジ","Challenge")+'</a><span class="lecture-mark">PRG / 26–2</span>'
              '<button id="language-toggle" class="language-toggle" type="button">EN</button></header>')
    villagers = (
        '<section><h2>'+bi("Minecraftの村人を数える","Counting Minecraft villagers")+'</h2>'
        '<figure class="vision-evidence"><img src="student-villagers-2.webp" width="1000" height="563" '
        'alt="Student YOLO output with blue labeled boxes around Minecraft villagers"><figcaption>'
        +bi("学生の出力画像 · 17枠","Saved student output · 17 boxes")+'</figcaption></figure>'
        +p("54枚の画像でYOLOを学習。小さく写った村人や、重なっている村人を見落とした。",
           "The student trained YOLO on 54 images and found that it missed small or overlapping villagers.")
        +'<details class="vision-reveal"><summary>'+bi("別のシーンを見る","Show another scene")+'</summary>'
        '<figure class="vision-evidence"><img src="student-villagers-1.webp" width="1000" height="563" '
        'alt="Student detector output for a second scene with four villager boxes"><figcaption>'
        +bi("学生の出力画像 · 4枠","Saved student output · 4 boxes")+'</figcaption></figure></details></section>'
    )
    crowds = (
        '<section><h2>'+bi("群衆と水中で顔を探す","Finding faces in crowds and underwater")+'</h2>'
        '<figure class="vision-student-numbers"><div><strong>6</strong><span>'+bi("群衆の写真1","Crowd photo 1")+'</span></div>'
        '<div><strong>27</strong><span>'+bi("群衆の写真2","Crowd photo 2")+'</span></div><figcaption>'
        +bi("提出Notebookに記録された検出数","Box counts recorded in the student’s notebook")+'</figcaption></figure>'
        +p("顔をぼかす機能も制作。水中の写真では顔を見落とし、顔がない場所に2つの枠が付いた。",
           "The student also built a face-blurring step. In one underwater image, the detector missed the face and drew two boxes on empty space.")
        +'</section>'
    )
    head=c.page_head("Week 11 · Student work from 2025","course-pages.css","course-page.js",version)
    c.write(folder/"last-year.html",head+f'<link rel="stylesheet" href="vision.css?v={version}"></head>'
            +f'<body class="vision-tutorial vision-student-gallery" data-release="{release}">'+header
            +'<main id="course-page" hidden><h1>'+bi("2025年の学生作品","Student work from 2025")+'</h1>'
            +'<div class="vision-gallery-grid">'+villagers+crowds+'</div></main></body></html>\n')
