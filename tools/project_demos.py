"""Week 12. The slides and notebook use the same scripts students download."""
from functools import lru_cache
from html import escape
import json
from pathlib import Path
import re
import subprocess
import sys

FOLDER = Path(__file__).resolve().parents[1] / 'weeks/week-12'
# The last example is the separate line-by-line walkthrough.
EXAMPLES = {
    'chat': ('締切前の相棒', 'Deadline buddy', '04 · 06 · 09',
             '単語で返事を変える。while で会話を続け、q で終了。',
             'Match a keyword. Keep chatting with while. Type q to quit.',
             '「誰か提出した？」はどちらの条件に入る？ if の順番を逆にしてみよう。',
             'Try 誰か提出した？. What happens if you swap the two conditions?'),
    'bike': ('盗まれた自転車、何％が無施錠？', 'What share of stolen bikes were unlocked?', '05 · 08 · 09',
             '第8週の bike.csv から3市を集計。# は5ポイント、! は70%以上。',
             'Three cities from Week 8’s bike.csv. Each # marks five percentage points. ! means 70% or more.',
             '盗難に遭った自転車のうち、無施錠だった割合を比べる。基準を75%にすると、どの市に ! が残る？',
             'Compare unlocked bikes as a share of reported thefts. Raise the cutoff to 75%. Which city keeps its !?'),
    'wave': ('ライブ会場でウェーブ', 'A concert crowd wave', '05 · 09 · 10',
             r'関数で1コマを作る。\r で同じ行に戻り、0.2秒ごとに描き直す。',
             r'A function builds each frame. \r returns to the start of the line every 0.2 seconds.',
             'sleep(0.2) を sleep(0.1) にすると？ 最後の全員のポーズも変えてみよう。',
             'Try sleep(0.1). Can you give the whole crowd a different final pose?'),
    'life': ('限界学生図鑑', 'Campus creatures', '04 · 05 · 09',
             'リストの睡眠時間を一つずつ関数に渡し、残りの課題数でキャラを決める。',
             'Loop over sleep hours. Use a function to pick a character based on unfinished work.',
             '課題を3個から5個にすると、どのキャラが変わる？',
             'Change three assignments to five. Which characters change?')
}
FILES = [key+'.py' for key in EXAMPLES]
INPUTS = ['誰か出して！','提出した？','眠い','q']


def source(key):
    return (FOLDER / (key+'.py')).read_text(encoding='utf-8').rstrip()


FORM = source('life')


@lru_cache(None)
def output(key):
    """Capture Python stdout, including carriage returns for the terminal replay."""
    messages = INPUTS if key == 'chat' else []
    raw = subprocess.run([sys.executable,'-X','utf8',str(FOLDER / (key+'.py'))],
                         input=''.join(m+'\n' for m in messages).encode(),
                         capture_output=True, check=True, timeout=10).stdout
    text = raw.decode().replace('\r\n','\n')
    if messages:
        # Piped stdin doesn't echo typed lines. Include them as a terminal would.
        prompt='自分 > '
        parts=text.split(prompt)
        assert len(parts)==len(messages)+1
        text=''.join(prompt+m+'\n'+reply for m,reply in zip(messages,parts[1:]))
    return text


def frames():
    return output('wave').rstrip('\n').split('\r')[1:]


def b(ja, en):
    return f'<span class="ja">{ja}</span><span class="en">{en}</span>'


def download(key):
    return f'<a href="{key}.py" download="{key}.py">{key}.py {b("を保存","· Download")}</a>'


def commands(key):
    return f'<div class="run-lines"><span>Mac</span><code>python3 {key}.py</code><span>Windows</span><code>py {key}.py</code></div>'


