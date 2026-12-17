"""Week 12. The slides and notebook use the same scripts students download."""
import ast
from contextlib import redirect_stdout
from functools import lru_cache
from html import escape
from io import BytesIO, StringIO
from itertools import product
import json
from pathlib import Path
import runpy
from unittest.mock import patch

FOLDER = Path(__file__).resolve().parents[1] / 'weeks/week-12'
EXAMPLES = {
    'chat': ('締切まで、あと何件？', 'How much is left?', '04 · 06 · 09',
             'レポート、動画編集、英単語。終わった課題を別のリストに移し、2つのリストの長さで進み具合を描く。',
             'Report, video, vocabulary. Move finished tasks to a second list and chart your progress using both list lengths.',
             '課題名を1件ずつ入力し、完了 → 次は？ → 進捗 と試そう。青い部分は完了した割合。q で終了。1件ずつ数える代わりに所要時間で比べたら？',
             'Type a task per line. Try 完了 (finish), 次は？ (next) and 進捗 (progress). Blue shows your completed share. Quit with q. Could you measure time instead of counting tasks?'),
    'bike': ('件数も割合も、1位は同じ？', 'Does the same city rank first?', '06 · 08 · 09',
             '盗まれた自転車のうち、無施錠だったのは何台？ 全体の何％？ 5市のグラフで青い棒を追ってみよう。',
             'How many stolen bikes were unlocked? What share of all thefts is that? Follow the blue bars.',
             '1 は件数、2 は割合で1位の市を青くする。松戸市は468台、我孫子市は110台。なぜ順位が逆転する？ この割合は「盗まれる確率」と同じ？',
             'Choose 1 for the count leader or 2 for the share leader. Matsudo has 468 cases and Abiko 110. Why do they switch places? Can you infer theft risk from this chart?'),
    'wave': ('3手で全員の手を上げよう。', 'Get all seven cheering in three moves.', '05 · 09 · 10',
             '見るだけのウェーブをパズルに。席を選ぶと、本人と両隣がポーズを変える。もう一度選ぶと元に戻る。',
             'Turn an animation into a puzzle. Pick a seat to flip that fan and both neighbors. Pick it twice to undo the move.',
             '1〜7の席番号を1つずつ入力。全員の手が上がるとアンコール！ q で終了。両隣だけでなく、2席先まで動かすと？',
             'Enter one seat from 1 to 7 per turn. Raise all hands for an encore. Type q to quit. What if each move reached two seats away?'),
    'weather': ('「踊ってみた」いつ撮る？', 'Which day for a dance video?', '07 · 09',
                '柏の3日間の予報から撮影日を提案。降水確率40%以上の日を外し、理想の最高気温に一番近い日を選ぶ。',
                'Turn a three-day Kashiwa forecast into a filming date. Exclude rain chances of 40% or more, then pick the high closest to your target.',
                'n で第7週の保存データ、y でOpen-Meteoの最新予報。18 と 20 で比べよう。3日とも雨ならどうする？',
                'Use n for Week 7 data or y for the latest Open-Meteo forecast. Compare 18 and 20. What happens if all three days are rainy?')
}
FILES = [key+'.py' for key in EXAMPLES]
# A dry run echoes inputs so students can reproduce the transcript in a terminal.
INPUTS = {
    'chat': tuple(['レポート','動画編集','英単語']+['完了']*n+['次は？','進捗','q'] for n in (1,2,3)),
    'bike': (['1'], ['2']),
    'wave': (['1','4','7'],),
    'weather': (['n','18'], ['n','20'])
}
OPTIONS = {
    'chat': [('1件完了','1 done'), ('2件完了','2 done'), ('全て完了','All done')],
    'bike': [('1　件数','1　Count'), ('2　割合','2　Share')],
    'weather': [('18°C','18°C'), ('20°C','20°C')]
}


CHARTS = ('chat','bike')


def plot_path(key,case):
    return f'charts/{key}-{case+1}.png'


def write_charts(dest):
    for key in CHARTS:
        for case in range(len(INPUTS[key])):
            path=dest/plot_path(key,case)
            image=run(key,case)[2]
            if image:
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(image)
            elif not path.exists():
                raise RuntimeError('Run the Week 12 build with matplotlib installed.')


def source(key):
    return (FOLDER / (key+'.py')).read_text(encoding='utf-8').rstrip()


def focus(key, index=0):
    script = source(key)
    function = [node for node in ast.parse(script).body if isinstance(node, ast.FunctionDef)][index]
    return ast.get_source_segment(script, function)


