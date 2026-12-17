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
    'chat': ('「もう無理」で、何が変わる？', 'What if I say I’m tired?', '04 · 06 · 09',
             '動画編集20分、レポート45分、英単語5分。相棒に今の気分を伝え、最初の1件を終えてみよう。',
             'Video 20 min, report 45 min, words 5 min. Tell your study buddy how you feel, then finish its first pick.',
             '「動画編集 20」のように登録。もう無理 → 完了 → 進捗 で、表情、次の提案、達成率を確認。達成率は見積もり時間で計算する。休憩で気分を戻し、q で終了。どんな言葉に反応させたい？',
             'Enter a task and minutes, e.g. 動画編集 20. Try もう無理, 完了, 進捗. The bot reacts to keywords. Time estimates drive the chart. 休憩 resets its mood and q quits. Which words would you teach it?'),
    'bike': ('朝に集中するのは、どの市？', 'Which city peaks in the morning?', '02 · 06 · 08 · 09',
             '千葉県警の5市の記録。無施錠の台数と割合、全盗難の時間帯、地図を切り替えて比べよう。',
             'Explore five cities from Week 8. Compare unlocked counts and shares, then check all thefts by hour or city.',
             '1・2 は無施錠の台数と割合。3 は施錠を問わず発生時（始期）を集計し、不明を除外。色が濃いほど件数が多く、数字はピークの時刻。4 は bike_map.html を保存。開いて円を押そう。点は市の代表位置。なぜ流山市だけ朝がピーク？',
             '1 and 2 compare unlocked counts and shares. 3 uses all thefts with known start hours. Darker cells mean more reports and numbers mark peak hours. 4 saves bike_map.html. Open it and tap a city marker. Why might Nagareyama peak earlier?'),
    'wave': ('3手でアンコールを起こせ。', 'Unlock the encore in three moves.', '05 · 09 · 10',
             '1席選ぶと、両隣もポーズが反転。7人の手がそろうと、DJネコのライブに花火が上がる。',
             'Each seat flips both neighbors too. Get all seven hands up to launch DJ Neko’s fireworks.',
             '1〜7 で席を選び、u で1手戻す。r で最初から、q で終了。ターミナルで全員の手を上げよう。encore() の 12 を変えたら波の動きはどう変わる？',
             'Type 1–7 to pick a seat, u to undo, r to restart or q to quit. Solve it in the terminal. Change the 12 in encore() and watch the wave.'),
    'weather': ('撮る日と、走る日は違う？', 'Film or run? Same forecast.', '06 · 07 · 09',
                '撮影は22°C、ランは12°Cが理想。Pythonでは地名で検索し、自分の予定に合わせて条件も変えられる。',
                'Film at 22°C or run at 12°C? Search live forecasts and set your own targets in Python.',
                '都市名（柏市、Osaka など）を入力して候補を選ぶ。都市の代わりに 1〜3 で保存例を表示。撮影は22°C・風速5m/s以下、ランは12°C・7m/s以下を目安にする。予定の 3 で自分の条件を設定。気温差が10°Cを超える日と降水確率40%以上の日を除く。黄色が選んだ日。グラフを閉じて再検索、q で終了。',
                'Type a city and select a match, or use samples 1–3. Film targets 22°C with wind up to 5 m/s. Running targets 12°C and 7 m/s. Plan 3 lets you set your own targets. Exclude days over 10°C from the target or with precipitation chances of 40% or higher. Yellow marks the pick. Close the plot to search again, q to quit.')
}
FILES = [key+'.py' for key in EXAMPLES]
INPUTS = {
    'chat': tuple(['動画編集 20','レポート 45','英単語 5',mood,'完了','進捗','q'] for mood in ['もう無理','次は？','絶好調']),
    'bike': (['1'], ['2'], ['3']),
    'wave': (['1','4','7'],),
    'weather': tuple([city,plan,'q'] for city in '123' for plan in '12')
}
OPTIONS = {
    'chat': [('もう無理','Exhausted'), ('次は？','Neutral'), ('絶好調','Pumped')],
    'bike': [('台数','Count'), ('割合','Share'), ('時間帯','Hours'), ('地図','Map')]
}
# Each short tab is extracted from the downloadable file by function name.
PARTS = {
    'chat': [('気分','Mood','mood'),('提案','Pick','suggest'),('返事','Reply','reply'),('進捗','Progress','progress')],
    'bike': [('順位','Rank','ranking'),('棒グラフ','Bars','draw'),('色分け','Heatmap','heatmap'),('Folium','Folium','city_map')],
    'wave': [('ルール','Rule','flip'),('観客','Fans','crowd'),('照明','Lights','lights'),('花火','Sparks','sky'),('波','Wave','encore')],
    'weather': [('おすすめ','Pick','pick_day'),('検索','Search','search'),('予報','Forecast','forecast'),('グラフ','Plot','chart')]
}
CHARTS = ('chat','bike','weather')


