"""Verify saved outputs, portable scripts, download bundles and timer behavior."""
from pathlib import Path
import os
import ast, contextlib, csv, html, importlib.util, io, json, re, runpy, subprocess, sys, tempfile, time, types, zipfile
from unittest.mock import patch

os.environ['MPLBACKEND']='Agg'
chart_notice='グラフを使うには matplotlib を追加してください。\n'
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from weather_hackathon import execute_cell
@contextlib.contextmanager
def practice_folder(folder):
    if folder.name != "week-11":
        yield folder
        return
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        for name in ("astronaut.png", "reitaku.jpg", "detected-boxes.csv", "yunet.onnx"):
            (work/name).write_bytes((folder/name).read_bytes())
        yield work


has_opencv = importlib.util.find_spec("cv2") is not None
cells_run=0
for week in range(9,15):
    folder=ROOT/f'weeks/week-{week:02}'
    nb=json.loads((folder/'practice.ipynb').read_text())
    if week == 11:
        download=folder/'practice-v2.ipynb'
        assert download.read_bytes()==(folder/'practice.ipynb').read_bytes()
        nb=json.loads(download.read_text())
        preview=json.loads((folder/'practice-preview.ipynb').read_text())
        code_cells=[cell for cell in nb['cells'] if cell['cell_type']=='code']
        assert ''.join(code_cells[0]['source'])=='%pip install "opencv-python>=4.8,<5"'
        assert all(cell['outputs']==[] and cell['execution_count'] is None for cell in code_cells)
        assert [cell['source'] for cell in nb['cells']]==[cell['source'] for cell in preview['cells']]
        assert any('image/jpeg' in output.get('data', {}) for cell in preview['cells'] for output in cell.get('outputs', []))
        nb=preview
    scope={}
    with practice_folder(folder) as work:
        for cell in nb['cells']:
            if cell['cell_type']!='code':continue
            tags = cell.get('metadata', {}).get('tags', [])
            if 'install' in tags or ('opencv' in tags and not has_opencv):
                continue
            source=''.join(cell['source']);stream=io.StringIO()
            if 'example_input' in cell.get('metadata',{}):
                answers=iter(cell['metadata']['example_input'])
                def typed(prompt):
                    answer=next(answers)
                    print(prompt+answer)
                    return answer
                scope['input']=typed
            elif 'interactive' in cell.get('metadata',{}).get('tags',[]):
                answers=iter(['show','warmer','quit'])
                scope['input']=lambda prompt:next(answers)
            rich=[]
            if 'notebook-display' in cell.get('metadata',{}).get('tags',[]):
                scope['HTML']=lambda value:value
                scope['display']=rich.append
            source=source.replace('from IPython.display import HTML, display\n','')
            value=None
            with contextlib.redirect_stdout(stream),contextlib.chdir(work):
                if week==9:
                    printed,value=execute_cell(source,scope)
                    stream.write(printed)
                else:exec(source,scope)
            saved_values=[o['data']['text/plain'] for o in cell['outputs'] if o['output_type']=='execute_result']
            if week==9:assert saved_values==([] if value is None else [repr(value)]),(source,saved_values,value)
            expected_html=[o['data']['text/html'] for o in cell.get('outputs',[]) if o.get('data',{}).get('text/html')]
            if expected_html:assert rich[-1]==expected_html[-1]

            saved=''.join(''.join(o.get('text','')) for o in cell['outputs'])
            if saved:assert stream.getvalue().replace(chart_notice,"")==saved,(week,source)
            cells_run+=1
        if week == 11 and has_opencv:
            assert (work/"result.jpg").stat().st_size > 0
    with zipfile.ZipFile(folder/'starter-files.zip') as pack:
        assert pack.testzip() is None
        assert all(name.startswith(f'week-{week:02}/') and '..' not in name for name in pack.namelist())
        if week==11:assert pack.read('week-11/practice-v2.ipynb')==(folder/'practice-v2.ipynb').read_bytes()
        if week==10:
            assert set(pack.namelist())=={'week-10/'+n for n in ('cat.py','cats.py','tiny.py','spinner.py','dot.py','emoji.py','draw.py','train.py','route.py','rain.py','skyline.py','signal.py','launch.py')}
            for name in pack.namelist():
                assert pack.read(name)==(ROOT/'weeks'/name).read_bytes()
        if week==12:
            for name in ('chat.py','bike.py','wave.py','weather.py','challenge-starter.ipynb','practice.ipynb'):
                assert pack.read('week-12/'+name)==(folder/name).read_bytes()

# Validate the printed city summaries against the original Week 8 file.
with (ROOT/'weeks/week-08/bike.csv').open(encoding="cp932", newline="") as datafile:
    thefts=list(csv.DictReader(datafile))