@lru_cache(None)
def run(key, case=0):
    """Run only these four instructor examples. The default weather case works offline."""
    answers=iter(INPUTS[key][case])
    def typed(prompt):
        value=next(answers)
        print(prompt+value)
        return value
    transcript=StringIO()
    chart=BytesIO()
    # Capture the actual plt.show() figure without opening windows during a build.
    if key in CHARTS:
        try:
            import matplotlib
            matplotlib.use('Agg')
            import matplotlib.pyplot as plt
        except ImportError:
            plt=None
    else:
        plt=None

    def snapshot():
        fig=plt.gcf()
        fig.savefig(chart,format='png',dpi=160,bbox_inches='tight',pad_inches=.06)
        plt.close(fig)

    with redirect_stdout(transcript), patch('builtins.input', typed):
        script=str(FOLDER/(key+'.py'))
        if plt is not None:
            with patch.object(plt,'show',snapshot):
                namespace=runpy.run_path(script, run_name='__main__')
            assert chart.tell(), f'Missing chart for {key} / {case}'
        else:
            namespace=runpy.run_path(script, run_name='__main__')
    assert next(answers,None) is None
    text=transcript.getvalue().replace('グラフを使うには matplotlib を追加してください。\n','')
    return text, namespace, chart.getvalue()


def output(key, case=0):
    return run(key,case)[0]


def b(ja, en):
    return f'<span class="ja">{ja}</span><span class="en">{en}</span>'


def download(key):
    return f'<a href="{key}.py" download="{key}.py">{key}.py {b("を保存","· Download")}</a>'


def commands(key, extra=''):
    return f'<div class="run-lines"><span>Mac</span><code>python3 {key}.py</code><span>Windows</span><code>py {key}.py</code>{extra}</div>'


def payload(name, data):
    return f'<script type="application/json" id="{name}">'+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')+'</script>'


def puzzle():
    # Build all 128 possible positions and their seven successors using wave.py.
    # The browser only follows the selected link and draws the returned text.
    transcript, game, _=run('wave')
    states=list(product([False,True], repeat=len(game['row'])))
    ids={state:i for i,state in enumerate(states)}
    table=[dict(text=game['stage'](row),
                moves=[] if all(row) else [ids[tuple(game['flip'](row,i))] for i in range(1,len(row)+1)])
           for row in states]
    frames=transcript.rstrip('\n').split('\r')[1:]
    keys=''.join(f'<button type="button" data-seat="{i}">{i}</button>' for i in range(1,len(game['row'])+1))
    return ('<div class="audience"><div class="seats">'+keys+'</div>'
            +f'<pre class="terminal" data-no-copy data-wave aria-live="polite">{table[0]["text"]}</pre></div>'
            +'<div class="wave-tools"><button data-again type="button">↺ '+b('やり直す','Reset')+'</button>'
            +'<button data-solve type="button">▶ '+b('解き方を見る','Show one solution')+'</button></div>'
            +payload('wave-board',dict(states=table,solution=INPUTS['wave'][0],frames=frames)))


def plot(key,case):
    path=plot_path(key,case)
    report=run(key,case)[1]
    if key=='chat':
        alt=f"{len(report['done'])} / {len(report['done'])+len(report['tasks'])} tasks complete"
    else:
        alt=', '.join(f"{report['names'][city]} {unlocked} ({100*unlocked/total:.1f}%)" for city,unlocked,total in report['data'])
    return f'<a class="chart-img chart-{key}" href="{path}" target="_blank" rel="noopener"><img src="{path}" alt="{alt}"></a>'


def demo(key):
    if key=='wave':
        return puzzle()
    buttons,results=[],[]
    for i,(ja,en) in enumerate(OPTIONS[key]):
        buttons.append(f'<button type="button" data-case="{i}" aria-pressed="{str(i==0).lower()}">{b(ja,en)}</button>')
        lines=output(key,i).splitlines()
        # The buttons supply the input prompts. Keep the real output of each run.
        if key=='chat':
            lines=lines[-5:-1]
        elif key=='weather':
            lines=[lines[1]]+lines[3:]
        else:
            lines=lines[1:2]
        rendered='\n'.join('<b>'+escape(line)+'</b>' if line.startswith('> ') else escape(line) for line in lines)
        result=f'<pre class="terminal" data-no-copy>{rendered}</pre>'
        if key in CHARTS:
            result+=plot(key,i)
        results.append(f'<div class="result-{key}" data-result="{i}"{"" if i==0 else " hidden"}>{result}</div>')
    return '<div class="settings">'+''.join(buttons)+'</div><div aria-live="polite">'+''.join(results)+'</div>'


def apps(py):
    tabs,panels=[],[]
    for key,(ja,en,weeks,guide,tip,_,_) in EXAMPLES.items():
        active=not tabs
        graph_button=graph_code=help_link=''
        if key in CHARTS:
            graph_button='\n              <button type="button" data-part="plot" aria-pressed="false">'+b('グラフ','Plot code')+'</button>'
            graph_code='\n            <div data-source="plot" hidden>'+py(focus(key,1))+'</div>'
            help_link='<a class="plot-link" target="_blank" rel="noopener" href="challenge.html#matplotlib">'+b('Matplotlibの準備','Set up Matplotlib')+'</a>'
        tabs.append(f'<button type="button" data-pick="{key}" aria-controls="app-{key}" aria-pressed="{str(active).lower()}">{key}.py</button>')
        panels.append(f'''<div id="app-{key}" class="lab-panel"{"" if active else " hidden"}>
          <div class="script">
            <div class="script-nav settings">
              <button type="button" data-part="focus" aria-pressed="true">{b('注目の関数','Key function')}</button>{graph_button}
              <button type="button" data-part="full" aria-pressed="false">{b('全コード','Full script')}</button>
              {download(key)}
            </div>
            <div data-source="focus">{py(focus(key))}</div>{graph_code}
            <div data-source="full" hidden>{py(source(key))}</div>
            {commands(key,help_link)}
          </div>
          <div class="sample-result"><div class="folio">WEEKS &nbsp; {weeks}</div>
            <h3>{b(ja,en)}</h3><p class="sub">{b(guide,tip)}</p>
            {demo(key)}
          </div></div>''')
    return ('<div class="showcase-tabs">'+''.join(tabs)+'<span>'+b('授業のコードに、何を足す？','What will you add?')+'</span></div>'+''.join(panels))


