"""Verify saved outputs, portable scripts, download bundles and timer behavior."""
from pathlib import Path
import ast, contextlib, csv, html, io, json, re, runpy, subprocess, sys, tempfile, types, zipfile

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from weather_hackathon import execute_cell
cells_run=0
for week in range(9,15):
    folder=ROOT/f'weeks/week-{week:02}'
    nb=json.loads((folder/'practice.ipynb').read_text())
    scope={}
    for cell in nb['cells']:
        if cell['cell_type']!='code':continue
        source=''.join(cell['source']);stream=io.StringIO()
        if 'interactive' in cell.get('metadata',{}).get('tags',[]):
            answers=iter(['show','warmer','quit'])
            scope['input']=lambda prompt:next(answers)
        rich=[]
        if 'notebook-display' in cell.get('metadata',{}).get('tags',[]):
            scope['HTML']=lambda value:value
            scope['display']=rich.append
        source=source.replace('from IPython.display import HTML, display\n','')
        value=None
        with contextlib.redirect_stdout(stream),contextlib.chdir(folder):
            if week==9:
                printed,value=execute_cell(source,scope)
                stream.write(printed)
            else:exec(source,scope)
        saved_values=[o['data']['text/plain'] for o in cell['outputs'] if o['output_type']=='execute_result']
        if week==9:assert saved_values==([] if value is None else [repr(value)]),(source,saved_values,value)
        expected_html=[o['data']['text/html'] for o in cell.get('outputs',[]) if o.get('data',{}).get('text/html')]
        if expected_html:assert rich[-1]==expected_html[-1]

        saved=''.join(''.join(o.get('text','')) for o in cell['outputs'])
        if saved:assert stream.getvalue()==saved,(week,source)
        cells_run+=1
    with zipfile.ZipFile(folder/'starter-files.zip') as pack:
        assert pack.testzip() is None
        assert all(name.startswith(f'week-{week:02}/') and '..' not in name for name in pack.namelist())
        if week==10:
            assert set(pack.namelist())=={'week-10/'+n for n in ('cat.py','cats.py','tiny.py','spinner.py','dot.py','emoji.py','draw.py','train.py','route.py','rain.py','skyline.py','signal.py','launch.py')}
            for name in pack.namelist():
                assert pack.read(name)==(ROOT/'weeks'/name).read_bytes()
        if week==12:assert f'week-{week:02}/click_model.py' in pack.namelist()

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
assert ascii_flow[:4]==['camera','save','run','cli-one']
assert ascii_flow[4:12]==['open','spinner','timer','timer-return','spaces','dot','emoji','try-pulse']
assert ascii_flow[12:28]==['character','frame','loop','train-return','try-stairs','train','parameters','try-train','route',
                         'cli-remix','cli-run','cli-code','cli-challenge','challenge','feedback','share']
ascii_challenge=(ascii_folder/'challenge.html').read_text()
ascii_agenda=(ROOT/'content/weeks/10-systems.md').read_text()
ascii_payload=lambda page:json.loads(re.search(r'<script type="application/json" id="ascii-data">(.*?)</script>',page,re.S)[1])
for page in (ascii_deck,ascii_challenge,ascii_agenda):
    assert not re.search(r'budget_tool|student-menu|challenge-starter\.ipynb',page)
    assert '2026-12-03T12:00:00+09:00' in page
