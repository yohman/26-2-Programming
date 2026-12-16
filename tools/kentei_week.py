"""Week 12 · From reading Python to building a personal project."""
from contextlib import redirect_stdout
from io import StringIO
from html import escape
import json

RELEASE = '2026-12-17T12:00:00+09:00'
VERSION = '20261217-kentei'
PROJECT = '../../final-project.html'
SAMPLES = 'https://programming-sc.com/sample/'
PDF = 'https://programming-sc.com/wp-content/themes/programming_sc_theme/img/sample/pdf/python/sample_python_lv{}.pdf?ver=20251128'
TITLE = ('Python検定と最終プロジェクト', 'Python exams and your final project')
WEATHER = '''def bring(rain, limit):
    return rain >= limit

forecast = [20, 60, 80, 40, 70]
for rain in forecast:
    if bring(rain, 60):
        print(rain)'''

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
PRACTICE = [
    ('スコア','Score','表示される数は？','Which number is printed?',
     'points = 5\nprint(points + 2 * 4)', ['28','13','11','20'],
     '先に 2 × 4 を計算し、5 を加えます。','Multiply 2 by 4 first, then add 5.'),
    ('ASCII','ASCII','このコードが描くのは？','Which pattern does this draw?',
     'for i in range(1, 3):\n    print(">" * i)', ['>\n>>\n>>>','>>\n>','>\n>>','>>'],
     'range(1, 3) の i は 1 と 2。3 は含みません。','range(1, 3) gives 1 and 2. The stop value 3 is excluded.'),
    ('関数と型','Function and type','最後に表示される数を入力してください。','Enter the number this prints.',
     'def double(n):\n    return n * 2\n\nprint(double(int("4")))', None,
     'int("4") で文字列が整数の 4 になります。関数は 4 × 2 を返します。','int("4") turns the string into the integer 4. The function then returns 4 × 2.'),
    ('あと何回？','How many trips?','ループ終了後の trips はいくつ？','What is trips after the loop?',
     'people = 9\ntrips = 0\nwhile people > 0:\n    people -= 3\n    trips += 1\nprint(trips)', None,
     'people が 9 → 6 → 3 → 0 と減る間に trips が 3 回増えます。','people drops from 9 to 6, 3 and 0. Each of the three changes adds one trip.'),
    ('天気データ','Weather data','各行は [最低気温, 最高気温] です。表示されるのは？',
     'Each row is [low, high]. Which output do you get?',
     'days = [[5, 12], [7, 16], [2, 10]]\nfor day in days:\n    if day[1] >= 12:\n        print(day[0])',
     ['12\n16', '7', '5\n7\n2','5\n7'],
     '最高気温が 12 以上なのは最初の2日。表示するのは day[0]、つまりその日の最低気温です。','The first two highs reach 12 or more. The code prints day[0], the low on each of those days.')
]

def result(code):
    out = StringIO()
    with redirect_stdout(out):
        exec(code, {})
    return out.getvalue().rstrip('\n')

