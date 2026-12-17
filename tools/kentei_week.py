"""Week 12 · From reading Python to building a personal project."""
from contextlib import redirect_stdout
from io import StringIO
from html import escape
import base64
import json
import project_demos as demos

RELEASE = '2026-12-17T12:00:00+09:00'
VERSION = '20261217-studio'
PROJECT = '../../final-project.html'
SAMPLES = 'https://programming-sc.com/sample/'
PDF = 'https://programming-sc.com/wp-content/themes/programming_sc_theme/img/sample/pdf/python/sample_python_lv{}.pdf?ver=20251128'
TITLE = ('Python検定と最終プロジェクト', 'Python exams and your final project')
# Short, original exercises using the question formats in the linked samples.
EXAMPLES = [
    (1, 1, 'この出力になるのは？', 'Which line makes this output?',
     'print("GO" * 2)', ['print("GO", "GO")','print("GO" * 2)','print("GO" + "2")'], 1,
     '文字列を2回繰り返すと、間に空白は入りません。', 'Repeating a string adds no spaces. A comma would add a space.'),
    (2, 1, 'どの順番で光る？', 'Which lights turn on?',
     'lights = ["A", "B", "C"]\nfor i in range(1, 3):\n    print(lights[i])',
     ['A\nB', 'A\nB\nC', 'B\nC'], 2,
     'i は 1 → 2。先頭は 0 番なので、2番目の B からです。', 'i takes 1, then 2. Index 0 is A, so the first light here is B.'),
    (4, 2, '最後に表示される数は？', 'Which number prints last?',
     'energy = 7\nwhile energy > 0:\n    print(energy)\n    energy -= 3', ['1','0','-2'], 0,
     '表示は 7 → 4 → 1。次は −2 なので、表示の前に止まります。', 'The output is 7 → 4 → 1. The next value is −2, so the loop stops before printing it.')
]

# Each solution is executed during the build. Feedback is shown only after grading.
PRACTICE_MINUTES = 15
PRACTICE = [
    (1, 'スコア','Score','表示される数は？','Which number is printed?',
     'points = 5\nprint(points + 2 * 4)', ['28','13','11','20'],
     '先に 2 × 4 を計算し、5 を加えます。','Multiply 2 by 4 first, then add 5.'),
    (1, '合言葉','Passcode','何が表示される？','What is printed?',
     'key = "7"\nprint(key * 2)', ['14','7 7','72','77'],
     '"7" は文字列です。2倍すると、空白を入れずに2回繰り返して 77 になります。','"7" is a string. Multiplying it by 2 repeats it twice without a space, giving 77.'),
    (2, 'ASCII','ASCII','このコードが描くのは？','Which pattern does this draw?',
     'for i in range(1, 3):\n    print(">" * i)', ['>\n>>\n>>>','>>\n>','>\n>>','>>'],
     'range(1, 3) の i は 1 と 2。3 は含みません。','range(1, 3) gives 1 and 2. The stop value 3 is excluded.'),
    (2, '必殺技','Special move','どの技が出る？','Which move is printed?',
     'moves = ["JUMP", "TURN", "DASH"]\nprint(moves[1])', ['TURN','JUMP','DASH','1'],
     'リストの先頭は 0 番です。moves[0] が JUMP、moves[1] が TURN です。','List positions start at 0. JUMP is at index 0, so index 1 gives TURN.'),
    (3, '関数と型','Function and type','最後に表示される数を入力してください。','Enter the number this prints.',
     'def double(n):\n    return n * 2\n\nprint(double(int("4")))', None,
     'int("4") で文字列が整数の 4 になります。関数は 4 × 2 を返します。','int("4") turns the string into the integer 4. The function then returns 4 × 2.'),
    (3, '残り体力','Health points','ダメージを受けた後、何が表示される？','What prints after the hit?',
     'hp = 4\nhp -= 4\nif hp > 0:\n    print("PLAY")\nelse:\n    print("END")', ['PLAY','0','END','4'],
     '体力は 4 − 4 で 0。0 は 0 より大きくないので、else の END が表示されます。','The hit leaves 0 HP. Zero is not greater than zero, so the else branch prints END.'),
    (4, 'あと何回？','How many trips?','ループ終了後の trips はいくつ？','What is trips after the loop?',
     'people = 9\ntrips = 0\nwhile people > 0:\n    people -= 3\n    trips += 1\nprint(trips)', None,
     'people が 9 → 6 → 3 → 0 と減る間に trips が 3 回増えます。','people drops from 9 to 6, 3 and 0. Each of the three changes adds one trip.'),
    (4, '花火の合計','Firework count','打ち上げる花火は全部で何発？','How many fireworks launch in total?',
     'total = 0\nfor beat in range(1, 7):\n    if beat % 2 == 0:\n        total += 3\nprint(total)', None,
     '2 で割った余りが 0 になるのは 2、4、6 拍目。3回とも3発ずつなので、合計9発です。','Beats 2, 4 and 6 have remainder 0 when divided by 2. Three launches of three fireworks give 9.'),
    (5, '天気データ','Weather data','各行は [最低気温, 最高気温] です。表示されるのは？',
     'Each row is [low, high]. Which output do you get?',
     'days = [[5, 12], [7, 16], [2, 10]]\nfor day in days:\n    if day[1] >= 12:\n        print(day[0])',
     ['12\n16', '7', '5\n7\n2','5\n7'],
     '最高気温が 12 以上なのは最初の2日。表示するのは day[0]、つまりその日の最低気温です。','The first two highs reach 12 or more. The code prints day[0], the low on each of those days.'),
    (5, 'コンボボーナス','Combo bonus','最後に表示される合計点は？','What is the final score?',
     'def points(n):\n    if n >= 5:\n        return n * 2\n    return n\n\ntotal = 0\nfor hits in [3, 5, 6]:\n    total += points(hits)\nprint(total)', None,
     '5回以上のコンボだけ得点が2倍になります。関数の戻り値は 3、10、12 なので、合計は 25 です。','Only combos of five hits or more earn double points. The function returns 3, 10 and 12, which add up to 25.')
]