def write_map(dest):
    # Generate with the same function as choice 4. Avoid random HTML IDs in git.
    import re
    path=dest/'bike_map.html'
    report=run('bike')[1]
    try:
        page=report['city_map'](report['data']).get_root().render()
    except ImportError:
        if not path.exists():
            raise RuntimeError('Install folium to build the Week 12 map.')
        return
    ids={}
    def stable(match):
        return ids.setdefault(match[0],f'{len(ids):032x}')
    page=re.sub(r'[0-9a-f]{32}',stable,page)
    path.write_text('\n'.join(line.rstrip() for line in page.splitlines())+'\n',encoding='utf-8')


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


def focus(key, name='flip'):
    script = source(key)
    function = next(node for node in ast.parse(script).body if isinstance(node, ast.FunctionDef) and node.name==name)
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
    game=run('wave')[1]
    states=list(product([False,True], repeat=7))
    ids={state:i for i,state in enumerate(states)}
    table=[dict(text=game['stage'](row), hands=sum(row),
                steps=[game['crowd'](row,beat) for beat in (0,1)],
                moves=[] if all(row) else [ids[tuple(game['flip'](row,i))] for i in range(1,8)])
           for row in states]
    # Only the speaker level depends on the number of raised hands.
    lights=[[game['concert']([True]*n+[False]*(7-n),beat)[:4] for beat in range(12)] for n in range(8)]
    beams=[game['lights'](beat) for beat in range(12)]
    frames=[game['encore'](beat) for beat in range(40)]
    keys=''.join(f'<button type="button" data-seat="{i}">{i}</button>' for i in range(1,8))
    return ('<div class="audience"><div class="gig-status"><strong>DJ NEKO</strong><span data-score aria-live="polite"></span></div>'
            +'<pre class="terminal" data-no-copy data-wave></pre><div class="seats">'+keys+'</div></div>'
            +'<div class="wave-tools"><button data-undo type="button">↶ '+b('1手戻す','Undo')+'</button>'
            +'<button data-again type="button">↺ '+b('リセット','Reset')+'</button>'
            +'<button data-solve type="button">▶ '+b('解き方を見る','Show solution')+'</button></div>'
            +payload('wave-board',dict(states=table,solution=INPUTS['wave'][0],frames=frames,lights=lights,beams=beams)))


def plot(key,case):
    path=plot_path(key,case)
    report=run(key,case)[1]
    if key=='chat':
        alt=output(key,case).splitlines()[-2]
    elif key=='weather':
        alt=' · '.join(line for line in output(key,case).splitlines() if line.startswith('20'))
    elif case==2:
        alt=' · '.join(output(key,case).splitlines()[2:])
    else:
        alt=', '.join(f"{report['names'][city]} {unlocked} ({100*unlocked/total:.1f}%)" for city,unlocked,total in report['data'])
    return f'<a class="chart-img chart-{key}" href="{path}" target="_blank" rel="noopener"><img src="{path}" alt="{escape(alt)}"></a>'


def choices(attr,options):
    buttons=''.join(f'<button type="button" data-{attr}="{i}" aria-pressed="{str(i==0).lower()}">{b(ja,en)}</button>'
                    for i,(ja,en) in enumerate(options))
    return f'<div class="settings">{buttons}</div>'