def quiz_data():
    rows = []
    for ja,en,pj,pe,code,options,why_j,why_e in PRACTICE:
        answer = result(code)
        if options:
            assert options.count(answer) == 1
        rows.append(dict(title=[ja,en], prompt=[pj,pe], code=code, options=options,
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
    return '<div class="test" data-no-copy data-test><div class="test-bar">'+clock(600)+'<div data-tabs></div></div><div data-paper></div><div data-report hidden></div></div>'

def deck():
    slides=[]
    def add(key,body):
        slides.append((key,body))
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
    add('project',label('02 &nbsp; / &nbsp; FINAL PROJECT &nbsp; · &nbsp; 20%')+'<h2 class="huge">'+b('誰のために、<br><em>何をつくる？</em>','Who’s it for?<br><em>What will you build?</em>')+'</h2>'
        +note('先週の画像認識作品を隣の人に見せて、使い道を一つ考えよう。','Show a classmate last week’s image project. Find one way someone could use it.'))
    add('apps',label('LIVE &nbsp; / &nbsp; '+b('3つとも触ってみよう','Try all three'))+title('あなたなら、どう変える？','What would you change?')+apps()
        +note('データ分析、道具、ゲーム。過去の作品から発展させてもOK。','Investigate data, build a tool or invent a game. You can expand a previous assignment.'))
    add('minimum',label('PYTHON &nbsp; / &nbsp; CORE')+title('一つの機能に、これだけ。','One feature, three ingredients.')
        +rows([('× 2','異なる2つの入力や設定で、結果を見せる。','Show the results for two different inputs or settings.'),
               ('for / while + if','繰り返しの中で、条件に合うものを選ぶ。','Use a loop and a decision that matter to your idea.'),
               ('def → return','引数を受け取り、結果を返す関数を使う。','Use a function that takes a parameter and returns a value.')])
        +note('使う人や調べたい問いを一つ決めよう。文字だけの出力でもOK。','Pick a user or a question. Plain text output is fine.'))
    add('rain',label('DEMO &nbsp; / &nbsp; SAMPLE FORECAST')+title('何％から傘を持つ？','When would you carry an umbrella?')
        +'<div class="rule">'+py(WEATHER)+'<div><div class="settings"><button data-limit="60" aria-pressed="true">60%</button><button data-limit="70" aria-pressed="false">70%</button></div>'
        +'<div class="rain-bars"></div><output class="threshold-output" aria-live="polite"></output>'+note('青い棒が傘を持つ日。数字は降水確率。','Blue bars mark umbrella days. Numbers show the chance of rain.')+'</div></div>')
    add('explain',label('REQUIREMENT 03 &nbsp; / &nbsp; '+b('自分の言葉で2か所','EXPLAIN TWO PASSAGES'))+title('この2か所、説明できる？','Can you explain these two parts?')
        +'<div class="passages">'+''.join('<div>'+py(code)+'<details><summary>'+b(j,e)+'</summary>'+note(a,z)+'</details></div>'
           for code,j,e,a,z in [
              (WEATHER.split('\n\n')[0],'① 60 と 60 を渡すと？','① What does bring(60, 60) return?',
              '60 ≥ 60 なので True。>= を > にすると False に変わる。','60 ≥ 60 gives True. Changing >= to > would give False.'),
              ('for rain in forecast:\n    if bring(rain, 60):\n        print(rain)','② その結果をどこで使う？','② Where does that value go?',
              '予報を1日ずつ調べ、True の日の確率だけを表示する。','The loop checks each day. Only a True result sends the value to print.')
           ])+'</div>'+note('自分の作品のセルやファイルを示し、入力・処理・結果の使い道を説明しよう。','Point to your own cells or files. Trace an input, the steps and how you use the result.'))
    add('rubric',label('FINAL PROJECT &nbsp; / &nbsp; 20 POINTS')+title('完成版で見るところ','How the final project is marked')
        +rows([('06','誰のための作品か。自分で工夫した点は？','Creativity and design. What did you change for your user?'),
               ('07','他の人が動かせる。コードを2か所説明できる。','Working Python. Someone else can run it and you can explain two passages.'),
               ('07','通常・境界・人や資料との照合。修正理由とAI利用時の判断も記録。','Check a normal input, an edge case and a result against a person or source. Log a revision and any AI decisions.')])
        +note('実行済み .ipynb または .py と必要なデータ、README、記録、振り返り（200〜300字）。','Include a run .ipynb or working .py, data, README, work log and reflection (120–180 English words).')
        +link(PROJECT,'提出物・採点基準を開く','Full requirements and rubric'))
    add('dates',label('UNIPA &nbsp; / &nbsp; JST')+title('試作から完成まで','Prototype to final.')
        +rows([('12 / 17','今日の授業で、まず一つ動かす。','Start today. Get one feature working.'),
               ('01 / 07','13:10 までに試作版を提出。ペアで動かして改善。','Submit the prototype by 13:10. Test with a peer and revise.'),
               ('01 / 13','23:59 までに完成版を提出。','Submit the finished project by 23:59.')]))
    add('exam',label('03 &nbsp; / &nbsp; JAN 14 &nbsp; · &nbsp; 20%')+'<div class="exam-grid"><div class="big-num">30<small>min</small></div><div>'
        +title('Python 基礎試験','Python basics exam')+note('全10問・20点。個人で解答。生成AIは使いません。','10 questions, 20 points. Work alone without AI.')
        +note('学期前半の内容が中心。検定形式の選択問題と短い記述問題。','Mostly early course material. Certification-style choices and short written answers.')
        +'<div class="concepts">print &nbsp; + − × &nbsp; str &nbsp; int &nbsp; list<br>if &nbsp; for &nbsp; while &nbsp; def</div></div></div>'
        +note('本試験はUNIPAで配布。解答を .ipynb で保存して授業内に提出。','Get the exam from UNIPA, save your answers as .ipynb and submit in class.'))
    add('practice', '<div class="test-heading">'+label('10 MIN &nbsp; / &nbsp; '+b('練習5問・AIなし・提出不要','5 QUESTIONS · NO AI · NO SUBMISSION'))
        +link('practice.html','練習問題を開く','Open practice test')+'</div>'+workbench())
    add('make',label('04 &nbsp; / &nbsp; PROJECT CHALLENGE')+'<h2 class="huge">'+b('今日、<em>一つ動かす。</em>','Today, <em>make one thing work.</em>')+'</h2>'
        +note('「＿＿な人が、＿＿を入力すると、＿＿がわかる。」','“When someone who needs ___ enters ___, they get ___.”')
        +link('challenge.html','制作の手順・試作版の提出方法','Build and submit your prototype'))
    add('build',label('BUILD &nbsp; / &nbsp; 30 MIN')+title('まず、一番小さな形で。','Build the smallest useful version.')
        +rows([('05 min','誰が何を知りたい？ 入力例と、ほしい結果を書く。','Pick a user. Write down one input and the result they need.'),
               ('20 min','小さなデータで、入力から出力までつなぐ。','Use sample data and get from input to output.'),
               ('05 min','入力を変えてもう一度。結果の違いを残す。','Change the input. Run again and keep both results.')])
        +clock(1800))
    add('pair',label('PAIR TEST &nbsp; / &nbsp; 10 MIN')+title('隣の人に、使ってもらおう。','Let your neighbor try it.')
        +'<div class="quote">'+b('「どこで迷った？」','“Where did you get stuck?”')+'</div>'
        +note('操作は相手に任せて観察。交代して、冬休みに直す点を一つ決める。','Watch without taking over. Switch roles, then choose one change for the break.')+clock(600))
    add('submit',label('NEXT CLASS &nbsp; / &nbsp; JAN 7 · 13:10 JST')+title('試作版をUNIPAへ。','Submit your prototype to UNIPA.')
        +note('1つの機能が動く .ipynb または .py と、必要なファイル。複数なら ZIP で。','Include one working feature in .ipynb or .py and any files it needs. Zip multiple files.')
        +note('誰が使う？ どう動かす？ 次は何を直す？ 短く添えよう。','Add a short note on who it helps, how to run it and what to improve next.')
        +'<div class="end-links">'+link('challenge.html#prototype','試作版のチェック','Prototype checklist')+link(PROJECT,'1月13日の完成版の要項','January 13 final requirements')+'</div>')
    return slides

def apps():
    seats=''.join(f'<i class="{"taken" if c=="x" else "free"}"></i>' for c in 'oxoooxxoooxoxxxxoooxxoxo')
    return f'''<div class="apps"><div class="umbrella">
        <h3>{b("傘、いる？","Umbrella?")}</h3>
        <svg viewBox="0 0 280 170" aria-hidden="true">
        <g class="drops" stroke="white" stroke-width="3" stroke-linecap="round">
        {''.join(f'<path d="M{x} {y}l-5 10"/>' for x in range(18,290,27) for y in range(x%32,148,37))}</g>
        <g class="canopy"><path d="M141 14v121a14 14 0 1 1-28 0" stroke="#122147" fill="none" stroke-width="7" stroke-linecap="round"/>
        <path fill="#ffe477" d="M46 104a95 85 0 0 1 190 0q-24-22-48 0q-47-22-94 0q-24-22-48 0"/>
        <path fill="#ffae31" d="M94 104q3-73 47-85q44 12 47 85q-47-22-94 0"/></g>
        <circle class="sun" cx="140" cy="87" r="53" fill="#ffdd58"/></svg>
        <div class="meter"><output id="chance">70%</output><span id="advice"></span></div>
        <label><span class="sr">{b("降水確率","Rain chance")}</span><input id="rain" type="range" min="0" max="100" step="10" value="70"></label></div>
      <div class="arcade"><h3>{b("ネコ連打","Cat tap")}</h3><button type="button" id="tap-cat" aria-label="Tap the cat"><code>=^.^=</code></button>
      <div class="meter"><output id="taps">00</output><span id="playtime">5.0 s</span></div><small id="cat-caption">{b("ネコをタップして開始","Tap the cat to start")}</small></div>
      <div class="studio"><h3>{b("隣に座れる？","Sit together?")}</h3><div class="seats" aria-hidden="true">{seats}</div>
      <div class="meter" id="group-size">{''.join(f'<button type="button" data-size="{n}" aria-pressed="{str(n==2).lower()}">{n}'+b('人',' seats')+'</button>' for n in (2,3,4))}</div>
      <small id="seat-status" aria-live="polite"></small></div></div>'''

SCHEDULE = [
    ('13:10–13:25','Python検定を知る。例題を3問解く。','Explore Python exams and work through three examples.'),
    ('13:25–13:45','先週の作品をペアで紹介。最終作品の実例・要件と期末試験を確認。','Share last week’s work. Try app ideas and review project and exam expectations.'),
    ('13:45–13:55','10分の練習問題。個人で、生成AIなし。','Take a ten-minute practice test individually without AI.'),
    ('13:55–14:00','自己採点して、間違えた理由を確認。','Check your answers and review mistakes.'),
    ('14:00–14:30','最終作品の試作。機能を一つ動かす。','Build one feature of your own final project.'),
    ('14:30–14:40','ペアで試し、改善点を一つ決める。','Swap with a classmate and choose one improvement.'),
    ('14:40–14:50','修正し、試作版の提出方法を確認。','Revise and check what to submit for the prototype.'),
]
SPEC=dict(title=TITLE[1], title_ja=TITLE[0], date='2026-12-17', slides=deck())

def agenda():
    text='''---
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
overview: Try certification-style Python questions, grade your answers and build the first working feature of your project.
overview_ja: 検定形式の問題を体験し、自己採点。最終プロジェクトの制作を始め、機能を一つ動かす。
notebook_title: 10-minute practice test
notebook_title_ja: 10分の練習問題
challenge_title: Project challenge
challenge_title_ja: 最終作品チャレンジ
homework_title: Submit your prototype
homework_title_ja: 試作版の提出
homework_due: 2027-01-07T13:10:00+09:00
---
## Lecture Flow
'''
    for col,head in [(2,'EN: | Time | In class |'),(1,'JP: | 時間 | 今日の流れ |')]:
        text+=head+'\n| --- | --- |\n'+''.join(f'| {r[0]} | {r[col]} |\n' for r in SCHEDULE)
    return text+'''## In-Class Notebook
EN: [Start the 10-minute practice test](weeks/week-12/practice.html) · Five questions, one per level. Work alone without AI. Select Grade for your score, answers and explanations. No submission.
JP: [10分の練習問題を開く](weeks/week-12/practice.html)　各レベル1問、全5問。生成AIを使わず一人で解こう。「採点する」で点数と解説を確認。提出不要。
## In-Class Challenge
EN: Build one feature for someone who could use it. Try two inputs, let a classmate use it, then choose one change.
JP: 使う人を決め、最終作品の機能を一つ動かす。入力を変えて2回試し、隣の人に使ってもらって改善点を一つ決めよう。
## Take-Home Assignment
EN: Submit a working prototype to UNIPA by the start of the next class. Include a .py or .ipynb, required files and a note about the user, how to run it and what you plan to improve. The finished project is due January 13 at 23:59 JST.
JP: 次回の授業開始までに試作版をUNIPAへ。機能が一つ動く .py または .ipynb と必要なファイルに、使う人・実行方法・次に直す点を短く添える。完成版は1月13日23:59まで。
## Resources
- [Week 12 Lecture — Python exams and your final project](weeks/week-12/lecture.html) {lecture}
- [制作の手順と実例 / Build guide and examples](weeks/week-12/challenge.html) {challenge}
- [試作版のチェック / Prototype checklist](weeks/week-12/challenge.html#prototype) {homework}
- [Final Project Requirements](content/final-project.md) {support}
'''

def challenge():
    return (label('WEEK 12 &nbsp; / &nbsp; PROJECT CHALLENGE')
        +'<h1>'+b('試作版で、一つ動かそう。','Build one working feature.')+'</h1>'
        +note('誰のための何をつくる？ これまでの課題を発展させても、新しく始めてもOK。','Pick a user and a purpose. Build on a past assignment or start fresh.')
        +'<div class="end-links">'+link('lecture.html?slide=8','動く作例を試す','Try the live examples')+link(PROJECT,'最終作品の要項','Final project guide')+'</div>'
        +title('今日の30分','Your first 30 minutes')
        +rows([('05 min','「誰が、何を入力して、何がわかる？」を1行で書こう。','Write one line about the user, input and useful result.'),
               ('20 min','小さなデータで動かそう。たとえば、降水確率から傘が必要な日を選ぶ。','Start with a small dataset. For example, choose umbrella days from a forecast.'),
               ('05 min','入力や設定を変えてもう一度。予想と合っている？','Change the input or setting. Does the result match your prediction?')])
        +'<details><summary>'+b('例を見る　傘を持つ日を選ぶ','See an example · Umbrella days')+'</summary>'+py(WEATHER)
        +'<pre class="out" data-no-copy>'+result(WEATHER)+'</pre>'+note('これはサンプルデータです。60 を 70 に変えると、何が消える？','These are sample data. Change 60 to 70. Which result disappears?')+'</details>'
        +'<div class="end-links">'+link('../../viewer.html?file=weeks%2Fweek-12%2Fpractice.ipynb','実行例を見る','View worked examples')+link('../../viewer.html?file=weeks%2Fweek-12%2Fchallenge-starter.ipynb','任意のひな形を開く','Optional project notebook')+'</div>'
        +title('ペアで10分','Ten minutes in pairs')
        +note('操作は相手に任せる。迷ったところを聞いて交代。次に直す点を一つ記録しよう。','Give your classmate the controls. Ask what was confusing, swap roles, and note one change.')
        +'<section id="prototype">'+label('UNIPA &nbsp; / &nbsp; 01.07 &nbsp; 13:10 JST')+title('次回の授業開始までに試作版を提出','Submit the prototype by the next class')
        +note('機能が一つ動く .ipynb または .py と必要なデータ。複数なら ZIP にまとめてUNIPAへ。','Upload a working .ipynb or .py and any necessary data to UNIPA. Zip multiple files.')
        +note('使う人・実行方法・次に直す点を、Markdownやコメントなどで短く説明。','Add a short note on the user, how to run it and the next improvement in Markdown or comments.')+'</section>'
        +title('完成版は1月13日 23:59','Final version · January 13, 23:59 JST')
        +note('ループ、条件分岐、引数と戻り値のある関数を使う。コード2か所の説明、3つの確認、修正記録、README、振り返りも忘れずに。','Use a loop, condition and a function with a parameter and return value. Explain two passages and include three checks, a revision log, README and reflection.')
        +link(PROJECT,'完成版の要件・配点','Final requirements and rubric'))

def build(root,c):
    dest=root/'weeks/week-12'
    def page(name,content,deck=False,quiz=False):
        head=c.page_head('Week 12 · '+name,'course-decks.css' if deck else 'course-pages.css',
                         'course-decks.js' if deck else 'course-page.js',VERSION)
        if deck:
            head+='<link rel="stylesheet" href="../../assets/slide-annotations.css"><script src="../../assets/slide-annotations.js" defer></script><script src="../../assets/slide-swipe.js" defer></script>'
        head+=f'<link rel="stylesheet" href="kentei.css?v={VERSION}">'
        if quiz:
            head+=f'<link rel="stylesheet" href="quiz.css?v={VERSION}"><script src="quiz.js?v={VERSION}" defer></script>'
        if deck:
            head+=f'<script src="kentei.js?v={VERSION}" defer></script>'
        cls='lecture-page course-deck' if deck else 'work-page'
        return head+f'''</head><body class="kentei {cls}" data-week="12" data-release="{RELEASE}">
<header class="lecture-header"><a id="lecture-return" class="return-link" href="../../agenda.html?open=12#week-12">← {b('授業予定','Agenda')}</a><span class="lecture-mark">PRG / 26–2</span><button id="language-toggle" class="language-toggle" type="button">EN</button></header>'''+content+(quiz_data() if quiz else '')+'</body></html>\n'
    sections='\n'.join(f'<section class="slide ks k-{key}" data-slide data-slide-number="{i}" data-ink-id="w12-{key}" hidden>{body}</section>' for i,(key,body) in enumerate(SPEC['slides'],1))
    slides='''<main><div id="slides-view" class="view"><nav class="slide-controls" aria-label="Slide navigation"><div class="slide-nav-group"><button id="previous-slide" type="button">←</button><span id="slide-count" aria-live="polite"></span><button id="next-slide" type="button">→</button></div><button id="slide-fullscreen" type="button" class="slide-fullscreen" aria-pressed="false">⛶</button></nav><div class="slide-stage">'''+sections+'</div></div></main><script type="application/json" id="lesson-data">{}</script>'
    c.write(dest/'lecture.html',page(TITLE[1],slides,True,True))
    c.write(dest/'challenge.html',page('Prototype','<main id="course-page" class="guide" hidden>'+challenge()+'</main>'))
    intro=label('WEEK 12 &nbsp; / &nbsp; PYTHON')+'<h1>'+b('10分の練習問題','Ten-minute practice')+'</h1>'
    intro+=note('全5問。個人で、生成AIなし。最後に採点して答えと解説を確認。提出不要。','Five questions. Work alone without AI. Grade at the end for answers and explanations. No submission.')
    c.write(dest/'practice.html',page('Practice','<main id="course-page" class="practice" hidden>'+intro+workbench()+'</main>',quiz=True))
    c.write(root/'content/weeks/12-review.md',agenda())
    cells=[c.mdcell('# Python · Week 12\n\nまず出力を予想してから実行。 / Predict, then run.')]
    for i,ex in enumerate(EXAMPLES,1):
        cells.extend([c.mdcell(f'## {i} · {ex[2]} / {ex[3]}'), c.codecell(ex[4],result(ex[4])+'\n',i)])
    cells.extend([c.mdcell('## 4 · 傘が必要な日 / Umbrella days\n\n60 → 70 でどう変わる？ / Change 60 to 70.'),c.codecell(WEATHER,result(WEATHER)+'\n',4)])
    c.notebook(dest/'practice.ipynb',cells)
    c.notebook(dest/'challenge-starter.ipynb',[
        c.mdcell('# 作品名 / Project title\n\n誰が使う？ / Who will use it?\n\n入力 → 結果 / Input → result'),
        c.codecell('# まず機能を一つ動かす / Make one feature work\n'),
        c.mdcell('## 試す / Test\n\n別の入力・設定でどう変わる？ / Change the input or setting.'),
        c.codecell('# 2回目 / Second run\n'),
        c.mdcell('## 試作版 / Prototype\n\n実行方法 / How to run\n\n次に直す点 / What to improve')])
