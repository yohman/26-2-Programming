"""Original Week 12 project demos. No student files are needed at runtime."""
from html import escape
import json

FORM = '''def form(sleep, tasks):
    hp = sleep - tasks
    if hp <= 0:
        return "GHOST"
    if hp < 4:
        return "BROCCOLI"
    return "LEGEND"

for sleep in [2, 5, 8]:
    print(form(sleep, 3))'''

CHAT = '''def reply(message):
    if "誰か" in message:
        return "誰かって、誰？"
    if "PDF" in message:
        return "まかせて。PDFにしたよ！"
    return "それな。"

for msg in ["誰か出して", "PDFお願い", "眠い"]:
    print(reply(msg))'''

BEATS = '''def fireworks(beat):
    colors = []
    if beat % 2 == 1:
        colors.append("BLUE")
    if beat in [3, 7]:
        colors.append("PINK")
    if beat in [4, 8]:
        colors.append("GOLD")
    return colors

for beat in range(1, 9):
    print(beat, fireworks(beat))'''

EXAMPLES = [
    ('限界学生図鑑', 'Campus creatures', FORM,
     '課題を3個から5個にすると、どのキャラが変わる？',
     'Change the number of assignments from 3 to 5. Which characters change?'),
    ('提出まであと5分', 'Five minutes to submit', CHAT,
     'メッセージで変わる返信を作ろう。「PDF」と「誰か」を両方入れると？',
     'Write a branching reply. If the message contains both keywords, which reply wins?'),
    ('柏ビート花火', 'Kashiwa beat fireworks', BEATS,
     '8拍の打ち上げ表を作ろう。最後の1拍だけ3色同時にするには？',
     'Plan eight beats. How could you fire all three colors on the final beat?')
]

# One source of truth for the printed forms, generated reveal and notebook.
def trace_data(result):
    runs=[]
    for tasks in [3, 5]:
        code=FORM.replace('form(sleep, 3)',f'form(sleep, {tasks})')
        runs.append(dict(tasks=tasks,code=code,forms=result(code).splitlines()))
    return json.dumps(runs).replace('<',r'\u003c')


def b(ja, en):
    return f'<span class="ja">{ja}</span><span class="en">{en}</span>'


def gallery(week):
    return f'<a href="../../gallery.html?week={week}" target="_blank" rel="noopener">Week {week} {b("作品集","gallery")}</a>'


def apps():
    items=[('life','限界学生図鑑','Campus creatures'),('chat','提出まであと5分','Deadline chat'),('beats','柏ビート花火','Kashiwa beats')]
    switches=''.join(f'<button data-pick="{key}" aria-pressed="{str(i==1).lower()}" aria-controls="app-{key}"><small>0{i}</small>{b(j,e)}</button>' for i,(key,j,e) in enumerate(items,1))
    return f'''<div class="showcase-tabs">{switches}</div>
<div class="lab-panel" id="app-life" data-form="BROCCOLI">
  <div class="lab-copy">
    <div class="micro">01 &nbsp; / &nbsp; CAMPUS DEX</div>
    <h2>{b('今日の君、<br>何に進化した？','What did you<br>evolve into?')}</h2>
    <label for="hours">{b('昨日の睡眠','Sleep last night')}<output id="hours-val">5 h</output><input type="range" id="hours" min="0" max="10" value="5"></label>
    <label for="work">{b('残っている課題','Assignments left')}<output id="work-val">3</output><input type="range" id="work" min="0" max="8" value="3"></label>
    <button id="shuffle-life" class="under">{b('明日の自分を引く','Roll tomorrow’s stats')} ↻</button>
  </div>
  <div class="dex" aria-live="polite"><div class="dex-visual"><div class="orbit"></div>
    <div id="creature"></div><i>✦</i><i>✦</i><i>✧</i></div>
    <small class="micro" id="dex-number"></small><h3 id="form-title"></h3><p id="move"></p></div>
</div>
<div class="lab-panel" id="app-chat" hidden>
  <div class="lab-copy">
    <div class="micro">02 &nbsp; / &nbsp; {b('グループ課題','GROUP PROJECT')}</div>
    <h2>{b('既読３。<br>誰も出してない。','Three read it.<br>Nobody submitted.')}</h2>
    <p>{b('23:59 締切。あなたの一言で結末が変わる。','Due at 23:59. Your message changes the ending.')}</p>
    <button id="rewind" class="under">↺ &nbsp;{b('23:54 に戻る','Back to 23:54')}</button>
  </div>
  <div class="chat-room">
    <div class="thread-head"><b>{b('絶対に単位を取る会 (4)','Team Please Pass (4)')}</b><time id="chat-clock">23:54</time></div>
    <div id="thread" aria-live="polite"></div><div id="replies"></div>
  </div>
</div>
<div class="lab-panel" id="app-beats" hidden>
  <div class="night"><canvas id="sky" role="img" aria-label="Kashiwa fireworks"></canvas>
  <div class="night-title"><div class="micro">03 &nbsp; / &nbsp; KASHIWA</div><h2>{b('柏ビート花火','Beat fireworks')}</h2></div></div>
  <div class="sequencer">
    <div class="seq-controls"><button id="play-beats" aria-pressed="false"></button><button id="sound" aria-pressed="false"></button>
    <label for="bpm"><output id="speed-val">112 BPM</output><input type="range" min="72" max="176" step="4" value="112" id="bpm"></label></div>
    <div id="pads"></div>
    <div class="seq-line"><span>{b('マスで光と音を編集。左から8拍。','Tap the grid to score eight beats of light and sound.')}</span>
    <button id="restore-beats" class="under">{b('初期パターン','Restore pattern')}</button></div>
  </div>
</div>
<div class="inspired"><span>{b("みんなの作品から着想","Inspired by your class")}</span><span id="inspiration"></span>
{gallery(4)}{gallery(10)}</div>'''


def walkthrough(py, result):
    return '<div class="rule">'+py(FORM)+'''<div class="form-test">
        <div class="settings"><button data-tasks="3" aria-pressed="true">tasks = 3</button><button data-tasks="5" aria-pressed="false">tasks = 5</button></div>
        <div class="form-list" aria-live="polite"></div><p>'''+b('課題が2つ増えると、どのキャラが変わる？','Who changes when two more assignments land?')+'</p></div></div><script type="application/json" id="form-traces">'+trace_data(result)+'</script>'


def guide(py,result):
    return ''.join('<details><summary>'+b(ja,en)+'</summary>'+py(code)
          +'<pre class="out" data-no-copy>'+escape(result(code))+'</pre><p class="sub">'+b(j,e)+'</p></details>'
          for ja,en,code,j,e in EXAMPLES)