def result(code):
    out = StringIO()
    with redirect_stdout(out):
        exec(code, {})
    return out.getvalue().rstrip('\n')

def quiz_data():
    rows = []
    for level,ja,en,pj,pe,code,options,why_j,why_e in PRACTICE:
        answer = result(code)
        if options:
            assert options.count(answer) == 1
        rows.append(dict(level=level, title=[ja,en], prompt=[pj,pe], code=code, options=options,
                         answer=answer, why=[why_j,why_e]))
    return '<script type="application/json" id="practice-data">' + json.dumps(rows, ensure_ascii=False).replace('<',r'\u003c') + '</script>'

def b(ja,en):
    return f'<span class="ja">{ja}</span><span class="en">{en}</span>'

def link(url,ja,en):
    return f'<a href="{url}" target="_blank" rel="noopener">{b(ja,en)}</a>'

def py(code):
    return '<pre class="source" data-language="python"><code>'+escape(code)+'</code></pre>'

def label(text):
    return '<div class="folio">'+text+'</div>'

def title(ja,en):
    return '<h2>'+b(ja,en)+'</h2>'

def note(ja,en):
    return '<p class="sub">'+b(ja,en)+'</p>'

def rows(items):
    return '<div class="lines">'+''.join(f'<div><strong>{k}</strong><div>{b(ja,en)}</div></div>' for k,ja,en in items)+'</div>'

def clock(seconds):
    return f'''<div class="timer" data-seconds="{seconds}"><time>{seconds//60:02d}:00</time>
    <button type="button" data-start>{b("開始","Start")}</button>
    <button type="button" data-reset title="Reset" aria-label="Reset">↺</button></div>'''

def exercise(ex):
    lvl,page,j,e,code,options,answer,wj,we=ex
    output=result(code)
    if lvl==1:
        assert [result(c) for c in options].index(output)==answer
        lead='<div class="target"><small>OUTPUT</small><code>'+escape(output)+'</code></div>'
    else:
        assert options[answer] == (output.splitlines()[-1] if lvl == 4 else output)
        lead=py(code)
    buttons=''.join(f'<button type="button" aria-pressed="false"><small>{"ABC"[i]}</small><code>{escape(option)}</code></button>' for i,option in enumerate(options))
    return (label('PROKEN &nbsp; / &nbsp; LEVEL '+str(lvl)+' &nbsp; · &nbsp; '+link(PDF.format(lvl)+'#page='+str(page),'公式サンプル（同じ形式の例題）','Official sample of this format'))
        +title(j,e)+f'<div class="riddle" data-correct="{answer}"><div>{lead}</div><div class="picks">{buttons}</div></div>'
        +'<div class="riddle-foot"><button class="reveal" data-reveal aria-expanded="false">'+b('答えを見る','Reveal')+'</button>'
        +'<div class="reason" hidden><strong>'+'ABC'[answer]+'</strong>'+b(wj,we)+'</div></div>')