def console(key, slide=False):
    if key=='wave':
        if slide:
            delay=int(float(re.search(r'sleep\(([\d.]+)\)',source('wave'))[1])*1000)
            return (f'<pre data-no-copy class="terminal" data-wave>{escape(frames()[0])}</pre>'
                    +f'<button class="replay" data-delay="{delay}" type="button">▶ {b("実行結果を再生","Replay output")}</button>'
                    +'<script type="application/json" id="wave-frames">'+json.dumps(frames())+'</script>')
        return ('<p class="sub">'+b('同じ行に順番に表示される全10コマ','All ten frames, shown on one line in the terminal')+'</p>'
                +'<pre class="terminal" data-no-copy>'+escape('\n'.join(frames()))+'</pre>')
    lines=escape(output(key).rstrip())
    if key=='chat':
        for m in INPUTS:
            lines=lines.replace('自分 &gt; '+m,'自分 &gt; <b>'+m+'</b>')
    return '<pre class="terminal" data-no-copy>'+lines+'</pre>'


def apps(py):
    tabs=[]
    panels=[]
    for key in ('chat','bike','wave'):
        ja,en,weeks,guide,tip,_,_=EXAMPLES[key]
        active=not tabs
        tabs.append(f'<button type="button" data-pick="{key}" aria-controls="app-{key}" aria-pressed="{str(active).lower()}">{key}.py</button>')
        panels.append(f'''<div id="app-{key}" class="lab-panel"{"" if active else " hidden"}>
            <div>{py(source(key))}</div>
            <div class="sample-result"><div class="folio">WEEKS &nbsp; {weeks}</div>
            <h3>{b(ja,en)}</h3><p class="sub">{b(guide,tip)}</p>
            {commands(key)}{console(key,True)}{download(key)}</div></div>''')
    return ('<div class="showcase-tabs">'+''.join(tabs)+'<span>'+b('VS Code のターミナルで実行','Run in the VS Code terminal')+'</span></div>'+''.join(panels))


def walkthrough(py, result):
    runs=[]
    for tasks in (3,5):
        code=FORM.replace('form(sleep, 3)',f'form(sleep, {tasks})')
        runs.append(dict(tasks=tasks,code=code,forms=result(code).splitlines()))
    assert runs[0]['forms']==output('life').splitlines()
    return ('<div class="rule">'+py(FORM)+'<div class="form-test">'+commands('life')
        +'<div class="settings"><button data-tasks="3" aria-pressed="true">tasks = 3</button><button data-tasks="5" aria-pressed="false">tasks = 5</button></div>'
        +'<pre class="terminal" data-no-copy aria-live="polite" id="life-output">'+escape(output('life').strip())+'</pre>'
        +'<p>'+b('体力 ＝ 睡眠時間 − 残りの課題数。<br>課題を3つから5つに増やすと？','HP = hours of sleep − tasks left.<br>What changes with five tasks instead of three?')+'</p>'
        +download('life')+'</div></div><script type="application/json" id="form-traces">'+json.dumps(runs).replace('<',r'\u003c')+'</script>')


def guide(py):
    items=[]
    for key,(ja,en,weeks,guide,tip,j,e) in EXAMPLES.items():
        items.append(f'''<details class="script-example"><summary>{key}.py　{b(ja,en)}</summary>
        <div class="folio">WEEKS &nbsp; {weeks}</div><p class="sub">{b(guide,tip)}</p>
        {download(key)}{py(source(key))}{commands(key)}{console(key)}<p class="sub">{b(j,e)}</p></details>''')
    return ''.join(items)


