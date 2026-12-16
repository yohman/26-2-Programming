"""Build Weeks 07–14 HTML lessons, aligned notebooks, challenge pages and panels.

Only trusted course examples are executed. Original archive notebooks/PDFs are kept.
Rebuild: admin/.venv/bin/python tools/build-course-flow.py
"""
from pathlib import Path
import contextlib, html, io, json, re, shutil, zipfile, sys
import weather_hackathon
import bicycle_week
import function_week
import ascii_week
import vision_week
from urllib.parse import urljoin, urlencode

ROOT = Path(__file__).resolve().parents[1]
VERSION = '20261107-menu'
MENU = [
    ('Onigiri',150,3,'food'),('Sandwich',320,5,'food'),('Curry',550,12,'food'),
    ('Udon',450,10,'food'),('Bento',650,8,'food'),('Salad',280,4,'food'),
    ('Water',100,2,'drink'),('Tea',130,2,'drink'),('Coffee',180,5,'drink'),
    ('Juice',160,2,'drink'),('Soup',220,4,'food'),('Bread',190,3,'food'),
    ('Pasta',700,15,'food'),('Ramen',800,18,'food'),('Fruit',250,3,'food'),
    ('Yogurt',170,2,'food'),('Rice bowl',600,10,'food'),('Toast',300,7,'food'),
    ('Cookie',120,2,'snack'),('Ice cream',230,3,'snack'),('Chocolate',140,2,'snack'),
    ('Bookshop browse',0,20,'activity'),('Park walk',0,30,'activity'),('Arcade round',200,10,'activity')]
MENU_DICTS=[dict(name=n,price=p,minutes=m,category=c) for n,p,m,c in MENU]
SMALL=MENU_DICTS[:4]
SMALL_CODE='''menu = [
    {"name": "Onigiri", "price": 150, "minutes": 3},
    {"name": "Sandwich", "price": 320, "minutes": 5},
    {"name": "Curry", "price": 550, "minutes": 12},
    {"name": "Udon", "price": 450, "minutes": 10}
]'''
AFFORD='''def affordable(items, budget):
    chosen = []
    for item in items:
        if item["price"] <= budget:
            chosen.append(item["name"])
    return chosen'''
REMAIN='''def remaining(budget, price):
    balance = budget - price
    return balance'''
BOXES=[dict(x=40,y=30,w=80,h=90),dict(x=180,y=50,w=60,h=70),dict(x=320,y=25,w=100,h=110)]
def bi(ja,en): return f'<span class="ja">{ja}</span><span class="en">{en}</span>'
def p(ja,en,cls=''): return f'<p class="{cls}">{bi(ja,en)}</p>'
def list_html(items): return '<ul>'+''.join('<li>'+bi(*i)+'</li>' for i in items)+'</ul>'
def links(items,week=None,return_page='challenge.html',*,arrows=True):
    rendered=[]
    for u,j,e in items:
        if week is not None and re.search(r'\.(ipynb|csv|json)$',u):
            file=urljoin(f'weeks/week-{week:02}/',u)
            preview='../../viewer.html?'+urlencode(dict(file=file,title=j+' / '+e,**{'return':f'weeks/week-{week:02}/'+return_page}))
            rendered.append('<div class="lesson-file"><span>'+bi(j,e)+'</span><a href="'+html.escape(preview,quote=True)+'">'+bi('プレビュー','Preview')+'</a><a href="'+html.escape(u,quote=True)+'" download>'+bi('ダウンロード','Download')+'</a></div>')
        else:
            rendered.append(f'<a href="{u}"'+(' download' if re.search(r'\.(ipynb|csv|py|zip|onnx)$',u) else '')+f'>{bi(j,e)}'+(' ↗' if arrows else '')+'</a>')
    return '<div class="lesson-links">'+''.join(rendered)+'</div>'

def slide(title,ja,en='',layout='plain',code=None,**kwargs):
    return dict(title=title,ja=ja,en=en or ja,layout=layout,code=code,**kwargs)
def C(title,ja,en,code,**kw): return slide(title,ja,en,'code',code,**kw)
def Q(title,ja,en,answer):return slide(title,ja,en,'question',answer=answer)
def H(title,ja,en,**kw):return slide(title,ja,en,'hero',**kw)
def CH(ja,en):return slide('30 MIN / CHALLENGE',ja,en,'challenge')
W={}

W[7]=weather_hackathon.SPEC

W[8]=bicycle_week.SPEC

W[9]=function_week.SPEC

W[10]=ascii_week.SPEC

W[11]=vision_week.SPEC

# Keep both versions of the Week 12 agenda on the same clock.
WEEK12_SCHEDULE = [
    ('13:10–13:20', '先週の画像認識作品をペアで見せ合い、希望者がクラスで紹介する。', 'Week 11 image recognition show-and-tell. Share in pairs, then a few volunteers present to the class.'),
    ('13:20–13:25', '20秒のクリックゲームに挑戦。', 'Play the 20-second click game.'),
    ('13:25–13:35', '得点と残り時間がどう変わるか、変数と関数を追う。', 'Trace how the functions change the score and time left.'),
    ('13:35–13:50', 'クリックとタイマーで関数が動く仕組みを試す。', 'Try out click events and the timer in Tkinter.'),
    ('13:50–14:20', 'ゲームのルールを一つ変えて、結果を比べる。', 'Change one game rule and compare the results.'),
    ('14:20–14:40', '最終作品の機能を一つ動かす。', 'Get one feature of your final project working.'),
    ('14:40–14:50', '冬休みに取り組むことを決める。', 'Plan what to work on over winter break.'),
]

def week12_flow():
    return tuple(
        header + '\n| --- | --- |\n' + '\n'.join(f'| {row[0]} | {row[col]} |' for row in WEEK12_SCHEDULE)
        for col, header in [(1, '| 時間 | 今日の流れ |'), (2, '| Time | In class |')]
    )