def map_panel():
    return ('<iframe class="bike-map" data-map="bike_map.html" title="千葉県 5市 · Bike thefts by city"></iframe>'
            +'<div class="map-key">'+b('市の代表点。青は台数、赤は無施錠率70％以上、緑は70％未満。','City markers. Blue shows counts. Red ≥70% unlocked, green <70%.')
            +'<a href="bike_map.html" target="_blank" rel="noopener">'+b('大きく見る','Full map')+'</a></div>')


def demo(key):
    if key=='wave':
        return puzzle()
    if key=='weather':
        controls=('<div class="forecast-choices">'+choices('city',[('柏','Kashiwa'),('札幌','Sapporo'),('那覇','Naha')])
                  +choices('plan',[('撮影','Film'),('ラン','Run')])+'</div>')
    else:
        controls=choices('case',OPTIONS[key])
    results=[]
    for i in range(len(INPUTS[key])):
        lines=output(key,i).splitlines()
        if key=='chat':
            # Show the chosen task, then its impact on total estimated minutes.
            first=lines.index('> '+INPUTS[key][i][3])
            summary=lines[first+1:first+3]+['',lines[first+4],lines[-2]]
            result='<pre class="terminal" data-no-copy>'+escape('\n'.join(summary))+'</pre>'
        elif key=='bike':
            text=lines[2] if i<2 else '　'.join(line for line in lines[2:] if line.startswith(('流山市','松戸市')))
            result='<pre class="terminal" data-no-copy>'+escape(text)+'</pre>'
        else:
            result='<div class="weather-pick">'+escape(lines[-2])+'</div>'
        results.append(result+plot(key,i))
    if key=='bike':
        results.append(map_panel())
    slides=''.join(f'<div class="result-{key}" data-result="{i}"{"" if i==0 else " hidden"}>{item}</div>'
                   for i,item in enumerate(results))
    credit=('<small class="forecast-date"><a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a> · '
            +b('2026年12月17日の保存予報','Forecast saved Dec 17, 2026')+'</small>') if key=='weather' else ''
    return controls+'<div aria-live="polite">'+slides+'</div>'+credit


def apps(py):
    tabs,panels=[],[]
    for key,(ja,en,weeks,guide,tip,_,_) in EXAMPLES.items():
        tabs.append(f'<button type="button" data-pick="{key}" aria-controls="app-{key}" aria-pressed="{str(not tabs).lower()}">{key}.py</button>')
        buttons,sources=[],[]
        for j,e,name in PARTS[key]+[('全コード','Full','full')]:
            active=not buttons
            part='plot' if name in ('progress','draw','chart') else name
            buttons.append(f'<button type="button" data-part="{part}" aria-pressed="{str(active).lower()}">{b(j,e)}</button>')
            code=source(key) if name=='full' else focus(key,name)
            sources.append(f'<div data-source="{part}"{"" if active else " hidden"}>'+py(code)+'</div>')
        help_link=''
        if key in CHARTS:
            help_link='<a class="plot-link" target="_blank" rel="noopener" href="challenge.html#matplotlib">'+b('環境設定','Setup')+'</a>'
        panels.append(f'''<div id="app-{key}" class="lab-panel"{"" if not panels else " hidden"}>
          <div class="script">
            <div class="script-nav settings">{''.join(buttons)}{download(key)}</div>
            {''.join(sources)}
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
        visible=demo(key) if key!='wave' else ''
        link=f'<a target="_blank" rel="noopener" href="lecture.html?slide=15&amp;demo={key}">'+b('スライドで試す','Try on slide 15')+'</a>'
        log=output(key).rstrip()
        if key=='wave':
            visible='<pre class="terminal encore-log" data-no-copy>'+escape('\n'.join(log.splitlines()[-13:]))+'</pre>'
        items.append(f'''<details class="script-example"><summary>{key}.py　{b(ja,en)}</summary>
        <div class="folio">WEEKS &nbsp; {weeks}</div><p class="sub">{b(guide,tip)}</p>
        <div class="end-links">{download(key)}{link}</div>{commands(key)}<p class="sub">{b(j,e)}</p>
        <div class="work-example">{visible}</div>
        <details class="script-view"><summary>{b('全コードを見る','Full Python script')}</summary>{py(source(key))}</details>
        <details class="script-view"><summary>{b('入出力の例','Terminal example')}</summary><pre class="terminal" data-no-copy>{escape(log)}</pre></details></details>''')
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