with contextlib.redirect_stdout(io.StringIO()), patch('builtins.input',return_value='1'):
    report=runpy.run_path(str(ROOT/'weeks/week-12/bike.py'))
for city,unlocked,total in report['data']:
    records=[row for row in thefts if row['市区町村（発生地）']==city]
    assert total==len(records) and unlocked==sum(row['施錠関係']=='施錠せず' for row in records)

    assert report['hours'][city]==[sum(r['発生時（始期）']==f'{h:02}' for r in records) for h in range(24)]

# All four Week 12 examples accept terminal input. Matplotlib is optional.
import project_demos as demos
project_folder=ROOT/'weeks/week-12'
def example(name,values):
    with contextlib.redirect_stdout(io.StringIO()) as log, patch('builtins.input',side_effect=values):
        result=runpy.run_path(str(project_folder/(name+'.py')))
    return result,log.getvalue()
for key,cases in demos.INPUTS.items():
    for i,answers in enumerate(cases):
        printed=subprocess.check_output([sys.executable,'-X','utf8',str(project_folder/(key+'.py'))],
            input=('\n'.join(answers)+'\n').encode(),cwd=tempfile.gettempdir(),timeout=5)
        expected=demos.output(key,i)
        for answer in answers:
            expected=expected.replace('> '+answer+'\n','> ',1)
        assert printed.decode().replace('\r\n','\n').replace(chart_notice,'')==expected,key
        if key in demos.CHARTS:
            plain=subprocess.check_output([sys.executable,'-S','-X','utf8',str(project_folder/(key+'.py'))],
                input=('\n'.join(answers)+'\n').encode(),cwd=tempfile.gettempdir(),timeout=5).decode().replace('\r\n','\n')
            assert chart_notice in plain and plain.replace(chart_notice,'')==expected
            if importlib.util.find_spec('matplotlib'):
                assert demos.run(key,i)[2].startswith(b'\x89PNG')
assert [demos.run('bike',i)[1]['focus'] for i in (0,1)]==['松戸市','我孫子市']
for i,minutes in enumerate([5,20,45]):
    state=demos.run('chat',i)[1]
    assert len(state['done'])==1 and len(state['tasks'])==2
    assert state['done'][0][0]==minutes
    assert f"完了 {minutes}分 / 残り {70-minutes}分" in demos.output('chat',i)
assert '完了 0分 / 残り 0分' in example('chat',['進捗','q'])[1]
assert '残りゼロ' in example('chat',['英単語 5','完了','次は？','q'])[1]
assert 'まず課題' in example('chat',['完了','q'])[1]
assert example('chat',['無理','休憩','q'])[0]['energy']==2
assert report['ranking'](report['data'],'1')[0][1]=='松戸市'
assert report['ranking'](report['data'],'2')[0][1]=='我孫子市'
assert '1. 我孫子市  78.6%' in example('bike',['','2'])[1]
assert '流山市  7時台  30件' in demos.output('bike',2)
with tempfile.TemporaryDirectory() as directory, contextlib.chdir(directory):
    with patch.dict(sys.modules, {'folium':None}):
        assert 'folium が必要' in example('bike',['4'])[1]
    if importlib.util.find_spec('folium'):
        example('bike',['4'])
        page=Path('bike_map.html').read_text(encoding='utf-8')
        assert page.count('L.circleMarker(')==10 and 'maps.gsi.go.jp/development/ichiran.html' in page
        for city in report['hours']:assert city in page
for key,parts in demos.PARTS.items():
    for _,_,function in parts:
        assert re.search(r'#.*[あ-んァ-ン一-龯]',demos.focus(key,function)),(key,function)

game,_=example('wave',['0','8','1','u','q'])
assert not any(game['row']) and not game['history']
assert game['flip'](game['row'],1)==[True,True]+5*[False]
assert game['flip'](game['row'],7)==5*[False]+[True,True]
assert all(demos.run('wave')[1]['row'])
for n in range(1,8):
    assert game['flip'](game['flip'](game['row'],n),n)==game['row']
for beat in range(40):
    frame=game['encore'](beat)
    assert len(frame)==12 and all(len(line)==49 for line in frame)
assert all(example('wave',['6','r','1','4','7'])[0]['row'])

weather=demos.run('weather')[1]
pick=weather['pick_day']
assert all(len(days)==7 for days in weather['samples'].values())
assert pick(weather['days'],22,5)[0]=='2026-12-18' and pick(weather['days'],12,7)[0]=='2026-12-19'
assert pick([('rain',18,9,40,3),('ok',20,6,39,5)],18,5)[0]=='ok'
assert pick([('wind',18,12,0,6),('cold',2,-1,0,0)],18,5) is None
assert '屋内プラン' in demos.output('weather',2)
custom,log=example('weather',['1','3','自転車','abc','15.5','-2','5','q'])
assert custom['ideal']==15.5 and custom['wind_limit']==5 and '自転車' in log
with patch('urllib.request.urlopen',side_effect=OSError('offline')):
    log=example('weather',['Osaka','3','2','q'])[1]
    assert '取得できません' in log and '那覇' in log