W[12]=dict(title='One click, one function',title_ja='クリック一回、関数一回',date='2026-12-17',due=None,
 deck_version='20261216-showcase',
 aim=('先週の画像認識作品を見せ合ったあと、クリックで関数が呼び出され、ゲームの得点が変わる仕組みを探る。','Share last week’s image recognition projects, then trace how a click calls a function and changes the score.'),
 flow=week12_flow(),
 brief=('小さなクリックゲームを一つのルールだけ変え、変更前後を確認する。その経験を使い、最終作品の中心となる機能を一つ動かす。','Change one rule in a small click game and test before/after. Then make one core feature of your own final project work.'),
 requirements=[('入力→関数→状態→表示を、ゲームの一手で説明する。','Explain input → function → state → display for one game action.'),('一つのルールを変え、通常と境界の結果を確認する。','Change one rule and check normal/boundary behavior.'),('自分の最終作品の動く機能一つと、次に直すことを保存する。','Save one working feature of your project and the next repair needed.')],
 homework=('最終作品の機能を一つ動かす。普段の入力と普段とは違う入力で試し、次に直すことをメモしておく。提出は1月13日の完成版のみ。','Get one feature of your final project working. Test it with a typical input and an unusual one, and note what to improve next. Submit only the finished project on January 13.'),
 slides=[
 slide('何が見えた？',
       '先週のNotebookを開いて、隣の人に元の画像と結果を見せよう。<br>予想と違ったところは？',
       'Open last week’s notebook. Show a partner your original image and your result.<br>What surprised you?',
       'showcase', kicker=bi('第11回の画像認識作品を紹介 · 10分','WEEK 11 · IMAGE RECOGNITION · 10 MIN'),
       extra='<details class="photo-reveal"><summary>'
             '<span class="photo-pair">'
             '<img src="../week-11/reitaku.jpg" width="1200" height="800" alt="">'
             '<img src="../week-11/remix-cat.jpg" width="1200" height="800" alt="">'
             '</span>'
             '<span class="photo-action">'+bi('授業の例 · 写真をクリックして結果を見る','Class example · Click the photo to see the result')+'</span>'
             '<span class="photo-action">'+bi('検出した顔をネコに置き換えた · 元の写真を見る','Detected faces become cats · Show the original')+'</span>'
             '</summary></details>'),
 slide('今度は、クリックで何が変わる？','Start を押そう。20秒間で的を何回クリックできる？','Press Start. How many times can you hit the target in 20 seconds?','interactive',demo='game'),
 C('ゲームにも、同じ変数','得点、残り時間、動作中か。文字や画像の前に、数値の変化を確かめる。','Score, time left and running state. Check the numbers before adding visuals.', 'score = 0\nseconds_left = 3\nwhile seconds_left > 0:\n    seconds_left -= 1\n    print(seconds_left)\nprint("Finished")'),
 C('クリック一回で、関数一回','hitは状態を受け取り、次の得点を返す。0秒なら増えない。','hit receives state and returns the next score; no points at zero seconds.', 'def hit(score, seconds_left):\n    if seconds_left > 0:\n        return score + 1\n    return score\n\nprint(hit(0, 3))\nprint(hit(1, 0))'),
 slide('command=hit と hit()','command=hitは「押されたら呼ぶ関数」を渡す。command=hit()は今呼んでしまう。配布GUIは引数なしのon_hitを使う。global scoreは外側の得点を書き換える宣言。中心のhitは値を返すだけ。','command=hit supplies a callback; command=hit() calls it immediately. The GUI uses the no-argument on_hit wrapper. global score lets that wrapper update module-level state; the core hit function only returns a value.','comparison'),
 slide('while Trueで画面を止めない','GUIには入力を待つイベントループがある。root.after(1000, tick)で、1秒後にtickを呼ぶよう予約する。','A GUI already has an event loop. root.after(1000, tick) schedules tick for one second later.','code',code='def tick():\n    global seconds_left\n    seconds_left -= 1\n    if seconds_left > 0:\n        root.after(1000, tick)',run=False),
 C('ループは、モデルの確認にも使える','画面を開かず、時間が0で得点が止まるか確かめる。','Verify the score stops at zero without opening a window.', 'score = 0\nfor seconds in [2, 1, 0]:\n    score = hit(score, seconds)\n    print(seconds, score)\nassert hit(5, 0) == 5'),
 slide('.pyでゲームを起動','click_game.pyを保存してTerminalから実行。macOSはpython3 click_game.py、Windowsはpy click_game.py。Notebookに入力・結果・変更点を残す。','Run click_game.py in a terminal: python3 on macOS, py on Windows. Keep inputs, results and changes in your notebook.','terminal',extra=p('Tkinterがない環境ではブラウザ版＋配布の画面なしPythonモデルで、同じルールを確認できる。','Without Tkinter, use the browser simulation and supplied headless Python model to test the same rules.')),
 Q('連打で、タイマーも速くなる？','クリック関数から毎回tickを呼んだら、どうなる？','What happens if every click starts another timer?',('複数のタイマーが重なり得る。タイマーはStartから一つだけ始め、再開時は前の予約を取り消す。','Multiple timers can overlap. Start one timer and cancel the old scheduled callback on restart.')),
 CH('得点・時間・的の大きさから一つだけ変える。変える前に予想し、結果を試す。','Change only scoring, duration or target size. Predict, then test.'),
 slide('作品の中心を、一つ動かす','ゲーム以外でもOK。データを読む、候補を返す、画像へ枠を描く。その一つが動く証拠を保存する。','Any project route is welcome: load data, return options or draw boxes. Save evidence of one working feature.','pair'),
 slide('冬休みの前に','今動くことと次に直すことをメモする。1月7日はクラスメイトに試してもらう。提出は完成版のみ。','Note what works and what to fix. A classmate will try it on January 7. Submit only the finished project.','exit')])