def workbench():
    return '<div class="test" data-no-copy data-test><div class="test-bar">'+clock(PRACTICE_MINUTES*60)+'<div data-tabs></div></div><div data-paper></div><div data-report hidden></div></div>'

# Use the same minimum and studio plan on the slides and in the assignment.
CORE = [
    (b('変数','Variable'), '変数に、作品で使う値を入れる。', 'Store a value your project uses in a variable.'),
    ('if', '条件によって処理を変える。', 'Make a decision that affects the result.'),
    ('for / while', '同じ処理を繰り返す。どちらか一つでOK。', 'Repeat a step using either kind of loop.'),
    ('def → return', '引数を受け取り、結果を返す関数を作って使う。', 'Write and call a function that takes an argument and returns a result.')
]
STUDIO = [
    ('05 min','授業で作ったものに、自分ならどんな機能を足す？ 新作もOK。','What would you add to a past project? You can also start fresh.'),
    ('20 min','一番面白い部分を小さく作り、Pythonで動かす。','Build and run a small version of the part you find most interesting.'),
    ('05 min','コードを1行変えて、結果を予想してから実行する。','Edit one line. Predict what will change, then run it.')
]
EXPLAIN = ('自分のコードは、どの行を聞かれても、何をしているか、なぜ必要かを自分の言葉で説明できるようにしよう。','Be ready to explain what any line of your code does and why you need it.')


PROTOTYPE = [
    ('01','自分なりの工夫を加えた機能が1つ動けばOK。','Get one feature working that shows your own idea.'),
    ('02','.py または .ipynb と実行に必要なファイル。複数ならZIPで。','Include a .py or .ipynb and any files it needs. Zip multiple files.'),
    ('03','ねらいと工夫・実行方法・次に改善したい点をコメントかMarkdownに。','In comments or Markdown, describe your idea, what you added, how to run it and one next step.')
]
PEER = ('次回はペアで作品を試します。どの行も自分の言葉で説明できるように。','Next class, a partner will try your work. Be ready to explain any line.')