snapshot=json.loads((ROOT/'weeks/week-07/weather-response.json').read_text())['daily']
snapshot['wind_speed_10m_max']=[None,3,4,5]
def response(data):
    return io.BytesIO(json.dumps(data).encode())
places=[dict(name='柏市',latitude=35.86224,longitude=139.97733)]
with patch('urllib.request.urlopen',side_effect=[response({}),response({'results':places}),response({'daily':snapshot})]) as request:
    result,log=example('weather',['unknown','柏市','0','','1','q'])
    assert '候補なし' in log and '最新予報' in log
    assert result['days'][0]==['2026-11-12',17.4,7.8,0,3]
    assert 'latitude=35.86224' in request.call_args.args[0]

# The visible trace must match the actual Python call-loop output.
lecture=(ROOT/'weeks/week-09/lecture.html').read_text()
flow=re.findall(r'data-slide data-ink-id="w9-fn-([^"]+)"',lecture)
assert len(flow)==26
assert flow[:6]==['recap','quiz','quiz-clock','quiz-save','mori-corner','open']
assert flow[-1]=='try'
assert flow[8:11]==['call','execution','argument']
assert flow[12:20]==['double','even','text-bar','pokemon','earthquakes','bikes','japan-age','week7']
assert 'data-seconds="600"' in lecture and 'Mori’s Corner' in lecture
assert re.findall(r'data-quake-count="(\d+)"',lecture)==['38','6','2']
assert all(sprite in lecture for sprite in ['sprites/pokemon/25.png','sprites/pokemon/shiny/25.png'])
assert '06:00</output>' in lecture
assert 'A: Without AI' in lecture and 'B: AI allowed' in lecture and 'submit once to UNIPA' in lecture
week9=(ROOT/'weeks/week-09/challenge.html').read_text()
homework=week9.split('id="homework"',1)[1]
assert 'Two processing steps' in homework and 'Three test cases' in homework
assert 'Stretch ideas (optional)' in homework and 'No API, pandas, or charting library is required' in homework
outline=json.loads((ROOT/'weeks/week-09/challenge-starter.ipynb').read_text())
assert any('Boundary or no-match case' in cell['source'] for cell in outline['cells'])
payload=json.loads(re.search(r'<script id="lesson-data" type="application/json">(.*?)</script>',lecture,re.S)[1])
nb=json.loads((ROOT/'weeks/week-09/practice.ipynb').read_text())
loop=next(c for c in nb['cells'] if c['cell_type']=='code' and '\nfor student in names:' in c['source'])
expected=ast.literal_eval(loop['outputs'][0]['data']['text/plain'])
assert [result for _,result in payload['nameTrace']]==expected

# Every displayed code example runs on its own and matches a notebook cell.
assert '使うデータを見る' not in lecture
notebook_sources={c['source'] for c in nb['cells'] if c['cell_type']=='code'}
for snippet in re.findall(r'<pre data-language="python"><code>(.*?)</code></pre>',lecture,re.S):
    snippet=html.unescape(snippet)
    assert snippet.startswith('# ') and snippet in notebook_sources
    execute_cell(snippet,{})

# Actual standalone Python must produce precisely the frames replayed in the browser.
ascii_folder=ROOT/'weeks/week-10'
ascii_deck=(ascii_folder/'lecture.html').read_text()
manifest=json.loads((ROOT/'tools/course-flow-manifest.json').read_text())
assert ascii_deck.count(' data-slide data-ink-id=')==next(w['slides'] for w in manifest if w['week']==10)
ascii_flow=re.findall(r'data-slide data-ink-id="w10-ascii-([^"]+)"',ascii_deck)
assert ascii_flow==['moriumi-corner','camera','save','run','cli-one',
                    'timer','try-timer-cli','timer-return','spinner','dot','emoji',
                    'character','try-alien','train-print','frame','loop','train','try-train','train-cli','cli-remix','ascii-color','challenge','share']
ascii_challenge=(ascii_folder/'challenge.html').read_text()
ascii_agenda=(ROOT/'content/weeks/10-systems.md').read_text()
ascii_payload=lambda page:json.loads(re.search(r'<script type="application/json" id="ascii-data">(.*?)</script>',page,re.S)[1])
for page in (ascii_deck,ascii_challenge,ascii_agenda):
    assert not re.search(r'budget_tool|student-menu|challenge-starter\.ipynb',page)
    assert '2026-12-03T12:00:00+09:00' in page