def explain():
    """Pick any executable line from the same program as the live walkthrough."""
    prompts = {
        'def form(sleep, tasks):': (
            'いつ動く？ 何を受け取る？', 'When does this run? What goes in?',
            'ここで関数を定義する。form(5, 3) と呼ぶと、sleep に 5、tasks に 3 が入って処理が始まる。',
            'This defines the function. Calling form(5, 3) starts its body with sleep set to 5 and tasks set to 3.'),
        'hp = sleep - tasks': (
            'なぜ引き算？ 足したらどうなる？', 'Why subtract? What if we add?',
            '課題が多いほど体力が減るルール。5 − 3 なら体力は 2。足すと 8 になり、LEGEND に変わる。',
            'More work drains energy. With 5 hours and 3 tasks, HP is 2. Adding gives 8 instead, so the result becomes LEGEND.'),
        'if hp <= 0:': (
            '「=」を消すと、誰が変わる？', 'Who changes if we remove the equals sign?',
            '体力がちょうど 0 の人。今は GHOST。条件を hp &lt; 0 にすると次の判定に進み、BROCCOLI になる。',
            'Anyone with exactly 0 HP. Today they get GHOST. With hp &lt; 0 they reach the next test and get BROCCOLI.'),
        'return "GHOST"': (
            '次の if も実行される？', 'Will Python check the next if too?',
            'ここで関数の処理は終わる。体力が 0 以下なら GHOST を呼び出し元に返し、次の if には進まない。',
            'The function ends here. At 0 HP or less it sends GHOST back to the caller and skips the next test.'),
        'if hp < 4:': (
            '体力 4 はどちらに入る？', 'What happens at exactly 4 HP?',
            'ここまで来るのは体力が正のとき。4 は 4 未満ではないので LEGEND。4 以下に変えると BROCCOLI になる。',
            'Only positive HP reaches this test. Exactly 4 falls through to LEGEND. Changing the test to ≤ 4 would give BROCCOLI.'),
        'return "BROCCOLI"': (
            'この行にたどり着くのは？', 'Who reaches this line?',
            '体力が 0 より大きく 4 未満の人。例えば睡眠 5 時間で課題 3 つなら、体力は 2 なので BROCCOLI を返す。',
            'Anyone above 0 and below 4 HP. Five hours of sleep and three tasks give 2 HP, so the function returns BROCCOLI.'),
        'return "LEGEND"': (
            'ここに else がいらないのはなぜ？', 'Why can we leave out else?',
            '前の二つの条件に当てはまると関数はすでに終了している。体力が 4 以上のときだけここに来る。',
            'Either earlier return ends the call. The only values left when we get here are 4 HP and above.'),
        'for sleep in [2, 5, 8]:': (
            '順番を逆にしたら？', 'What if we reverse the list?',
            'sleep に 2、5、8 を順番に入れて次の行を3回実行する。逆順なら表示は LEGEND、BROCCOLI、GHOST の順。',
            'The loop runs the next line once for each sleep value. Reversing the list prints LEGEND, BROCCOLI, then GHOST.'),
        'print(form(sleep, 3))': (
            'どちらが先？ form と print', 'Which runs first, form or print?',
            'まず form が睡眠時間と課題 3 つからキャラ名を返す。次に print がその名前を表示。先頭の 2 時間なら GHOST。',
            'First form returns a character name for this sleep value and three tasks. Then print displays it. The first value, 2 hours, gives GHOST.')
    }
    lines, hints = [], []
    for i,source in enumerate(FORM.splitlines(),1):
        if not source:
            lines.append('<div class="line-gap"></div>')
            continue
        question_j, question_e, answer_j, answer_e = prompts[source.strip()]
        lines.append(f'<button type="button" data-line="{i}" aria-pressed="{str(i==3).lower()}"><small>{i:02}</small><code>{escape(source)}</code></button>')
        hints.append(f'<div data-hint="{i}"{"" if i==3 else " hidden"}><div class="folio">LINE {i:02}</div><h3>{b(question_j,question_e)}</h3>'
                     f'<details><summary>{b("説明例を見る","Show an explanation")}</summary><p class="sub">{b(answer_j,answer_e)}</p></details></div>')
    return ('<div class="line-lab"><div class="line-choices" data-no-copy>'+''.join(lines)+'</div>'
            +'<div><div aria-live="polite">'+''.join(hints)+'</div>'
            +'<button type="button" class="another-line">'+b('別の行をランダムに選ぶ','Pick another line at random')+'</button></div></div>')


def showcase():
    # Keep published project links on a slide, without copying notebooks into it.
    entries=json.loads((FOLDER.parents[1]/'submissions/gallery.json').read_text(encoding='utf-8'))['submissions']
    images=[entry for entry in entries if entry['week']==11 and entry.get('thumbnail_path')]
    tiles=[]
    for i in (1,5,14,18):
        if i>=len(images):
            continue
        item=images[i]
        tiles.append(f'<a href="../../gallery.html?week=11&amp;id={item["id"]}" target="_blank" rel="noopener">'
                     f'<img src="../../{escape(item["thumbnail_path"])}" alt="{escape(item["title"])}"></a>')
    return '<div class="recap-images">'+''.join(tiles)+'</div>'