def deck():
    slides=[]
    def add(key,body):
        slides.append((key,body))
    add('showcase', '<div class="recap-copy">'+label('WEEK 11 &nbsp; / &nbsp; SHOW &amp; TELL')
        +'<h2 class="huge">'+b('みんなの<br><em>画像認識。</em>','Your work<br><em>in images.</em>')+'</h2>'
        +note('何を検出した？ 予想と違ったところは？','What did Python find? What surprised you?')
        +link('../../gallery.html?week=11','みんなの作品を開く','Open the class gallery')
        +'</div>'+demos.showcase())
    chevrons=''.join(f'<path d="M{x} 26l94 127-94 127" fill="none" stroke="{color}" stroke-width="44"/>' for x,color in [(20,'#d4e6ff'),(158,'#82afff'),(296,'#2154ee')])
    add('prompt',f'''<div class="cover"><div>{label('PROGRAMMING &nbsp; / &nbsp; 12.17')}
        <h1>Python<span>{b("検定"," exams")}</span></h1>
        {note("実行する前に、答えが見える？","Can you read the result before you run it?")}</div>
        <svg viewBox="0 0 430 310" aria-hidden="true">{chevrons}</svg></div>''')
    add('certifications',label('01 &nbsp; / &nbsp; PYTHON IN JAPAN')+title('どんな試験がある？','Two ways to test your Python')
        +'<div class="routes"><div><strong>1–6</strong><h3>'+b('プログラミング能力検定（プロ検）','Proken · Python')+'</h3>'
        +note('Pythonの読み書きを6段階で測る検定。今日はこの形式を体験しよう。','Six levels test your ability to read and write Python. We’ll try this format today.')
        +link(SAMPLES,'レベル別の公式サンプル','Official samples by level')+'</div><div><strong>40<small> / 60 min</small></strong><h3>'
        +b('Python 3 エンジニア認定基礎試験','Python 3 Certified Engineer Basic Exam')+'</h3>'
        +note('Pythonの文法を問う選択式40問。制限時間は60分。','A 60-minute exam with 40 multiple-choice questions about Python syntax.')
        +link('https://pythonic-exam.com/exam/basic','公式の出題範囲','Official exam outline')+'</div></div>')
    add('why',label('WHAT YOU LEARN')+title('検定をどう活かす？','What can you do with the result?')
        +rows([('01','成績表で、苦手な単元を見つける。','Use the score report to spot gaps.'),
               ('02','次のレベルを、復習の目標にする。','Pick the next level as a study goal.'),
               ('03','面接で、合格したレベルと自分の作品を一緒に紹介する。','In an interview, pair the level you passed with a project you can explain.')])
        +link('https://programming-sc.com/student02/','プロ検の成績表と学習アドバイス','Proken results and study advice'))
    for example in EXAMPLES:
        add('sample-'+str(example[0]),exercise(example))
    add('project',label('02 &nbsp; / &nbsp; FINAL PROJECT &nbsp; · &nbsp; 20%')+'<h2 class="huge">'+b('最終プロジェクト。<br><em>テーマは自由。</em>','Final project.<br><em>Your choice.</em>')+'</h2>'
        +note('これまでの作品を発展させても、新しいことに挑戦してもOK。Pythonで何を作りたい？','Build on your past work or try something new. What would you like to make in Python?'))
    add('minimum',label('PYTHON &nbsp; / &nbsp; CORE')+title('どんな作品にも、授業で学んだ基本を。','Four basics for any project.')
        +rows(CORE)+note('完成版では4つの基本を組み合わせよう。自分で工夫した機能を2通りの入力で試し、AIを参考にした行も含めて説明できるように。','Use all four. Try your own feature with two inputs. Explain every line, including any code you adapted from AI.'))
    add('rubric',label('FINAL PROJECT &nbsp; / &nbsp; 20 POINTS')+title('完成版で見るところ','How the final project is marked')
        +rows([('06','何を作りたいと思った？ 自分で工夫した点は？','What did you want to make? Which choices made it yours?'),
               ('07','他の人が動かせる。コード全体を説明できる。説明例を2か所書く。','Others can run it. Explain any line and document two examples in writing.'),
               ('07','通常・境界・人や資料との照合。修正理由とAI利用時の判断も記録。','Check a normal input, an edge case and a result against a person or source. Log a revision and any AI decisions.')])
        +note('実行済み .ipynb または .py と必要なデータ、README、記録、振り返り（200〜300字）。','Include a run .ipynb or working .py, data, README, work log and reflection (120–180 English words).')
        +link(PROJECT,'提出物・採点基準を開く','Full requirements and rubric'))
    add('dates',label('UNIPA &nbsp; / &nbsp; JST')+title('試作から完成まで','Prototype to final.')
        +rows([('12 / 17','今日の授業で、まず一つ動かす。','Start today. Get one feature working.'),
               ('01 / 06','授業前日の水曜 23:59 までに試作版を提出。','Prototype due Wednesday at 23:59, the night before class.'),
               ('01 / 13','最終週の水曜 23:59 までに完成版を提出。','Final week · Finished project due Wednesday at 23:59.')]))
    add('exam',label('03 &nbsp; / &nbsp; JAN 14 &nbsp; · &nbsp; 20%')+'<div class="exam-grid"><div class="big-num">30<small>min</small></div><div>'
        +title('もう一つ、期末試験。','And a short final exam.')+note('全10問・20点。個人で解答。生成AIは使いません。','10 questions, 20 points. Work alone without AI.')
        +note('学期前半のPythonの基本から、検定形式の選択問題と短い記述問題。','Certification-style questions and short answers on Python basics from the first half of the course.')
        +'<div class="concepts">print &nbsp; + − × &nbsp; str &nbsp; int &nbsp; list<br>if &nbsp; for &nbsp; while &nbsp; def</div></div></div>'
        +note('本番はUNIPAで配布・授業内に .ipynb で提出。今日は15分の練習から。','Get the final on UNIPA and submit your .ipynb in class. Today we’ll practice for 15 minutes.'))
    add('practice', '<div class="test-heading">'+label(f'{PRACTICE_MINUTES} MIN &nbsp; / &nbsp; '+b(f'練習{len(PRACTICE)}問・AIなし・提出不要',f'{len(PRACTICE)} QUESTIONS · NO AI · NO SUBMISSION'))
        +link('practice.html','練習問題を開く','Open practice test')+'</div>'+workbench())
    add('make',label('04 &nbsp; / &nbsp; FINAL PROJECT STUDIO')+'<h2 class="huge">'+b('好きなことを、<br><em>Pythonで。</em>','Take something you love.<br><em>Try it in Python.</em>')+'</h2>'
        +note('「授業では＿＿ができた。自分の作品では、さらに＿＿ができる。」<br>VS Codeで .py か .ipynb を開き、その機能を一つ動かそう。','“In class I could ____. My version also lets you ____.”<br>Open a .py or .ipynb in VS Code and get that feature working.')
        +link('challenge.html','制作の進め方と試作版の提出方法','Project brief and prototype submission'))
    add('apps',demos.apps(py))
    add('evolve',label('wave.py &nbsp; / &nbsp; REMIX')+title('1行変えると、ルールが変わる。','One line changes the game.')
        +demos.walkthrough(py))
    add('explain',label('CODE CHECK &nbsp; / &nbsp; '+b('気になる行をクリック','PICK ANY LINE'))+title('この行、なぜ必要？','Why is this line here?')
        +demos.explain()+note(*EXPLAIN))
    add('build',label('BUILD &nbsp; / &nbsp; 30 MIN')+title('まず、面白いところから。','Start with the interesting part.')
        +rows(STUDIO)+clock(1800))
    add('pair',label('PAIR TEST &nbsp; / &nbsp; 10 MIN')+title('相手に1行、選んでもらおう。','Let your partner pick a line.')
        +'<div class="quote">'+b('「ここを変えると？」','“What if we change this?”')+'</div>'
        +note('作品を見せて、その行の役割を説明。予想してから変更し、実行して確かめよう。5分で交代。','Demo your work and explain the line. Predict the effect of an edit, then try it. Swap after five minutes.')+clock(600))
    add('submit',label(b('1月6日（水）23:59　授業前日まで','JAN 6 · WED · 23:59 JST'))+title('試作版をUNIPAへ。','Submit your prototype to UNIPA.')
        +rows(PROTOTYPE)
        +note(*PEER)
        +'<div class="end-links">'+link('challenge.html#prototype','試作版のチェック','Prototype checklist')+link(PROJECT,'1月13日の完成版の要項','January 13 final requirements')+'</div>')
    return slides