W[13]=dict(title='Let someone else run it',title_ja='自分が操作しなくても、動く？',date='2027-01-07',due='2027-01-13',
 aim=('最終作品を他の人に試してもらい、実行・説明・確認の穴を一つずつ直す。','Have a peer run the final project and repair gaps in running, explanation and verification.'),
 flow=('0–10：再起動して実行、10–25：最終作品の提出確認、25–40：ゲーム／UIの任意ミニ講義、40–70：ペアテスト・修正、70–90：仕上げ、90–100：提出物を確認。','0–10 fresh run; 10–25 submission check; 25–40 optional game/UI mini-lecture; 40–70 peer test/repair; 70–90 finish; 90–100 package check.'),
 brief=('最終作品を完成させる。相手に実行方法だけを渡し、動かせたか・結果を理解できたかを記録して一か所改善する。','Finish the project. Give a peer only the run instructions, record whether it runs and makes sense, and improve one issue.'),
 requirements=[('カーネルを再起動→全セル実行、または.pyを新しく起動する。','Restart/run all cells, or launch the script in a fresh process.'),('相手のテストを観察し、一つ直すか残る理由を書く。','Observe a peer test and repair one issue or explain why it remains.'),('必要ファイル、出典、三つの確認、修正記録、振り返りをそろえる。','Include needed files, sources, three checks, revision evidence and reflection.')],
 homework=('最終プロジェクト（独立した20%）を1月13日23:59 JSTまでにUNIPAへファイル提出。実行済み.ipynbまたは動く.py、必要データ、README、三つの確認、修正・ピアテスト記録、振り返り。GitHubリンクだけで代用しない。','Submit the separate 20% final project as files to UNIPA by January 13, 23:59 JST: executed .ipynb or runnable .py, needed data, README, three checks, revision/peer-test record and reflection. A GitHub link alone is insufficient.'),
 slides=[
 H('そのファイル、足りてる？','あなたの画面では動く。相手の手元では？','It runs on your screen. What about someone else’s?'),
 slide('まず、まっさらな状態で','NotebookはRestart Kernel→Run All。.pyはTerminalから新しく実行する。順番が違うと動かないCellを直す。','Restart Kernel → Run All, or launch a new script process. Repair cells relying on hidden execution order.','terminal'),
 slide('提出物は、小さくそろえる','動くコード、必要データ、短いREADME、三つの確認、修正と振り返り。GUIや大量のグラフは必須ではない。','Runnable code, data, short README, three checks, revision and reflection. A GUI or many charts are not required.','plain',extra=links([('../../final-project.html','最終プロジェクト要項','Final project requirements')])),
 slide('同じ関数が、別の入口で動く','Notebook、Terminal、ボタン。入力の入口が変わっても、中心の関数は共通にできる。','Notebook, terminal or button: different entry points can share the same core function.','path',extra='<div class="process-line"><span>Notebook / input() / button</span><b>→</b><span>function</span><b>→</b><span>result</span></div>'),
 C('ゲームの当たり判定','弾の点が的の長方形の内側ならTrue。境界も含めるか、仕様を決めて確認する。','A point inside a target rectangle is a hit. Decide and check whether edges count.', 'def inside(x, y, left, top, width, height):\n    return left <= x <= left + width and top <= y <= top + height\n\nprint(inside(20, 20, 10, 10, 30, 30))\nprint(inside(9, 20, 10, 10, 30, 30))\nassert inside(10, 10, 10, 10, 30, 30)'),
 slide('発展：シューティング','既存のシューティングを整理した版を配布。クリックゲームが動いた人向け。角度・弾・当たり判定は追加機能。新しい完成条件にしない。','An updated version of the existing shooter is optional after the click game. Angles, projectiles and collision are extensions, not new completion requirements.','game',extra=links([('../week-12/click_game.py','基本のクリックゲーム','Basic click game'),('stretch-shooter.py','発展シューティング','Optional shooter')])),
 slide('相手は、READMEだけで始める','作った人はキーボードを触らない。止まった所、分からない言葉、想定外の入力をメモする。','The author does not take the keyboard. Note where the tester stops, unclear wording and unexpected input.','pair'),
 Q('コードを増やす前に','結果は正しいが、どの単位か分からない。関数を増やすべき？','The result is correct but its units are unclear. Does it need another function?',('まずラベルと説明を直し、読み手に確認する。','Fix the label and explanation, then check with the reader.')),
 C('説明できる、小さな証拠','手計算できる例を残す。assertの成功だけでなく、期待値の理由を説明する。','Keep a hand-checkable case; explain the expected value, not only the passing assertion.', 'assert remaining(1000, 470) == 530\nassert remaining(470, 470) == 0\nassert remaining(100, 470) == -370\nprint("Normal, boundary and over-budget checks passed")'),
 CH('30分で、相手が見つけた問題を一つ改善する。変更前・変更後・確認結果を残す。','Use 30 minutes to improve one peer-found issue. Keep before, after and verification.'),
 slide('最終提出：1月13日（水）23:59','UNIPAへファイル提出。作品をクラスギャラリーで読めるよう、出力と説明を保存する。','Submit files to UNIPA. Save outputs and explanations for the class gallery.','deadline'),
 slide('次回は、一人で確かめる','最終作品とは別の20%チャレンジ。練習済みの形式で、読む・直す・確かめる・説明する。','Next week is a separate 20% individual challenge: read, modify, verify and explain in the practiced format.','exit')])