assert 'id="first-file"' in ascii_challenge and 'id="homework"' in ascii_challenge
corner_slide=ascii_deck.split('data-ink-id="w10-ascii-moriumi-corner"',1)[1].split('</section>',1)[0]
assert 'Moriumi’s Corner' in corner_slide and 'data-ascii-timer="600"' in corner_slide and '>10:00</output>' in corner_slide
assert '## Lecture Flow' not in ascii_agenda and '## In-Class Notebook' in ascii_agenda
assert '(weeks/week-10/lecture.html) {lecture}' in ascii_agenda
arcade_timer_slide=ascii_deck.split('data-ink-id="w10-ascii-challenge"',1)[1].split('</section>',1)[0]
assert ascii_deck.count('data-arcade-timer')==1 and '../week-07/hackathon.js?v=' in ascii_deck
assert re.findall(r'data-arcade-round="(\d+)"',arcade_timer_slide)==['1200','480','720']
assert arcade_timer_slide.count('data-arcade-clock')==1 and 'aria-current="step"' in arcade_timer_slide
assert '20 minutes: Solo build' in ascii_challenge
contents=re.search(r'<nav class="ascii-contents"[^>]*>(.*?)</nav>',ascii_challenge,re.S)[1]
anchors=re.findall(r'href="#([^"]+)"',contents)
assert anchors==['camera','first-file','examples','spinner','dot','emoji','train','route','tiny','rain','skyline','signal',
                 'launch','cli-challenge','make','feedback','showcase','homework']
assert all(ascii_challenge.count(f'id="{anchor}"')==1 for anchor in anchors)
camera_slide=ascii_deck.split('data-ink-id="w10-ascii-camera"',1)[1].split('</section>',1)[0]
camera_sample=subprocess.check_output([sys.executable,str(ascii_folder/'camera.py'),'--preview'],text=True,timeout=4).strip('\n')
assert len(camera_sample.splitlines())>=10 and len(set(camera_sample))>=6
assert html.escape(camera_sample) in camera_slide and 'python3 camera.py' in camera_slide
camera_opening_commands=html.unescape(re.search(r'<pre data-language="shell"><code>(.*?)</code></pre>',camera_slide,re.S)[1])
assert camera_opening_commands.splitlines()==[
    'python3 camera.py','python3 camera.py --color','python3 camera.py --width 160',
    'python3 camera.py --color --width 160','python3 camera.py --chars "~=-*:"',
]
assert 'Sample output (no camera)' in camera_slide and 'challenge.html#camera' in camera_slide
assert '<code>--width 160</code> means <strong>160 ASCII characters per row</strong>, not pixels.' in camera_slide
assert '<code>--width 160</code> は、<strong>ASCII文字を1行に160文字</strong>並べる指定。ピクセル数ではない。' in camera_slide
assert 'glyphs with less ink for darker areas' in camera_slide
assert 'href="camera.py" download="camera.py"' in ascii_challenge and 'python3 camera.py --demo' in ascii_challenge
assert 'viewer.html?file=weeks%2Fweek-10%2Fcamera.py&amp;title=camera.py&amp;return=weeks%2Fweek-10%2Fchallenge.html%23camera' in ascii_challenge
assert 'python3 camera.py --color' in ascii_challenge and 'python3 camera.py --demo --color' in ascii_challenge
assert 'python3 camera.py --width 160' in ascii_challenge and 'python3 camera.py --color --width 160' in ascii_challenge
assert 'python3 camera.py --chars &quot;~=-*:&quot;' in ascii_challenge and 'display font' in ascii_challenge
assert 'First-time setup on Windows' in ascii_challenge
assert r'.\.camera-env\Scripts\python.exe camera.py --demo --color --width 160 --seconds 3' in ascii_challenge
camera_command=[sys.executable,str(ascii_folder/'camera.py')]
camera_help=subprocess.check_output([*camera_command,'--help'],text=True,timeout=4)
assert all(flag in camera_help for flag in ('--color','--width','--chars')) and camera_help.isascii()
camera_detailed=subprocess.check_output([*camera_command,'--preview','--width','160'],text=True,timeout=4)
assert len(camera_detailed.splitlines())==63 and max(map(len,camera_detailed.splitlines()))>100
assert camera_detailed.isascii() and len(set(camera_detailed)-{'\n',' '})>=14
camera_module=runpy.run_path(camera_command[1])
ramp=camera_module['RAMP']
levels={camera_module['level_index'](value) for value in range(256)}
assert ramp.isascii() and len(ramp)==len(set(ramp))==26 and levels==set(range(len(ramp)))
for bad_chars in ('','●','a\tb','a'*96):
    invalid_chars=subprocess.run([*camera_command,'--preview','--chars',bad_chars],capture_output=True,text=True,timeout=4)
    assert invalid_chars.returncode==2 and 'printable ASCII characters' in invalid_chars.stderr