SPEC=dict(title=TITLE[1], title_ja=TITLE[0], date='2026-12-17', slides=deck())

def agenda():
    return '''---
week: 12
publish_at: 2026-12-17T12:00:00+09:00
preview: true
phase: MAKE
practice_mix: Human 50% · AI 50%
practice_mix_ja: 人 50% · AI 50%
title: Python exams and your final project
title_ja: Python検定と最終プロジェクト
course_date: 2026-12-17
course_time: 13:10–14:50
overview: Review Python basics and start building your final project.
overview_ja: Pythonの基礎を振り返り、最終プロジェクトに取りかかる。
notebook_title: 15-minute practice test
notebook_title_ja: 15分の練習問題
challenge_title: Project challenge
challenge_title_ja: 最終作品チャレンジ
homework_title: Final project prototype
homework_title_ja: 最終プロジェクト（試作版）
homework_due: 2027-01-06T23:59:00+09:00
---
## Student Work
EN: [Week 11 image recognition gallery](gallery.html?week=11) — What did the program spot? What did it miss?
JP: [みんなの作品　Week 11 画像認識](gallery.html?week=11)　何を見つけた？ 何を見逃した？
## Lecture Flow
EN:
1. Week 11 show and tell
2. Python certification and exam practice
3. Final project studio
JP:
1. 先週の作品紹介
2. Python検定と期末試験の練習
3. 最終プロジェクトの試作
## In-Class Notebook
EN: [Start the 15-minute practice test](weeks/week-12/practice.html) · 10 questions, two per level. Work alone without AI. Select Grade for your score, answers and explanations. No submission.
JP: [15分の練習問題を開く](weeks/week-12/practice.html)　各レベル2問、全10問。生成AIを使わず一人で解こう。「採点する」で点数と解説を確認。提出不要。
## In-Class Challenge
EN: Choose any topic or format. Extend a class technique with an idea of your own. Get one part working in Python. Use variables, if, a loop and your own function in the finished project. Be ready to explain any line to a classmate.
JP: テーマも形式も自由。授業で学んだことに自分の工夫を加え、機能を一つ動かそう。完成版には変数・if・繰り返し・自作関数を使う。どの行も自分の言葉で説明できるようにしよう。
## Take-Home Assignment
EN: Choose any topic. Build on a Python skill from class and get **one feature of your own** working.

- **Upload to UNIPA** — Your .py or .ipynb and any files it needs. Use one ZIP for multiple files.
- **Add a short note** — Describe the idea and your contribution, how to run it and one improvement you plan to make. Use comments or Markdown.

Next class, a partner will try your prototype. Be ready to explain any line of code.
JP: テーマは自由です。授業で学んだPythonに自分なりの工夫を加え、**機能を1つ**動かしましょう。

- **UNIPAに提出**　.py または .ipynb と実行に必要なファイル。複数ある場合はZIPにまとめてください。
- **コメントまたはMarkdownに記入**　作品のねらいと工夫した点、実行方法、次に改善したい点を短く書いてください。

次回はペアで作品を試します。コードのどの行も自分の言葉で説明できるようにしておきましょう。
## Resources
- [Week 12 Lecture — Python exams and your final project](weeks/week-12/lecture.html) {lecture}
- [制作の手順と .py 実行例 / Build guide and .py examples](weeks/week-12/challenge.html) {challenge}
- [試作版のチェック / Prototype checklist](weeks/week-12/challenge.html#prototype) {homework}
- [Final Project Requirements](content/final-project.md) {support}
'''