def walkthrough(py):
    """Run the same starting board and move with two different game rules."""
    runs=[]
    for reach in [1,2]:
        section=focus('wave').replace('<= 1',f'<= {reach}')
        ns={}
        exec(section,ns)
        row=[False]*7
        stage=run('wave')[1]['stage']
        runs.append(dict(reach=reach,code=section,before=stage(row),after=stage(ns['flip'](row,4))))
    return ('<div class="rule">'+py(runs[0]['code'])+'<div class="form-test">'
        +'<div class="settings"><button data-reach="1" aria-pressed="true">&lt;= 1</button><button data-reach="2" aria-pressed="false">&lt;= 2</button></div>'
        +'<pre class="terminal" data-no-copy aria-live="polite"><span>'+runs[0]['before']+'</span>\n\nflip(row, 4)\n\n<b id="wave-after">'+runs[0]['after']+'</b></pre>'
        +'<p>'+b('4番を押すと、どこまで動く？ 今度は何手でクリアできそう？','How far does seat 4 reach? How many moves would you need now?')+'</p>'
        +download('wave')+'</div></div>'+payload('rule-traces',runs))


def guide(py):
    items=[]
    for key,(ja,en,weeks,guide,tip,j,e) in EXAMPLES.items():
        transcripts=[]
        for i in range(len(INPUTS[key])):
            lines=output(key,i).strip().split('\r')
            # The animation overwrites the same terminal line.
            screen=lines[0]+(lines[-1] if len(lines)>1 else '')
            transcript='<pre class="terminal" data-no-copy>'+escape(screen)+'</pre>'
            if key in CHARTS:
                transcript+=plot(key,i)
            transcripts.append('<div class="output-'+key+'">'+transcript+'</div>')
        items.append(f'''<details class="script-example"><summary>{key}.py　{b(ja,en)}</summary>
        <div class="folio">WEEKS &nbsp; {weeks}</div><p class="sub">{b(guide,tip)}</p>
        {download(key)}{commands(key)}{py(source(key))}<p class="sub">{b(j,e)}</p>{''.join(transcripts)}</details>''')
    return ''.join(items)


def explain():
    prompts = [
        ('入力は？','What goes in?',
         'row は7人のポーズのリスト。seat は押した席の番号。flip(row, 4) なら4番が中心になる。',
         'row holds seven poses. seat is the chosen number. Calling flip(row, 4) centers the move on seat 4.'),
        ('元のリストはどうなる？','What happens to the original?',
         '次の状態を入れる空のリストを作る。元の row は書き換えない。',
         'Start an empty list for the next poses. The original row stays intact.'),
        ('なぜ 1 から数える？','Why start at 1?',
         'enumerate で席番号 i とポーズ up を一緒に取り出す。表示の1〜7番に番号を合わせている。',
         'enumerate pairs seat number i with pose up. Starting at 1 matches the seats on screen.'),
        ('abs を消すと？','What if we remove abs?',
         '4番から1番までの距離は abs(1 − 4) で3。abs を消すと −3 ≤ 1 になり、左端まで動いてしまう。',
         'Seat 1 is three places from 4. Without abs, −3 ≤ 1 is true, so even the far left seat flips.'),
        ('同じ席を2回押したら？','Press the same seat twice?',
         'not で True と False を入れ替える。2回で元のポーズに戻る。',
         'not swaps True and False. Two moves on the same seat undo each other.'),
        ('なぜ if の外？','Why outside the if?',
         '動かなかった人のポーズも必要。if の中に入れると座席の数が減ってしまう。',
         'Unchanged seats must be kept too. Moving this inside the if would drop them.'),
        ('なぜループの後？','Why after the loop?',
         '全員分の結果を返す。ループ内で return すると1人目で関数が終わる。',
         'Return all seven poses. A return inside the loop would stop after the first seat.')
    ]
    lines, hints = [], []
    for i,(line,prompt) in enumerate(zip(focus('wave').splitlines(),prompts,strict=True),1):
        question_j, question_e, answer_j, answer_e = prompt
        lines.append(f'<button type="button" data-line="{i}" aria-pressed="{str(i==4).lower()}"><small>{i:02}</small><code>{escape(line)}</code></button>')
        hints.append(f'<div data-hint="{i}"{"" if i==4 else " hidden"}><div class="folio">LINE {i:02}</div><h3>{b(question_j,question_e)}</h3>'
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