if importlib.util.find_spec('cv2') and importlib.util.find_spec('numpy'):
    import cv2
    import numpy as np
    custom_chars='~=-*:'
    ordered,bank=camera_module['glyph_bank'](cv2,np,custom_chars)
    assert sorted(ordered)==sorted(custom_chars) and ordered!=custom_chars
    ink=bank.sum(axis=(1,2))
    assert np.all(ink[:-1]<=ink[1:])
    preview_args=[*camera_command,'--preview','--width','160','--chars']
    custom_preview=subprocess.check_output([*preview_args,custom_chars],text=True,timeout=4)
    assert set(custom_preview)-{'\n'}<=set(custom_chars) and len(custom_preview.splitlines())==63
    assert custom_preview==camera_module['preview'](160,ordered)+'\n'
    assert custom_preview==subprocess.check_output([*preview_args,custom_chars[::-1]],text=True,timeout=4)
    sample_frame=np.zeros((16,32,3),dtype=np.uint8)
    sample_frame[:,16:]=255
    grid,pixels=camera_module['camera_grid'](sample_frame,cv2,np,24,len(bank))
    assert list(grid[0])==[len(bank)-1]*12+[0]*12
    assert camera_module['render_grid'](grid,bank,np,pixels).shape==(grid.shape[0]*18,240,3)
camera_opens=[]
camera_releases=[]
fake_frame=types.SimpleNamespace(size=1)
class FakeCameraCapture:
    def open(self,device,backend):
        self.backend=backend
        camera_opens.append((device,backend))
        return True
    def read(self):
        return (False,None) if self.backend==700 else (True,fake_frame)
    def release(self):
        camera_releases.append(self.backend)
fake_cv=types.SimpleNamespace(CAP_ANY=0,CAP_DSHOW=700,CAP_MSMF=1400,
                              VideoCapture=FakeCameraCapture,error=RuntimeError)
open_camera=camera_module['open_camera']
capture,frame=open_camera(1,fake_cv,platform='win32')
assert camera_opens==[(1,700),(1,1400)] and camera_releases==[700]
assert capture.backend==1400 and frame is fake_frame
capture.release()
capture,frame=open_camera(0,fake_cv,platform='darwin')
assert camera_opens[-1]==(0,0) and frame is fake_frame
capture.release()
invalid_width=subprocess.run([*camera_command,'--preview','--width','193'],capture_output=True,text=True,timeout=4)
assert invalid_width.returncode==2 and 'between 24 and 192' in invalid_width.stderr
assert 'id="cli-challenge"' in ascii_challenge and '(weeks/week-10/challenge.html#cli-challenge) {support}' in ascii_agenda
cats_script=ascii_folder/'cats.py'
one_arg_slide=ascii_deck.split('data-ink-id="w10-ascii-cli-one"',1)[1].split('</section>',1)[0]
one_arg_commands=html.unescape(re.search(r'<pre data-language="shell"><code>(.*?)</code></pre>',one_arg_slide,re.S)[1])
one_arg_output=html.unescape(re.search(r'<pre class="lesson-output"[^>]*>(.*?)</pre>',one_arg_slide,re.S)[1])
assert one_arg_commands=='python3 cats.py 3\npython3 cats.py 6'
assert all(html.escape(cats_script.read_text().rstrip()) in page for page in (one_arg_slide,ascii_challenge))
assert [
    subprocess.check_output([sys.executable,str(cats_script),count],text=True,timeout=3).rstrip()
    for count in ('3','6')
]==one_arg_output.splitlines()==[' '.join(['=^.^=']*n) for n in (3,6)]
assert f'<pre class="ascii-hello-output">{html.escape(one_arg_output)}</pre>' in ascii_challenge
remix_slide=ascii_deck.split('data-ink-id="w10-ascii-cli-remix"',1)[1].split('</section>',1)[0]
for page in (remix_slide,ascii_challenge):
    assert 'python3 my_animation.py 6\npython3 my_animation.py 12' in page
    assert 'Run it twice, changing only the argument' in page
    assert 'int(argv[1])' in page and 'float(argv[1])' in page
draw_script=ascii_folder/'draw.py'
assert html.escape(draw_script.read_text().rstrip()) in ascii_challenge
run_draw=lambda *args: subprocess.check_output([sys.executable,str(draw_script),*args],text=True,timeout=3)
assert run_draw('.', '0')+run_draw('*', '4')=='.\n    *\n'
assert run_draw('@', '0')=='@\n' and run_draw('@', '6')=='      @\n'
assert run_draw().startswith('Usage:') and run_draw('@', 'x').startswith('Usage:')
homework_section=ascii_challenge.split('id="homework"',1)[1].split('</section>',1)[0]
for section in (homework_section,ascii_agenda.split('## Take-Home Assignment',1)[1]):
    assert 'at least one function parameter' in section and 'two values for that same parameter' in section
    assert 'Homework is individual' in section and 'yoh_ascii.py' in section and 'UNIPA' in section