def challenge():
    return (label('WEEK 12 &nbsp; / &nbsp; PROJECT CHALLENGE')
        +'<h1>'+b('テーマも、作り方も自由。','Make something of your own.')+'</h1>'
        +note('作りたいもの、調べたいこと、笑ってほしいネタ。どこから始めてもOK。これまでの課題を発展させても、新しく始めてもかまいません。','Start with a curiosity, a joke or something you want to make. You can develop an earlier assignment or start fresh.')
        +note('授業の作例を出発点に、「自分の作品だからこそできること」を一つ考えよう。たとえば、予報を表示するプログラムに、撮影日を提案する機能を足す。使う人が何をできるようになった？','What can someone do with your version that the class example couldn’t do? For instance, a forecast could help a dance crew pick a filming day. Choose a change that matters to your audience.')
        +title('完成版で使うPythonの基本','Python basics for the finished project')
        +rows(CORE)
        +title('どの行を聞かれても、説明できる？','Can you explain any line?')
        +note(*EXPLAIN)
        +note('AIや参考サイトを使った部分も同じです。説明しにくいところは、実際に値を変えて試すか、自分でわかる形に書き直そう。','This includes code you adapted from AI or online examples. Change a value and see what happens, or rewrite a confusing part more simply.')
        +title('今日の30分','Your first 30 minutes')+rows(STUDIO)
        +'<div class="end-links">'+link('../../viewer.html?file=weeks%2Fweek-12%2Fchallenge-starter.ipynb','任意のひな形を開く','Optional project notebook')+'</div>'
        +title('ペアで10分','Ten minutes in pairs')
        +note('作品を見せ、相手にコードを1行選んでもらう。その行の役割を説明し、変えたらどうなるかを予想して試そう。5分で交代。','Show your work. Let your partner choose a line. Explain it, predict the effect of a change and try it. Swap after five minutes.')
        +'<section id="prototype">'+label('UNIPA &nbsp; / &nbsp; '+b('1月6日（水）23:59　授業前日まで','JAN 6 · WED · 23:59 JST'))+title('最終プロジェクト（試作版）','Final project prototype')
        +rows(PROTOTYPE)
        +note('記入例　気温・降水確率・風速から撮影日を提案します。weather.py で 1（柏）、1（撮影）の順に入力。次は時間帯も選べるようにしたいです。','Example — I use temperature, wind and precipitation to pick a filming day. In weather.py enter 1 for Kashiwa and 1 for filming. Next I want to suggest a time of day.')
        +note(*PEER)+'</section>'
        +title('完成版は1月13日 23:59','Finished project · January 13, 23:59 JST')
        +note('入力や設定を2通り試す。全体を説明できるようにし、うち2か所の説明を文章で残そう。提出物と配点は要項で確認。','Test two inputs or settings. Be ready to explain the whole program. Document two examples in writing. See the guide for the full submission checklist.')
        +link(PROJECT,'完成版の要件・配点','Final requirements and rubric')
        +title('授業の作例に、何を足す？','Optional inspiration')
        +note('好きな例を開き、.py を保存。VS Codeで保存先のフォルダーを開き、「ターミナル」→「新しいターミナル」で自分のOSのコマンドを実行します。','Choose any example and save its .py file. Open that folder in VS Code, choose Terminal → New Terminal and run the command for your OS.')
        +note('実行結果は配布ファイルをPythonで動かしたものです。まず1行変えて、もう一度試してみよう。','The output below comes from running the downloadable scripts in Python. Edit a line and try again.')
        +'<div class="end-links"><a href="starter-files.zip" download="week-12-starter.zip">'+b('Pythonの作例4本とNotebookをまとめて保存（ZIP）','Download all four scripts and notebooks (ZIP)')+'</a></div>'
        +'<section id="matplotlib"><h3>'+b('グラフと地図の準備','Charts and maps')+'</h3>'
        +note('文字での実行と wave.py は Python だけでOK。グラフには matplotlib、地図には folium を使います。必要な場合だけ、次のうち1行を初回に実行。','Text mode and wave.py work with Python alone. For charts (Matplotlib) and maps (Folium), run one line for your setup once.')
        +'<div class="run-lines"><span>Mac</span><code>python3 -m pip install matplotlib folium</code><span>Windows</span><code>py -m pip install matplotlib folium</code><span>Notebook</span><code>%pip install matplotlib folium</code></div>'
        +note('ターミナルではグラフを閉じて次の入力へ。地図の表示と最新の天気の検索にはネット接続が必要です。下のプレビューは配布コードを実行した結果です。','Close the plot window to continue in the terminal. Maps and live searches need internet access. The examples below show actual Python results.')
        +'<div class="end-links">'+link('https://open-meteo.com/en/docs','Open-Meteo 週間予報','Open-Meteo forecast')+link('https://open-meteo.com/en/docs/geocoding-api','都市検索','City search')+link('../week-08/bike.csv','第8週 bike.csv','Week 8 bike.csv').replace('target="_blank"', 'download')+'</div></section>'
        +demos.guide(py)
        +'<div class="end-links">'+link('lecture.html?slide=15','授業の作例を見る','View the examples in class')+link('../week-07/weather-code.html','第7週の天気API','Week 7 weather API')+link('../week-08/challenge.html','自転車データの出典と集計方法','Bike data and how to count it')+link('../../viewer.html?file=weeks%2Fweek-12%2Fpractice.ipynb','実行例を見る','View worked examples')+'</div>')