W[14]=dict(title='Python basics exam',title_ja='Python 基礎試験',date='2027-01-14',due=None,
 aim=('print、計算、変数と型、if、for、while、関数、リスト。生成AIを使わず、一人で取り組む。','Work individually without AI on print, arithmetic, variables and types, if, for, while, functions and lists.'),
 flow=('解答フォームの使い方を確認し、レベル1〜5の全10問に個人で解答する。最後の10分で見直して提出。','Check the form, then answer ten questions individually across Levels 1–5. Keep the last 10 minutes for review and submission.'),
 brief=('練習版は各レベル2問です。最後に「採点する」を押すと点数と解説が表示されます。本試験のフォームは授業中にUNIPAで配布します。','Practice two questions per level. Select Grade my answers at the end to see your score and explanations. The exam form will be distributed in class through UNIPA.'),
 requirements=[('表示される値を予想し、変数の型を選ぶ。','Predict output and identify variable types.'),('if、for、while の動きを追い、関数を定義する。','Trace conditions and loops and define a function.'),('リストの並べ替えや2次元リストを使ったコードを読み、出力を予想する。','Predict the output of code that sorts or indexes nested lists.')],
 homework=('本試験のフォームに氏名を入力し、解答を .ipynb で保存して授業中にUNIPAへ提出。最終作品とは別の20%です。','Enter your name on the exam form, save your answers as an .ipynb file and upload it to UNIPA in class. This exam is worth 20%, separate from your project.'),
 slides=[
 H('Python 基礎試験','全10問、20点。生成AIを使わず、一人で解答しよう。','10 questions, 20 points. Work individually without AI.'),
 slide('最終作品とは別の試験','print、計算、変数と型、if、for、while、関数、リスト。最終作品と基礎試験はそれぞれ成績の20%。','Print, arithmetic, variables and types, if, for, while, functions and lists. The project and exam each count for 20%.','statement'),
 slide('まずは練習版で確認','練習版では、最後に「採点する」を押すと点数と解説が表示されます。間違えた問題を直してもう一度試そう。','Select Grade my answers at the end of practice. Read the feedback, revise your answers and try again.','plain',extra=links([('exam.html','練習版を開く','Open practice form')],arrows=False)),
 slide('使えるもの','自分の授業ノート・授業教材・Python公式ドキュメント・通常の構文補完は可。生成AIと他者との相談は本番の個人チャレンジでは使わない。事前練習も同じ条件。','Course notes/materials, official Python docs and ordinary syntax completion are allowed. No generative AI or collaboration in the individual challenge; practice under the same rules.','plain'),
 Q('形式練習：出力を予想','prices = [150, 320, 550] を <= 320 で選ぶと？','Which values from [150, 320, 550] satisfy <= 320?',('150と320。境界を含む。','150 and 320; the boundary is included.')),
 C('形式練習：修正を確かめる','本番の解答ではない。予算と同じ値を含める、いつもの境界確認。','This is practice, not an exam answer. Check an exactly affordable value.', 'def keep_prices(prices, budget):\n    kept = []\n    for price in prices:\n        if price <= budget:\n            kept.append(price)\n    return kept\n\nprint(keep_prices([150, 320, 550], 320))'),
 slide('5レベル、合計20点','各レベル2問、4点。出力と計算から始め、条件・ループ、型・関数、リスト操作、2次元リストへ。','Two questions per level, four points each level. Start with output and arithmetic, then work up to loops, functions and nested lists.','comparison'),
 slide('見直しの時間を残す','番号を押すとその問題に戻れる。最後の10分は未解答の確認とファイルの提出に使おう。','Select a question number to revisit it. Use the last 10 minutes to check unanswered questions and submit your file.','path'),
 slide('本試験を始めよう','UNIPAから本試験のHTMLファイルをダウンロードし、ブラウザで開く。「本試験」の表示を確認しよう。','Download the exam HTML file from UNIPA. Open it in a browser and check that it says Final exam.','challenge'),
 slide('保存して、UNIPAへ','氏名を入力し「解答を保存」を押す。保存した .ipynb をUNIPAに提出してから、タブを閉じよう。','Enter your name and save your answers. Upload the .ipynb to UNIPA before closing the tab.','exit')])

CLICK_MODEL='''"""Game rules without a window; usable on any Python installation."""
def hit(score, seconds_left):
    if seconds_left > 0:
        return score + 1
    return score


def tick_state(seconds_left):
    return max(0, seconds_left - 1)
'''
CLICK_GAME='''"""Click the target. Run with python3 click_game.py or py click_game.py."""
import random
import tkinter as tk
from click_model import hit, tick_state

DURATION = 20
score = 0
seconds_left = 0
timer = None


def refresh():
    status.config(text=f"Score: {score}   Time: {seconds_left}")


def move_target():
    target.place(x=random.randint(30, 380), y=random.randint(90, 260))


def on_hit():
    global score
    if seconds_left <= 0:
        return
    score = hit(score, seconds_left)
    refresh()
    move_target()


def tick():
    global seconds_left, timer
    seconds_left = tick_state(seconds_left)
    refresh()
    if seconds_left > 0:
        timer = root.after(1000, tick)
    else:
        timer = None
        target.place_forget()


def start():
    global score, seconds_left, timer
    if timer is not None:
        root.after_cancel(timer)
    score = 0
    seconds_left = DURATION
    refresh()
    move_target()
    timer = root.after(1000, tick)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("One click, one function")
    root.geometry("500x360")
    status = tk.Label(root, text="Press Start", font=("Arial", 18))
    status.pack(pady=12)
    target = tk.Button(root, text="●", font=("Arial", 20), command=on_hit)
    tk.Button(root, text="Start / Restart", command=start).pack(side="bottom", pady=15)
    root.mainloop()
'''

EN_TITLES={

8:['“Can I use this?”','Whose budget?','Give the subtraction a name','Values in, result out','Explain an empty result','Two useful checks','Check it by hand','Alternative: bicycle theft','Counting uses the same for','30 MIN / CHALLENGE','Watch the tester','Show one repair'],
9:['Three people, three budgets','The process you already know','def does not call the function','Pass the arguments','Slow down one call','print and return','What is stored in result?','A for inside a function','Count the work in one call','A for that calls a function','Trace the loop and function','How many comparisons?','Returning too early','An empty input still returns','A new local list each call','30 MIN / CHALLENGE','Explain three lines','Next: outside the cell'],
12:['What did it see?','What changes when you click now?','Games have ordinary variables','One click calls one function','command=hit versus hit()','Do not freeze the event loop','Check rules without a window','Launch the game as a script','What if clicks start timers?','30 MIN / CHALLENGE','One working project feature','Before the winter break'],
13:['Are all the files there?','Start with a fresh run','A small complete submission','One function, several entry points','Check a hit','Optional: the shooter','The tester uses only the README','What needs changing?','A small check you can explain','30 MIN / CHALLENGE','Final submission: January 13','Next week: individual understanding'],
14:['Python basics exam','Separate from the final project','Try the form first','Permitted resources','Practice: predict the output','Practice: verify a repair','Five levels, 20 points','Use the time well','Begin the actual challenge','Save and submit']}

def write(path,text):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(text,encoding='utf-8')
def mdcell(text):return dict(cell_type='markdown',source=text,metadata={})
def codecell(code,output=None,count=None):
    return dict(cell_type='code',source=code,metadata={},execution_count=count,
                outputs=[] if output is None else [dict(output_type='stream',name='stdout',text=output)])