assert 'Call your function in a for loop' in homework_section
for page in (ascii_deck,ascii_challenge):
    assert 'Make a short ASCII piece on your own' in page and 'small remix of <code>dot.py</code>' in page
    assert 'In teams of three, everyone runs their own script' in page and 'Improve just that one script' in page
    assert 'Work on one laptop' in page
    assert 'One minute per team. Run the same script twice' in page and 'two values for the same argument' in page
    assert 'python3 arcade.py 6\npython3 arcade.py 12' in page and 'Homework is individual' in page
    assert '10 minutes: Try it with a partner' not in page
lecture_demos=ascii_payload(ascii_deck)
guide_demos=ascii_payload(ascii_challenge)
assert set(lecture_demos)=={'spinner','dot','emoji','train','train-short','train-slow','countdown','countdown-return'}
assert all(value==guide_demos[key] for key,value in lecture_demos.items() if key in guide_demos)
countdown_preview=lecture_demos['countdown']
countdown_return_preview=lecture_demos['countdown-return']
def slide_python(key):
    slide=ascii_deck.split(f'data-ink-id="w10-ascii-{key}"',1)[1].split('</section>',1)[0]
    return html.unescape(re.search(r'<pre data-language="python"><code>(.*?)</code></pre>',slide,re.S)[1])
draw_slide=ascii_deck.split('data-ink-id="w10-ascii-character"',1)[1].split('</section>',1)[0]
draw_example=subprocess.check_output([sys.executable,'-c',slide_python('character')],text=True,timeout=3)
assert draw_example=='.\n    .\n    *\n' and html.escape(draw_example) in draw_slide
alien_slide=ascii_deck.split('data-ink-id="w10-ascii-try-alien"',1)[1].split('</section>',1)[0]
alien_starter,alien_solution=map(html.unescape,re.findall(r'<pre data-language="python"><code>(.*?)</code></pre>',alien_slide,re.S))
alien_example=subprocess.check_output([sys.executable,'-c',alien_solution],text=True,timeout=3)
assert alien_starter.endswith('print(draw("^   ^", 2))')
assert alien_solution==alien_starter+'\nprint(draw("(o o)", 2))\nprint(draw("---", 3))'
assert alien_example.splitlines()==['  ^   ^','  (o o)','   ---']
assert html.escape(alien_example.rstrip('\n')) in alien_slide
assert 'Hint' in alien_slide and 'One solution' in alien_slide and '<details open' not in alien_slide
printed_train=subprocess.check_output([sys.executable,'-c',slide_python('loop')],text=True,timeout=3).splitlines()
assert len(printed_train)==4 and printed_train==lecture_demos['train']['frames'][0:10:3]
single_train_slide=ascii_deck.split('data-ink-id="w10-ascii-train-print"',1)[1].split('</section>',1)[0]
single_source=slide_python('train-print')
train_assignment=f'train = "{printed_train[0]}"'
assert single_source==f'{train_assignment}\nprint(train)'
single_train=subprocess.check_output([sys.executable,'-c',single_source],text=True,timeout=3)
assert single_train==printed_train[0]+'\n' and html.escape(single_train) in single_train_slide
position_slide=ascii_deck.split('data-ink-id="w10-ascii-frame"',1)[1].split('</section>',1)[0]
position_source=slide_python('frame')
assert position_source.endswith('print(train_frame(0))\nprint(train_frame(6))') and '\nfor ' not in position_source
for key in ('frame','loop','train'):
    assert train_assignment in slide_python(key) and 'return " " * position + train' in slide_python(key)
positioned_train=subprocess.check_output([sys.executable,'-c',position_source],text=True,timeout=3)
assert positioned_train==single_train+'      '+single_train and html.escape(positioned_train) in position_slide
assert ascii_deck.count('data-ascii-demo="train"')==1
train_slide=ascii_deck.split('data-ink-id="w10-ascii-train"',1)[1].split('</section>',1)[0]
assert re.findall(r'data-ascii-variant="([^"]+)"',train_slide)==['train','train-short','train-slow']
train_cli_slide=ascii_deck.split('data-ink-id="w10-ascii-train-cli"',1)[1].split('</section>',1)[0]
train_cli_commands=html.unescape(re.search(r'<pre data-language="shell"><code>(.*?)</code></pre>',train_cli_slide,re.S)[1])
train_edits=[line for line in slide_python('train-cli').splitlines() if line and not line.startswith('#')]
assert train_edits==['from sys import argv','steps = int(argv[1])','delay = float(argv[2])','animate_train(steps, delay)']
train_cli_source='\n'.join([train_edits[0],slide_python('train').rsplit('\n',1)[0],*train_edits[1:]])
assert train_cli_commands=='python3 my_train.py 8 0.24'
train_challenge_slide=ascii_deck.split('data-ink-id="w10-ascii-try-train"',1)[1].split('</section>',1)[0]
assert 'python3 my_train.py 8 0.12\npython3 my_train.py 8 0.24\npython3 my_train.py 12 0.24' in train_challenge_slide
for count,delay in ((8,0.12),(8,0.24),(12,0.24)):
    stream=io.StringIO()
    with patch.object(sys,'argv',['my_train.py',str(count),str(delay)]), patch.object(time,'sleep') as wait, contextlib.redirect_stdout(stream):
        exec(train_cli_source,{})
    assert stream.getvalue()=='\r'+'\r'.join(lecture_demos['train']['frames'][:count])+'\n'
    assert [call.args for call in wait.call_args_list]==[(delay,)]*count