assert 'id="first-file"' in ascii_challenge and 'id="homework"' in ascii_challenge
assert '40–60: solo build. 60–68: playtest in groups of three and pick one script. 68–80: team remix. 80–95: Arcade showcase.' in ascii_agenda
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
camera_opening_commands=re.search(r'<pre data-language="shell"><code>(.*?)</code></pre>',camera_slide,re.S)[1]
assert camera_opening_commands.splitlines()==[
    'python3 camera.py','python3 camera.py --color','python3 camera.py --width 160',
    'python3 camera.py --color --width 160',
]
assert 'Sample output (no camera)' in camera_slide and 'challenge.html#camera' in camera_slide
assert 'href="camera.py" download="camera.py"' in ascii_challenge and 'python3 camera.py --demo' in ascii_challenge
assert 'viewer.html?file=weeks%2Fweek-10%2Fcamera.py&amp;title=camera.py&amp;return=weeks%2Fweek-10%2Fchallenge.html%23camera' in ascii_challenge
assert 'python3 camera.py --color' in ascii_challenge and 'python3 camera.py --demo --color' in ascii_challenge
assert 'python3 camera.py --width 160' in ascii_challenge and 'python3 camera.py --color --width 160' in ascii_challenge
assert 'First-time setup on Windows' in ascii_challenge
assert r'.\.camera-env\Scripts\python.exe camera.py --demo --color --width 160 --seconds 3' in ascii_challenge
camera_command=[sys.executable,str(ascii_folder/'camera.py')]
camera_help=subprocess.check_output([*camera_command,'--help'],text=True,timeout=4)
assert '--color' in camera_help and '--width' in camera_help and camera_help.isascii()
camera_detailed=subprocess.check_output([*camera_command,'--preview','--width','160'],text=True,timeout=4)
assert len(camera_detailed.splitlines())==63 and max(map(len,camera_detailed.splitlines()))>100
assert camera_detailed.isascii() and len(set(camera_detailed)-{'\n',' '})>=14
camera_module=runpy.run_path(camera_command[1])
ramp=camera_module['RAMP']
levels={camera_module['level_index'](value) for value in range(256)}
assert ramp.isascii() and len(ramp)==len(set(ramp))==26 and levels==set(range(len(ramp)))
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
character_slide=ascii_deck.split('data-ink-id="w10-ascii-character"',1)[1].split('</section>',1)[0]
character_code=re.search(r'<pre data-language="python"><code>(.*?)</code></pre>',character_slide,re.S)[1]
character_result=re.search(r'<pre class="lesson-output"[^>]*>(.*?)</pre>',character_slide,re.S)[1]
assert subprocess.check_output([sys.executable,'-c',html.unescape(character_code)]).decode()==html.unescape(character_result)=='.\n    .\n    *\n'
assert 'id="cli-challenge"' in ascii_challenge and '35–40: command-line mini-challenge' in ascii_agenda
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
assert all(html.escape(draw_script.read_text().rstrip()) in page for page in (ascii_deck,ascii_challenge))
cli_slide=ascii_deck.split('data-ink-id="w10-ascii-cli-run"',1)[1].split('</section>',1)[0]
cli_commands=html.unescape(re.search(r'<pre data-language="shell"><code>(.*?)</code></pre>',cli_slide,re.S)[1])
assert cli_commands=='python3 draw.py "." 0\npython3 draw.py "*" 4'
cli_output=html.unescape(re.search(r'<pre class="lesson-output"[^>]*>(.*?)</pre>',cli_slide,re.S)[1])
run_draw=lambda *args: subprocess.check_output([sys.executable,str(draw_script),*args],text=True,timeout=3)
assert run_draw('.', '0')+run_draw('*', '4')==cli_output=='.\n    *\n'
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
    assert '<strong>8 min:</strong>' in page and '<strong>12 min:</strong>' in page
    assert 'One minute per team. Run the same script twice' in page and 'two values for the same argument' in page
    assert 'python3 arcade.py 6\npython3 arcade.py 12' in page and 'Homework is individual' in page
    assert '10 minutes: Try it with a partner' not in page
common_demos=ascii_payload(ascii_deck)
pulse_preview=common_demos.pop('pulse')
countdown_preview=common_demos.pop('countdown')
countdown_return_preview=common_demos.pop('countdown-return')
train_return_preview=common_demos.pop('train-return')
assert common_demos==ascii_payload(ascii_challenge)
def slide_python(key):
    slide=ascii_deck.split(f'data-ink-id="w10-ascii-{key}"',1)[1].split('</section>',1)[0]
    return html.unescape(re.search(r'<pre data-language="python"><code>(.*?)</code></pre>',slide,re.S)[1])
printed_train=subprocess.check_output([sys.executable,'-c',slide_python('loop')],text=True,timeout=3).splitlines()
moving_train=subprocess.check_output([sys.executable,'-c',slide_python('train-return')],timeout=4).decode()
assert len(printed_train)==4 and moving_train=='\r'+'\r'.join(printed_train)+'\n'
assert train_return_preview=={'frames':printed_train,'delay':500}
assert 'data-ascii-demo="train-return"' in ascii_deck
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
pulse_result=subprocess.check_output([sys.executable,'-c',practice_solution('try-pulse')],timeout=4).decode()
assert pulse_preview=={'frames':pulse_result.rstrip('\n').split('\r')[1:],'delay':300}
assert pulse_preview['frames']==['.','o','O']*2
assert subprocess.check_output([sys.executable,'-c',practice_solution('try-stairs')],timeout=3)==b'@\n   @\n      @\n'
assert re.findall(r'animate_train\((\d+), ([\d.]+)\)',practice_solution('try-train'))==[('8','0.12'),('8','0.24')]
assert '15–35: short demos with three coding pauses' in ascii_agenda
clear='\x1b[2J\x1b[H'
assert 'w10-ascii-skyline' in ascii_deck and 'w10-ascii-launch' in ascii_deck
assert 'data-ascii-play="200"' in timer_slide and 'data-ascii-play="1000"' in timer_slide
for name,separator,frame_count in [('tiny',clear,12),('spinner','\r',12),('dot','\r',12),('emoji','\r',6),
                                   ('train','\r',18),('route',clear,3),('rain',clear,9),('signal',clear,4),('launch',clear,10)]:
    script=ascii_folder/(name+'.py')
    code=script.read_text().rstrip()
    assert html.escape(code) in ascii_challenge
    assert (f'data-ascii-demo="{name}"' if name=='tiny' else html.escape('def flight_frame' if name=='launch' else code)) in ascii_deck
    result=subprocess.check_output([sys.executable,str(script)],cwd=tempfile.gettempdir(),timeout=6)
    pictures=result.decode().split(separator)[1:]
    if separator=='\r':pictures[-1]=pictures[-1].rstrip('\n')
    assert pictures==ascii_payload(ascii_deck)[name]['frames'] and len(pictures)==frame_count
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
variants=ascii_payload(ascii_deck)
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