def notebook(path,cells):
    write(path,json.dumps(dict(nbformat=4,nbformat_minor=4,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'}},cells=cells),ensure_ascii=False,indent=1)+'\n')

def code_html(source,output=None,language='python'):
    button='<button type="button" data-run aria-expanded="false">▶ '+bi('実行結果','Run / output')+'</button>' if output else ''
    return '<div class="lesson-code"><div class="code-toolbar"><span>'+language.title()+'</span>'+button+'</div><pre data-language="'+language+'"><code>'+html.escape(source)+'</code></pre></div>'+('' if not output else '<pre class="lesson-output" hidden aria-live="polite">'+html.escape(output)+'</pre>')

def page_head(title,css,js,version=VERSION):
    copy_query = f'?v={version}'
    return f'''<!doctype html><html lang="ja" data-language="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&amp;family=Manrope:wght@400;500;600;700;800&amp;display=swap" rel="stylesheet"><link rel="icon" href="../../favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="../week-02/lecture.css?v={version}"><link rel="stylesheet" href="../../assets/{css}?v={version}"><link rel="stylesheet" href="../../assets/copy-blocks.css{copy_query}"><script src="../../assets/course-models.js?v={version}" defer></script><script src="../../assets/{js}?v={version}" defer></script><script src="../../assets/copy-blocks.js{copy_query}" defer></script>'''

def demo_html(kind):
    if kind=='menu-budget':return '<div data-demo="budget"><label>'+bi('予算 / 円','Budget / yen')+' <input data-budget type="number" min="0" max="10000" value="500"></label><button data-demo-run type="button">▶ '+bi('実行','Run')+'</button><pre data-demo-code data-language="python"><code></code></pre><pre data-demo-output aria-live="polite"></pre></div>'
    if kind=='budget':return '<div data-demo="budget"><label>'+bi('予算 / 円','Budget / yen')+' <input data-budget type="number" min="0" max="10000" value="500"></label><label>'+bi('時間 / 分','Time / minutes')+' <input data-minutes type="number" min="0" max="120" value="10"></label><button data-demo-run type="button">▶ '+bi('実行','Run')+'</button><pre data-demo-code data-language="python"><code></code></pre><pre data-demo-output aria-live="polite"></pre></div>'
    if kind=='vending':return '<div data-demo="vending"><div class="coin-slot"><output data-paid>¥0 / ¥150</output>'+''.join(f'<button type="button" data-coin="{c}">¥{c}</button>' for c in [10,50,100])+'<button type="button" data-reset aria-label="Reset">↶</button></div><pre data-demo-code data-language="python"><code></code></pre><pre data-demo-output aria-live="polite"></pre></div>'
    if kind=='call':return '<div data-demo="call"><div class="argument-inputs"><label>budget <input data-call-budget type="number" value="1000"></label><label>price <input data-call-price type="number" value="470"></label></div><div class="call-path"><span data-frame="argument">arguments</span><b>→</b><span data-frame="local">local variables</span><b>→</b><span data-frame="return">return</span><b>→</b><span data-frame="caller">caller</span></div><pre data-demo-code data-language="python"><code></code></pre><button type="button" data-step>'+bi('一段ずつ追う','Step through')+' →</button><button type="button" data-reset aria-label="Reset">↶</button><pre data-demo-output aria-live="polite"></pre></div>'
    if kind=='boxes':return '<div data-demo="boxes"><label>x <input data-box-x type="range" min="0" max="400" value="40"></label><label>'+bi('最小面積','Minimum area')+' <input data-box-area type="number" min="0" max="20000" value="0"></label><svg viewBox="0 0 500 180" role="img" aria-label="Fictional coordinate boxes"><rect width="500" height="180" fill="#e9eeea"/><g data-box-layer></g></svg><pre data-demo-code data-language="python"><code></code></pre><pre data-demo-output aria-live="polite"></pre></div>'
    if kind=='game':return '<div data-demo="game"><div class="game-readout"><output data-game-status>Score: 0 · Time: 20</output><button type="button" data-game-start>Start / Restart</button></div><div class="game-field"><button type="button" data-game-target aria-label="Hit target" hidden>●</button></div><pre data-demo-output aria-live="polite">Startを押す / Press Start</pre></div>'
    return ''

def build_week(week,spec):
    if week==7:
        return weather_hackathon.build(ROOT,sys.modules[__name__])
    if week==8:
        return bicycle_week.build(ROOT,sys.modules[__name__])
    if week==9:
        return function_week.build(ROOT,sys.modules[__name__])
    if week==10:
        return ascii_week.build(ROOT,sys.modules[__name__])
    if week==11:
        return vision_week.build(ROOT,sys.modules[__name__])
    dest=ROOT/f'weeks/week-{week:02}'
    date=spec['date']; release=date+'T12:00:00+09:00'
    small_menu=spec.get('small_menu',SMALL)
    small_code=spec.get('small_code',SMALL_CODE)
    ns={'menu':[dict(x) for x in small_menu]}; exec(REMAIN+'\n'+AFFORD,ns)
    # Each deck starts from the same explicitly supplied four-item menu.
    cells=[mdcell(f'# Week {week:02} · {spec["title_ja"]}\n\n氏名：\n\nコードを上から順に実行する。予想・変更したコード・結果をMarkdownで短く説明しよう。\nRun from top to bottom. Use Markdown to explain your prediction, code change and result.')]
    cells.append(codecell(small_code))
    if week==13:cells.append(codecell(REMAIN))
    content=[]
    for i,s in enumerate(spec['slides'],1):
        title=s['title']; layout=s['layout']; output=s.get('output')
        if s.get('code') is not None and s.get('run',True):
            stream=io.StringIO()
            with contextlib.redirect_stdout(stream),contextlib.chdir(dest):exec(s['code'],ns)
            output=stream.getvalue()
            cells += [mdcell('## '+title+'\n'+s['ja']+'\n\n'+s['en']),codecell(s['code'],output or None,len([c for c in cells if c['cell_type']=='code'])+1)]
        elif s.get('code'):
            cells.append(mdcell('## '+title+'\n'+s['ja']+'\n\n```python\n'+s['code']+'\n```'))
        body=p(s['ja'],s['en'],'lesson-lead')
        if s.get('code'):body+=code_html(s['code'],output)
        if s.get('answer'):body+='<details class="answer"><summary>'+bi('予想してから開く','Predict, then reveal')+'</summary>'+p(*s['answer'])+'</details>'
        if s.get('demo'):body+=demo_html(s['demo'])+p('Pythonの動きをJavaScriptで再現。自分のNotebookでも同じコードを実行する。','JavaScript simulates the Python logic. Also run the code in your own notebook.','simulation-note')
        if s.get('trace'):body+='<div data-trace="loopcalls"><pre data-trace-code data-language="python"><code>'+html.escape(AFFORD+'\n\nfor budget in [500, 700, 1000]:\n    names = affordable(menu, budget)\n    print(budget, names)')+'</code></pre><button type="button" data-trace-next>'+bi('次の一段','Next step')+' →</button><button type="button" data-trace-reset aria-label="Reset">↶</button><div class="trace-frame"><p data-trace-phase></p><pre data-trace-state></pre></div><pre data-trace-output aria-live="polite"></pre></div>'
        if s.get('image'):body+='<img class="lesson-image" src="'+s['image']+'" alt="'+html.escape(title)+'">'
        if layout=='challenge' and week!=14:body+=links([('challenge.html','チャレンジを開く','Open challenge'),('practice.ipynb','授業のNotebook','Lesson notebook')],week,'lecture.html')
        if layout=='exit':
            body+=links([('challenge.html','制作の目安','Project milestone')] if week==12 else
                        [('challenge.html','課題・提出方法','Assignment / submission')])
        body+=s.get('extra','')
        assert len(EN_TITLES[week])==len(spec['slides'])
        kicker=s.get('kicker') or f'WEEK {week:02} · {html.escape(spec["title"])}'
        heading='h1' if layout in ('hero','showcase') else 'h2'
        content.append(f'<section class="slide lesson-slide layout-{layout}" data-slide data-slide-number="{i}" data-ink-id="w{week}-{i}" hidden><p class="slide-kicker">{kicker}</p><{heading}>'+bi(html.escape(title),html.escape(EN_TITLES[week][i-1]))+f'</{heading}>'+('<div class="large-stamp">'+s['stamp']+'</div>' if s.get('stamp') else '')+body+'</section>')
    head=page_head(f'Week {week:02} · {spec["title"]}','course-decks.css','course-decks.js',spec.get('deck_version',spec.get('version',VERSION)))
    head+=f'<link rel="stylesheet" href="../../assets/slide-annotations.css"><script src="../../assets/slide-annotations.js" defer></script><script src="../../assets/slide-swipe.js" defer></script></head><body class="lecture-page course-deck" data-week="{week}" data-release="{release}"><header class="lecture-header"><a id="lecture-return" class="return-link" href="../../agenda.html?open={week:02}#week-{week:02}">← '+bi('授業予定','Agenda')+'</a><span class="lecture-mark">PRG / 26–2</span><button id="language-toggle" class="language-toggle" type="button" aria-label="Switch language">EN</button></header>'
    trace=[dict(phase='Ready / 予想',line=-1,state='menu: 4 items\nbudgets: [500, 700, 1000]',output='')]
    lines=[]
    for budget in [500,700,1000]:
        chosen=[]
        trace.append(dict(phase=f'Call affordable(menu, {budget})',line=9,state=f'caller budget = {budget}\nlocal chosen = []',output='\n'.join(lines)))
        for item in SMALL:
            match=item['price']<=budget
            if match:chosen.append(item['name'])
            trace.append(dict(phase='Compare / 価格を確認',line=3,state=f'local budget = {budget}\nitem = {item["name"]}: {item["price"]}\ncondition = {match}\nchosen = {chosen!r}',output='\n'.join(lines)))
        trace.append(dict(phase='Return / 呼び出し元へ',line=5,state=f'return {chosen!r}\ncaller names = {chosen!r}',output='\n'.join(lines)))
        lines.append(f'{budget} {chosen!r}')
        trace.append(dict(phase='Caller prints / 外側で表示',line=10,state=f'function has finished; next outer iteration\nbudget = {budget}',output='\n'.join(lines)))
    payload=json.dumps(dict(menu=small_menu,trace=trace),ensure_ascii=False).replace('</','<\\/')
    write(dest/'lecture.html',head+'<main><div id="slides-view" class="view"><nav class="slide-controls" aria-label="Slide navigation"><div class="slide-nav-group"><button id="previous-slide" type="button">← '+bi('前へ','Previous')+'</button><span id="slide-count" aria-live="polite"></span><button id="next-slide" type="button">'+bi('次へ','Next')+' →</button></div><button id="slide-fullscreen" type="button" class="slide-fullscreen" aria-pressed="false">⛶</button></nav><div class="slide-stage">'+''.join(content)+'</div></div></main><script type="application/json" id="lesson-data">'+payload+'</script></body></html>')
    cells += [mdcell('## Your challenge / 自分で試す\n'+spec['brief'][0]+'\n\n'+'\n'.join('- '+r[0] for r in spec['requirements'])+'\n\nUse a Markdown cell to document your prediction, change, result and checks.'),codecell('# Write your own change here. / 自分の変更を書こう。\n'),mdcell('## Check / 確認\n通常：\n境界・失敗：\n手計算・元データとの照合：\n\n## Reflection / 気づき\n自分で説明できるコード：\n改善したこと：\n残る限界：')]
    notebook(dest/'practice.ipynb',cells)
    challenge=[mdcell(f'# Week {week:02} challenge · {spec["title_ja"]}\n\n作品タイトル：\n氏名：\n\n'+spec['brief'][0]+'\n\n'+'\n'.join('- '+r[0] for r in spec['requirements']))]
    if week==12:challenge += [mdcell('## 画面なしのモデル / Headless model\nclick_model.pyを同じフォルダへ。GUIがなくても実際のPythonで確認できます。'),codecell('from click_model import hit, tick_state\nprint(hit(0, 3))\nprint(hit(1, 0))\nprint(tick_state(1))')]
    challenge += [mdcell('## Predict / 予想\n変更前に何が起きると思う？'),codecell('# Your program / 自分のプログラム\n'),mdcell('## Checks / 確認\n入力 → 期待値 → 実際の結果\n\n通常：\n境界・失敗：\n手計算・元データとの照合：\n\n## Explain / 説明\n何を変えた？ なぜ？ 何がまだできない？')]
    notebook(dest/'challenge-starter.ipynb',challenge)
    extras=[('starter-files.zip','必要ファイルをまとめてダウンロード','Download the starter pack'),('practice.ipynb','ミニ講義の実行例Notebook','Worked-example notebook'),('challenge-starter.ipynb','空欄つきチャレンジNotebook','Challenge notebook')]
    if week==12:extras += [('click_game.py','クリックゲーム.py','Click game script'),('click_model.py','画面なしのルール.py','Headless game rules')]
    if week==13:extras += [('stretch-shooter.py','任意：発展シューティング','Optional shooter'),('workshop-tkinter.ipynb','任意：ボタンから関数を呼ぶ','Optional function behind a button')]
    homework_heading = ('制作の目安','Project milestone') if week==12 else ('宿題・提出','Homework / submission')
    challenge_kicker = ('授業内チャレンジ','In-class challenge') if week==12 else ('授業内チャレンジ＋宿題','In-class challenge + homework')
    body=p(*spec['brief'])+'<h2>'+bi('まず、ここから','Start here')+'</h2>'+p('新しい空のNotebookを作り、タイトル・氏名・問いをMarkdownで書く。必要なデータを同じフォルダへ保存。コードを実行し、結果と自分の説明を交互に置く。前の週の提出がなくてもスターターから始められる。','Create a blank notebook; write title, name and question in Markdown. Save needed data beside it. Alternate code/results with your explanation. The starter works without a previous submission.')+'<h2>'+bi('30分のチャレンジ','30-minute challenge')+'</h2>'+list_html(spec['requirements'])+links(extras,week)+'<h2>'+bi('保存するもの','Save your evidence')+'</h2>'+p('予想→変更→結果→確認。各セルの役割をMarkdownで説明し、全セルを実行して出力を保存する。派手さより、自分で説明できる変更を大切に。','Prediction → change → result → check. Explain steps in Markdown, run all cells and save outputs. Choose a change you can explain.')+('<h2 id="project-milestone">' if week==12 else '<h2>')+bi(*homework_heading)+'</h2>'+p(*spec['homework'])
    if spec['due']:
        body+=p(f'締切：{spec["due"]} 23:59 JST',f'Due: {spec["due"]}, 23:59 JST')
        body+=p('提出作品はクラスギャラリーへ。AIを使った場合は、一つの提案と、それを確かめて採用・修正・却下した理由を記す。','Submitted projects go to the class gallery. If using AI, record one suggestion and why you accepted, changed or rejected it after checking.')
    if week==14:
        challenge_kicker=('授業内試験 · 全10問','In-class exam · 10 questions')
        body=(p(*spec['brief'])+links([('exam.html','練習版を開く','Open practice form')],arrows=False)
              +'<h2>'+bi('試験範囲','Topics')+'</h2>'+p(*spec['aim'])+list_html(spec['requirements'])
              +'<h2>'+bi('本試験','Exam day')+'</h2>'
              +p('UNIPAから本試験のHTMLファイルをダウンロードしてブラウザで開く。授業ノート・教材・Python公式文書・通常の構文補完は可。生成AI・他の人との相談は不可。','Download the exam HTML file from UNIPA and open it in a browser. Course notes, materials, official Python documentation and ordinary completion are allowed. No AI or collaboration.')
              +p(*spec['homework']))
    refs={11:('https://docs.opencv.org/4.x/db/d28/tutorial_cascade_classifier.html','OpenCV公式：Cascade Classifier','OpenCV documentation: Cascade Classifier'),12:('https://docs.python.org/3/library/tkinter.html','Python公式：Tkinterとイベントループ','Python documentation: Tkinter and its event loop')}
    if week in refs:
        url,ja,en=refs[week];body+='<footer class="reference">'+p('参考：<a href="'+url+'">'+ja+'</a>','Reference: <a href="'+url+'">'+en+'</a>')+'</footer>'
    body=body.replace('href="starter-files.zip" download',f'href="starter-files.zip" download="week-{week:02}-starter.zip"')
    write(dest/'challenge.html',page_head(f'Week {week:02} challenge · {spec["title"]}','course-pages.css','course-page.js',spec.get('version',VERSION))+f'</head><body class="course-challenge" data-release="{release}"><header class="lecture-header"><a href="../../agenda.html?open={week:02}#week-{week:02}">← '+bi('授業予定','Agenda')+'</a><span class="lecture-mark">WEEK '+f'{week:02}'+'</span><button id="language-toggle" class="language-toggle" type="button">EN</button></header><main id="course-page" hidden><p class="slide-kicker">'+bi(*challenge_kicker)+'</p><h1>'+bi(spec['title_ja'],spec['title'])+'</h1>'+body+links([('lecture.html','講義スライド','Lecture slides')])+'</main></body></html>')
    # Update the agenda source while retaining the date and release gate.
    source=next((ROOT/'content/weeks').glob(f'{week:02}-*.md'))
    old=source.read_text(); front=old.split('---',2)[1]
    if week==12:
        front=re.sub(r'^homework_due:.*\n', '', front, flags=re.M)
    if week==14:
        front=re.sub(r'^practice_mix:.*$','practice_mix: Human 100% · AI 0%',front,flags=re.M)
        front=re.sub(r'^practice_mix_ja:.*$','practice_mix_ja: 人 100% · AI 0%',front,flags=re.M)
    for key,value in [('title',spec['title']),('title_ja',spec['title_ja']),('overview',spec['aim'][1]),('overview_ja',spec['aim'][0])]:
        front=re.sub(r'^'+key+r':.*$',key+': '+value,front,flags=re.M)
    homework_titles={7:('天気の道具を改善する','Improve your weather tool'),8:('友だちが使える道具','A tool a friend can use'),9:('関数とループで繰り返す','Repeat with a function and loop'),11:('画像の確認と作品計画','Image checks and a project plan'),12:('制作の目安','Project milestone'),13:('最終プロジェクト提出','Final project submission'),14:('授業内に提出','Submit during class')}
    for key,value in [('homework_title',homework_titles[week][1]),('homework_title_ja',homework_titles[week][0])]:
        if re.search(r'^'+key+':',front,re.M):front=re.sub(r'^'+key+':.*$',key+': '+value,front,flags=re.M)
        else:front+='\n'+key+': '+value
    front=front.rstrip()+'\n'
    resources=[f'- [Week {week:02} Lecture — {spec["title"]}](weeks/week-{week:02}/lecture.html) {{lecture}}',f'- [ミニ講義の実行例 / Worked Examples](weeks/week-{week:02}/practice.ipynb) {{fundamentals}}',f'- [チャレンジ・スターター / Challenge Starter](weeks/week-{week:02}/challenge-starter.ipynb) {{notebook}}',f'- [チャレンジの手順 / Challenge Instructions](weeks/week-{week:02}/challenge.html) {{challenge}}',f'- [宿題・提出方法 / Homework and Submission](weeks/week-{week:02}/challenge.html) {{homework}}']
    if week==12:
        resources[-1]='- [制作の目安 / Project milestone](weeks/week-12/challenge.html#project-milestone) {homework}'
    if week in [10,11,12,13]:resources.append('- [Final Project Requirements](content/final-project.md) {support}')
    sections=[('Lecture Flow',spec['flow']),('In-Class Notebook',('スライドの短いコードを予想→実行→一つ修正。説明と結果が入った実行例Notebookを使う。','Predict, run and modify short slide examples using the worked-example notebook.')),('In-Class Challenge',(spec['brief'][0]+f' [手順とファイルを開く](weeks/week-{week:02}/challenge.html)。',spec['brief'][1]+f' [Open instructions and files](weeks/week-{week:02}/challenge.html).')),('Take-Home Assignment',spec['homework']),('Aha!',spec['aim']),('Takeaway',('自分で変え、結果を確かめ、理由を説明する。','Change it yourself, check the result and explain why.'))]
    if week==14:
        resources=[resources[0], '- [試験の手順 / Exam instructions](weeks/week-14/challenge.html) {homework}']
        sections=[('Lecture Flow',spec['flow']),
                  ('In-Class Notebook',('練習版では、最後に「採点する」を押すと点数と解説を確認できます。提出は不要です。[練習問題を開く](weeks/week-14/exam.html)','Grade your practice answers at the end for a score and feedback. No submission is needed. [Open practice test](weeks/week-14/exam.html)')),
                  ('In-Class Challenge',('本試験はUNIPAからHTMLファイルをダウンロードし、ブラウザで開いてください。','Download the final exam HTML file from UNIPA and open it in your browser.')),
                  ('Take-Home Assignment',spec['homework'])]
    text='---'+front+'---\n'
    for name,(ja,en) in sections:text+=f'## {name}\nEN: {en}\nJP: {ja}\n'
    text+='## Resources\n'+'\n'.join(resources)+'\n'
    write(source,text)

def main():
    for week,spec in W.items():build_week(week,spec)
    write(ROOT/'weeks/week-12/click_model.py',CLICK_MODEL)
    write(ROOT/'weeks/week-12/click_game.py',CLICK_GAME)
    # Keep incoming links to the established in-class notebooks useful.
    aliases={9:'week-09-in-class-functions.ipynb',12:'week-12-in-class-review-prototype.ipynb',13:'week-13-in-class-project-testing.ipynb',14:'week-14-in-class-final.ipynb'}
    for week,name in aliases.items():shutil.copyfile(ROOT/f'weeks/week-{week:02}/practice.ipynb',ROOT/f'weeks/week-{week:02}'/name)
    shutil.copyfile(ROOT/'weeks/week-09/practice.ipynb',ROOT/'weeks/week-09/fundamentals-functions.ipynb')
    tk_code='''import tkinter as tk

def remaining(budget, price):
    return budget - price

def show_balance():
    try:
        amount = int(entry.get())
        result.config(text=f"Remaining: {remaining(amount, 470)} yen")
    except ValueError:
        result.config(text="Enter a whole number, such as 1000.")

root = tk.Tk()
root.title("A function behind a button")
tk.Label(root, text="Budget in yen (plan price: 470)").pack(padx=20, pady=10)
entry = tk.Entry(root)
entry.insert(0, "1000")
entry.pack()
tk.Button(root, text="Calculate", command=show_balance).pack(pady=10)
result = tk.Label(root, text="")
result.pack(pady=10)
root.mainloop()'''
    notebook(ROOT/'weeks/week-13/workshop-tkinter.ipynb',[mdcell('# 任意：関数をボタンから呼ぶ\n\nTkinterの画面が使える環境向けの発展。新しい完成条件ではありません。下のコードをbudget_window.pyへ保存してTerminalで実行できます。Notebookで動かした場合は、画面を閉じるまでCellは実行中です。\n\ncommand=show_balance は関数を渡します。show_balance()と書くと今呼んでしまいます。中心のremaining関数はNotebookやTerminalと同じです。'),codecell(tk_code),mdcell('## 自分で試す\n470円、1,000円、文字列で確認。結果の単位、エラーの案内、関数へ渡る値を説明しよう。')])
    for week in W:
        if week in [7,8,9,10,11]:continue  # These weeks manage their own materials.
        folder=ROOT/f'weeks/week-{week:02}'
        files=['practice.ipynb','challenge-starter.ipynb']
        if week==12:files+=['click_model.py','click_game.py']
        if week==13:files+=['stretch-shooter.py','workshop-tkinter.ipynb']
        with zipfile.ZipFile(folder/'starter-files.zip','w') as archive:
            for name in files:
                file=folder/name
                if not file.exists():raise FileNotFoundError(file)
                item=zipfile.ZipInfo(f'week-{week:02}/'+name,date_time=(2026,11,11,0,0,0) if week==7 else (2026,11,6,0,0,0));item.compress_type=zipfile.ZIP_DEFLATED
                archive.writestr(item,file.read_bytes())
    report=[dict(week=w,title=s['title'],slides=len(s['slides']),date=s['date']) for w,s in W.items()]
    write(ROOT/'tools/course-flow-manifest.json',json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('Built:',', '.join(f'W{x["week"]}: {x["slides"]} slides' for x in report))

if __name__=='__main__':main()