timer_slide=ascii_deck.split('data-ink-id="w10-ascii-timer"',1)[1].split('</section>',1)[0]
countdown_code=html.unescape(re.search(r'<pre data-language="python"><code>(.*?)</code></pre>',timer_slide,re.S)[1])
countdown_result=subprocess.check_output([sys.executable,'-c',countdown_code],text=True,timeout=5)
assert countdown_result=='3\n2\n1\nGO!\n'
assert countdown_preview=={'frames':['3','3\n2','3\n2\n1',countdown_result.rstrip('\n')],'delay':1000}
return_slide=ascii_deck.split('data-ink-id="w10-ascii-timer-return"',1)[1].split('</section>',1)[0]
return_code=html.unescape(re.search(r'<pre data-language="python"><code>(.*?)</code></pre>',return_slide,re.S)[1])
return_result=subprocess.check_output([sys.executable,'-c',return_code],timeout=5)
assert return_result==b'\r3\r2\r1\rGO!\n'
assert countdown_return_preview=={'frames':return_result.decode().strip('\r\n').split('\r'),'delay':1000}
assert 'data-ascii-demo="countdown-return"' in return_slide
def practice_solution(key):
    slide=ascii_deck.split(f'data-ink-id="w10-ascii-{key}"',1)[1].split('</section>',1)[0]
    assert '<details><summary>' in slide and '<details open' not in slide
    assert 'Hint' in slide and 'One solution' in slide
    return html.unescape(re.search(r'<pre data-language="python"><code>(.*?)</code></pre>',slide,re.S)[1])
assert practice_solution('try-train')==slide_python('train-cli')
color_slide=ascii_deck.split('data-ink-id="w10-ascii-ascii-color"',1)[1].split('</section>',1)[0]
assert subprocess.check_output([sys.executable,'-c',slide_python('ascii-color')],timeout=3)==b'\x1b[31m* * *\x1b[0m\n'
assert '<pre class="lesson-output" hidden aria-live="polite">* * *\n</pre>' in color_slide and '[32m' in color_slide
timer_cli_slide=ascii_deck.split('data-ink-id="w10-ascii-try-timer-cli"',1)[1].split('</section>',1)[0]
assert 'python3 time.py 2\npython3 time.py 0.2' in timer_cli_slide
assert '<code>int("0.2")</code> raises <code>ValueError</code>' in timer_cli_slide
assert '<code>float("0.2")</code> converts it to the number <code>0.2</code>' in timer_cli_slide
timer_cli_solution=practice_solution('try-timer-cli')
for argument,delay in (('2',2.0),('0.2',0.2)):
    stream=io.StringIO()
    with patch.object(sys,'argv',['time.py',argument]), patch.object(time,'sleep') as wait, contextlib.redirect_stdout(stream):
        exec(timer_cli_solution,{})
    assert stream.getvalue()==countdown_result and [call.args for call in wait.call_args_list]==[(delay,)]*3