def build(root,c):
    dest=root/'weeks/week-12'
    demos.write_charts(dest)
    demos.write_map(dest)
    def page(name,content,deck=False,quiz=False):
        head=c.page_head('Week 12 · '+name,'course-decks.css' if deck else 'course-pages.css',
                         'course-decks.js' if deck else 'course-page.js',VERSION)
        if deck:
            head+='<link rel="stylesheet" href="../../assets/slide-annotations.css"><script src="../../assets/slide-annotations.js" defer></script><script src="../../assets/slide-swipe.js" defer></script>'
        head+=f'<link rel="stylesheet" href="kentei.css?v={VERSION}">'
        if quiz:
            head+=f'<link rel="stylesheet" href="quiz.css?v={VERSION}-10q"><script src="quiz.js?v={VERSION}-10q" defer></script>'
        if deck or not quiz:
            head+=f'<link rel="stylesheet" href="projects.css?v={VERSION}-festival">'
        if deck:
            head+=f'<script src="kentei.js?v={VERSION}" defer></script>'
        if deck or not quiz:
            head+=f'<script src="projects.js?v={VERSION}-festival" defer></script>'
        cls='lecture-page course-deck' if deck else 'work-page'
        return head+f'''</head><body class="kentei {cls}" data-week="12" data-release="{RELEASE}">
<header class="lecture-header"><a id="lecture-return" class="return-link" href="../../agenda.html?open=12#week-12">← {b('授業予定','Agenda')}</a><span class="lecture-mark">PRG / 26–2</span><button id="language-toggle" class="language-toggle" type="button">EN</button></header>'''+content+(quiz_data() if quiz else '')+'</body></html>\n'
    sections='\n'.join(f'<section class="slide ks k-{key}" data-slide data-slide-number="{i}" data-ink-id="w12-{key}" hidden>{body}</section>' for i,(key,body) in enumerate(SPEC['slides'],1))
    slides='''<main><div id="slides-view" class="view"><nav class="slide-controls" aria-label="Slide navigation"><div class="slide-nav-group"><button id="previous-slide" type="button">←</button><span id="slide-count" aria-live="polite"></span><button id="next-slide" type="button">→</button></div><button id="slide-fullscreen" type="button" class="slide-fullscreen" aria-pressed="false">⛶</button></nav><div class="slide-stage">'''+sections+'</div></div></main><script type="application/json" id="lesson-data">{}</script>'
    c.write(dest/'lecture.html',page(TITLE[1],slides,True,True))
    c.write(dest/'challenge.html',page('Prototype','<main id="course-page" class="guide" hidden>'+challenge()+'</main>'))
    intro=label('WEEK 12 &nbsp; / &nbsp; PYTHON')+'<h1>'+b('15分の練習問題','15-minute practice')+'</h1>'
    intro+=note('全10問。個人で、生成AIなし。最後に採点して答えと解説を確認。提出不要。','10 questions. Work alone without AI. Grade at the end for answers and explanations. No submission.')
    c.write(dest/'practice.html',page('Practice','<main id="course-page" class="practice" hidden>'+intro+workbench()+'</main>',quiz=True))
    c.write(root/'content/weeks/12-review.md',agenda())
    cells=[c.mdcell('# Python · Week 12\n\nまず出力を予想してから実行。 / Predict, then run.')]
    for i,ex in enumerate(EXAMPLES,1):
        cells.extend([c.mdcell(f'## {i} · {ex[2]} / {ex[3]}'), c.codecell(ex[4],result(ex[4])+'\n',i)])
    cells.append(c.mdcell('### Matplotlib + Folium\n\nグラフや地図を表示するには、新しいコードセルで `%pip install matplotlib folium` を一度実行。グラフがなくても文字で結果を確認できます。\n\nFor charts and maps, run `%pip install matplotlib folium` once in a new code cell. Text results also work without it.'))
    for i,(key,(ja,en,weeks,guide,tip,j,e)) in enumerate(demos.EXAMPLES.items(),4):
        cells.append(c.mdcell(f'## {i} · {key}.py · {ja} / {en}\n\nWeeks {weeks}\n\n{guide} / {tip}\n\n{j} / {e}'))
        cell=c.codecell(demos.source(key),demos.output(key),i)
        cell['metadata']={'tags':['interactive'],'example_input':demos.INPUTS[key][0]}
        if key in demos.CHARTS:
            image=(dest/demos.plot_path(key,0)).read_bytes()
            cell['outputs'].append({'output_type':'display_data','data':{'image/png':base64.b64encode(image).decode('ascii')},'metadata':{}})
        cells.append(cell)
    c.notebook(dest/'practice.ipynb',cells)
    c.notebook(dest/'challenge-starter.ipynb',[
        c.mdcell('# 作品名 / Project title\n\n作品のねらいと工夫した点 / My idea and what I added'),
        c.codecell('# まず機能を一つ動かす / Make one feature work\n'),
        c.mdcell('## 試す / Test\n\n1行変えるとどうなる？ 予想してから実行。 / Change one line. Predict, then run.'),
        c.codecell('# 2回目 / Second run\n'),
        c.mdcell('## 試作版 / Prototype\n\nどの行も、自分の言葉で説明できる？ / Can you explain every line?\n\n実行方法 / How to run\n\n次に改善したい点 / What I plan to improve')])