clear='\x1b[2J\x1b[H'
assert 'challenge.html#examples' in arcade_timer_slide
assert 'data-ascii-play="200"' in timer_slide and 'data-ascii-play="1000"' in timer_slide
for name,separator,frame_count in [('tiny',clear,12),('spinner','\r',12),('dot','\r',12),('emoji','\r',6),
                                   ('train','\r',18),('route',clear,3),('rain',clear,9),('signal',clear,4),('launch',clear,10)]:
    script=ascii_folder/(name+'.py')
    code=script.read_text().rstrip()
    assert html.escape(code) in ascii_challenge
    if name in lecture_demos:
        assert html.escape(code) in ascii_deck
    else:
        assert f'data-ascii-demo="{name}"' not in ascii_deck
    result=subprocess.check_output([sys.executable,str(script)],cwd=tempfile.gettempdir(),timeout=6)
    pictures=result.decode().split(separator)[1:]
    if separator=='\r':pictures[-1]=pictures[-1].rstrip('\n')
    assert pictures==guide_demos[name]['frames'] and len(pictures)==frame_count
    if name=='launch':
        assert 'READY' in pictures[0] and 'LIFTOFF' in pictures[1] and 'ORBIT REACHED' in pictures[-1]
        for picture in pictures:
            lines=picture.splitlines()
            center=len(lines[-1])//2
            nose=next(y for y,line in enumerate(lines) if '^' in line)
            assert [line.ljust(center+4)[center-3:center+4] for line in lines[nose:nose+5]]==[
                '   ^   ', '  / \\  ', '  |o|  ', ' /___\\ ', '   *   ',
            ]
    if name=='signal':
        assert all(frame.count('(*)')==1 for frame in pictures)
    if name=='route':
        assert [next(line[2:] for line in picture.splitlines() if line.startswith('> ')) for picture in pictures]==['Campus','Library','Station']
        assert all(picture.count('> ')==1 for picture in pictures)
    if name=='tiny':
        assert {'🙂','😮'}=={frame.splitlines()[-1][-1] for frame in pictures}
        assert [i for i,frame in enumerate(pictures) if frame.splitlines()[1].index('.')==7+i]==list(range(12))
    if name=='spinner':assert pictures==['|','/','-','\\']*3
    if name=='dot':assert pictures==[' '*i+'.' for i in range(12)]
    if name=='emoji':assert pictures==['🙂','😮','😄']*2
    assert len(set(pictures))>=3
variants=lecture_demos
train_code=(ascii_folder/'train.py').read_text().rstrip().rsplit('\n',1)[0]
for key,steps,delay in [('train-short',8,0.12),('train-slow',18,0.25)]:
    variant=subprocess.check_output([sys.executable,'-c',train_code+f'\nanimate_train({steps}, {delay})'],timeout=6)
    pictures=variant.decode().rstrip('\n').split('\r')[1:]
    assert variants[key]=={'frames':pictures,'delay':round(1000*delay)}
    assert pictures==variants['train']['frames'][:steps]
skyline=subprocess.check_output([sys.executable,str(ascii_folder/'skyline.py')],cwd=tempfile.gettempdir(),timeout=2).decode()
assert len(skyline.splitlines())==7 and skyline.count('[#]')==22
assert html.escape(skyline.rstrip('\n')) in ascii_challenge
cat_script=ascii_folder/'cat.py'
cat_prompt='How many cats? '
for count in (4,7):
    result=subprocess.run([sys.executable,str(cat_script)],input=f'{count}\n',
                          capture_output=True,check=True,text=True,timeout=3)
    assert result.stdout==cat_prompt+'=^.^= '*count+'\n'
cat_output=cat_prompt+'4\n'+' '.join(['=^.^=']*4)
for page in (ascii_deck,ascii_challenge):
    assert html.escape(cat_script.read_text().rstrip()) in page
    assert html.escape(cat_output) in page and 'python3 cat.py' in page and 'python cat.py' in page
    assert 'hello.py' not in page

with (ROOT/'weeks/week-11/detected-boxes.csv').open() as file:
    boxes=list(csv.DictReader(file))
assert boxes and all(0<=int(b['x'])<1200 and int(b['w'])>0 for b in boxes)

# Exercise Python GUI callback logic without opening a window.
real_tk=sys.modules.get('tkinter');sys.modules['tkinter']=types.ModuleType('tkinter')
model=types.ModuleType('click_model');exec((ROOT/'weeks/week-12/click_model.py').read_text(),model.__dict__)
sys.modules['click_model']=model
game=types.ModuleType('game_test');exec((ROOT/'weeks/week-12/click_game.py').read_text(),game.__dict__)
class FakeRoot:
    def __init__(self):self.jobs={};self.index=0
    def after(self,delay,callback):self.index+=1;self.jobs[self.index]=callback;return self.index
    def after_cancel(self,job):self.jobs.pop(job,None)
class FakeWidget:
    def config(self,**kwargs):self.values=kwargs
    def place(self,**kwargs):self.position=kwargs
    def place_forget(self):self.hidden=True
game.root=FakeRoot();game.status=FakeWidget();game.target=FakeWidget()
game.start();assert len(game.root.jobs)==1
game.start();assert len(game.root.jobs)==1
game.on_hit();assert game.score==1 and len(game.root.jobs)==1
game.seconds_left=1;game.root.jobs.clear();game.tick()
assert game.seconds_left==0 and game.timer is None and game.target.hidden
game.on_hit();assert game.score==1
if real_tk:sys.modules['tkinter']=real_tk
print(f'PASS: {cells_run} worked cells, 6 starter packs, portable CLI inputs, cached boxes and single-timer game callbacks.')
