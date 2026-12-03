"""Build the Week 10 terminal lesson from its runnable Python examples."""
from pathlib import Path
from urllib.parse import urlencode
import html
import json
import re
import subprocess
import sys
import zipfile

VERSION = '20261203-train-two-arguments'
CHALLENGE_VERSION = '20261203-arcade-return'
RELEASE = '2026-12-03T12:00:00+09:00'
DUE = '2026-12-09'
SLIDES = ['moriumi-corner', 'camera', 'save', 'run', 'cli-one',
          'timer', 'try-timer-cli', 'timer-return', 'spinner', 'dot', 'emoji',
          'character', 'try-alien', 'train-print', 'frame', 'loop', 'train', 'try-train', 'train-cli', 'cli-remix',
          'ascii-color', 'challenge', 'share']
SCRIPTS = ['cat.py', 'cats.py', 'tiny.py', 'spinner.py', 'dot.py', 'emoji.py', 'draw.py', 'train.py', 'route.py', 'rain.py', 'skyline.py', 'signal.py', 'launch.py']
CAT_CLI_CALLS = ('3', '6')
TRAIN_CALLS = [('train', 18, 0.12), ('train-short', 8, 0.12), ('train-slow', 18, 0.25)]
SPEC = dict(title='ASCII Studio', title_ja='ASCIIスタジオ', date='2026-12-03', due=DUE, slides=SLIDES)
GOAL = (
    '.py ファイルを作り、ターミナルで実行。関数に渡す値を変えて、アニメーションを動かす。',
    'Create and run a .py file from the terminal, then change an animation by passing different values to a function.',
)
BRIEF = (
    'まず一人で短いASCII作品を作る。次に3人チームで1本を選んで改良し、コマンドラインの引数だけを変えて2回実行する。',
    'Build a short ASCII piece on your own. Then form a team of three, improve one script, and run it twice with different values for one command-line argument.',
)
CHARACTER_REQUIREMENT = (
    '関数の引数に少なくとも1つ、キャラクターの見た目・位置・動きが変わるものを作る。同じ引数に2通りの値を渡して、違いを見せる。',
    'Use at least one function parameter to control how your character looks, where it appears, or how it moves. Show the difference by passing two values for that same parameter.',
)
HOMEWORK_REQUIREMENTS = [
    ('1フレーム（または1行）の文字列を返す関数を作る。', 'Write a function that returns the text for one frame or row.'),
    ('for ループで関数を呼び出し、できたコマや行を表示する。', 'Call your function in a for loop and display the frames or rows.'),
    ('見どころを一つ作る。動画なら登場・点灯・到着など。静止画なら模様や形が切り替わる場所を作る。',
     'Give the audience one moment to notice: a character arrives, a sign lights up, or a still picture changes pattern at a chosen row.'),
    ('ターミナルで実行できて、自然に終了することを確かめる。追加パッケージは不要。',
     'Check that it runs in a terminal and ends on its own. No extra packages are needed.'),
]
HOMEWORK = (
    '宿題は個人提出。自分の作品を仕上げ、ファイル名の先頭に下の名前をローマ字で付けて UNIPA に提出（例：yoh_ascii.py）。'+CHARACTER_REQUIREMENT[0]+' 先頭のコメントに作品名・氏名・実行コマンド・どの値で何が変わるかを書く。Notebookは不要。',
    'Homework is individual. Polish your own script. Put your first name in Roman letters at the start of the filename (e.g., yoh_ascii.py), then submit it to UNIPA. '+CHARACTER_REQUIREMENT[1]+' In comments at the top, include your title, name, run command, and which value changes what. No notebook is needed.',
)
SAVE = (
    'VS Codeで作業フォルダを開き、<code>cat.py</code> を新規作成。3行を入力して保存する。',
    'Open your working folder in VS Code. Create <code>cat.py</code>, type these three lines, and save.',
)
RUN = (
    'VS Codeの「Terminal → New Terminal」を開き、<code>cat.py</code> を保存したフォルダで実行する。',
    'Open Terminal → New Terminal in VS Code. Run the command from the folder that contains <code>cat.py</code>.',
)
FIX = (
    '「ファイルが見つからない」？ macOSなら ls、Windowsなら dir で cat.py があるか確認。&gt;&gt;&gt; が出ていたら exit() でターミナルに戻る。Windowsで python が使えなければ py cat.py を試す。',
    'File not found? Use ls on macOS or dir on Windows to check for cat.py. If you see &gt;&gt;&gt;, type exit() to return to the terminal. If python is unavailable on Windows, try py cat.py.',
)
COMMANDS = '# macOS\npython3 cat.py\n\n# Windows\npython cat.py'
CAMERA_COMMAND = 'python3 camera.py'
CAMERA_CHARS = '--chars "~=-*:"'
CAMERA_OPTIONS = ('', ' --color', ' --width 160', ' --color --width 160', ' ' + CAMERA_CHARS)
CAMERA_SETUP = 'python3 -m venv .camera-env\nsource .camera-env/bin/activate\npython3 -m pip install "opencv-python<5"\npython3 camera.py'
WINDOWS_CAMERA_PYTHON = r'.\.camera-env\Scripts\python.exe'
WINDOWS_CAMERA_SETUP = '\n'.join([
    'python -m venv .camera-env',
    WINDOWS_CAMERA_PYTHON + ' -m pip install "opencv-python<5"',
    WINDOWS_CAMERA_PYTHON + ' camera.py --demo --color --width 160 --seconds 3',
    WINDOWS_CAMERA_PYTHON + ' camera.py --color --width 160',
])
CAT_TRY = (
    '最初は <code>4</code> を入力して Enter。もう一度実行して <code>7</code> を入力してみよう。',
    'Type <code>4</code> and press Enter. Run it again and try <code>7</code> without editing the file.',
)
CLI_WINDOWS = (
    'Windowsでは <code>python3</code> の代わりに <code>python</code> を使う。',
    'On Windows, use <code>python</code> in place of <code>python3</code>.',
)
CAT_CLI_HINT = (
    '<code>cats.py</code> として保存。<code>argv[1]</code> はファイル名の後ろに書いた最初の値。<code>int()</code> で整数にする。',
    'Save as <code>cats.py</code>. <code>argv[1]</code> reads the first value after the filename. <code>int()</code> turns it into a whole number.',
)
CAT_CLI_TRY = (
    '<code>input()</code> と違って、実行する前に数を渡す。コードは変えず、コマンドの数だけ変えてみよう。',
    'With <code>input()</code>, you type the number after the program starts. Here you put it in the command. Change the number and run again.',
)
CLI_REMIX_TITLE = ('2分：自分のアニメに引数を1つ', '2 minutes: One argument for your animation')
CLI_REMIX_PROMPT = (
    '自分のASCIIアニメを開く。引数を1つ足して、<strong>コマ数</strong>か<strong>速さ</strong>を変えられるようにする。自分の作品がまだなければ <code>dot.py</code> から始めよう。',
    'Open your own ASCII animation. Add one argument to control <strong>frame count</strong> or <strong>speed</strong>. If you don’t have a script yet, start with <code>dot.py</code>.',
)
CLI_REMIX_RUN = (
    '例はコマ数を変える場合。自分のファイル名に置き換え、コードは変えずに引数だけ変えて2回実行。何が変わった？',
    'This example changes the frame count. Use your own filename. Run it twice, changing only the argument. What changed?',
)
CLI_REMIX_HINT = (
    '<code>cats.py</code> と同じように <code>from sys import argv</code> を追加。コマ数なら <code>frames = int(argv[1])</code> を <code>range(frames)</code> に使う。速さなら <code>delay = float(argv[1])</code> を <code>sleep(delay)</code> に使い、<code>0.1</code> と <code>0.3</code> を試す。',
    'Start with <code>from sys import argv</code>, just like in <code>cats.py</code>. For frame count, read <code>frames = int(argv[1])</code> and use <code>range(frames)</code>. For speed, read <code>delay = float(argv[1])</code> and use <code>sleep(delay)</code>. Try <code>0.1</code> and <code>0.3</code> seconds.',
)
CLI_REMIX_COMMANDS = 'python3 my_animation.py 6\npython3 my_animation.py 12'
CLI_DRAW_TITLE = ('3分：記号と位置を変える', '3 minutes: Change the symbol and position')
CLI_CHALLENGE = [
    ('コードを <code>draw.py</code> として保存し、<code>python3 draw.py "@" 0</code> を実行する。',
     'Save the code as <code>draw.py</code> and run <code>python3 draw.py "@" 0</code>.'),
    ('コードはそのまま。コマンドの <code>0</code> だけを <code>6</code> に変える。どこに出るか予想してから実行。',
     'Keep the file the same. Change only <code>0</code> to <code>6</code> in the command. Predict where it will appear, then run it.'),
    ('次は位置を変えずに、記号だけを変える。',
     'Now change only the symbol and keep the position the same.'),
]
TRAIN_HINT = (
    r'<code>train_frame()</code> は絵を1コマ返す。<code>animate_train()</code> はループで表示し、<code>sleep(delay)</code> で待つ。<code>\r</code> と <code>end=""</code> で同じ行に上書きし、<code>flush=True</code> ですぐに表示する。',
    r'<code>train_frame()</code> returns one drawing. <code>animate_train()</code> loops, displays each drawing, and waits at <code>sleep(delay)</code>. <code>\r</code> and <code>end=""</code> reuse the same line; <code>flush=True</code> shows it immediately.',
)
PARAMETER_HINT = (
    '<code>steps</code> は <code>range(steps)</code> に渡すコマ数。<code>delay</code> は <code>sleep(delay)</code> に渡す秒数。ボタンを押す前に、変わるのは距離か速さか予想しよう。',
    '<code>steps</code> supplies the frame count to <code>range(steps)</code>. <code>delay</code> supplies seconds to <code>sleep(delay)</code>. Before clicking, predict what changes: distance or speed?',
)
ROUTE_HINT = (
    '<code>stops</code> は停留所のリスト。外側の <code>for</code> で次の停留所へ。関数内の <code>if</code> が、いまの停留所にだけ <code>&gt;</code> を付ける。リストに「Cafeteria」を足すと？',
    '<code>stops</code> is a list. The outer <code>for</code> moves to the next stop; the <code>if</code> inside the function marks only the current one with <code>&gt;</code>. What happens if you add “Cafeteria” to the list?',
)
SPIN_HINT = (
    r'<code>symbols * 3</code> で4つの記号を3周。<code>\r</code> で行の先頭に戻り、次の記号で上書きする。<code>end=""</code> は改行なし、<code>flush=True</code> は待つ前に表示。最後の <code>print()</code> だけが改行する。',
    r'<code>symbols * 3</code> cycles through the list three times. <code>\r</code> returns to the start of the line so the next symbol replaces the last one. <code>end=""</code> skips the newline. <code>flush=True</code> shows the symbol before the pause. The final <code>print()</code> adds a newline.',
)
TIME_HINT = (
    '<code>from time import sleep</code> で待つ関数を使える。<code>sleep(0.2)</code> はループの中で、表示するたびに0.2秒（200ミリ秒）待つ。0.8秒にすると、絵もコマ数も同じまま、動きが遅くなる。',
    '<code>from time import sleep</code> brings in the pause function. Inside the loop, <code>sleep(0.2)</code> waits 0.2 seconds (200 ms) after each print. At 0.8 seconds the frames stay the same, but the animation is slower.',
)
DOT_HINT = (
    '<code>position</code> が 0 から 11 へ増え、ドットの前の空白が1つずつ増える。<code>range(12)</code> はコマ数、<code>sleep(0.2)</code> はコマ間の待ち時間。',
    '<code>position</code> goes from 0 to 11, adding one blank before the dot each time. <code>range(12)</code> sets the number of frames. <code>sleep(0.2)</code> sets the pause between them.',
)
EMOJI_HINT = (
    '<code>faces</code> の順番を入れ替えると、表情の順番も変わる。位置はスピナーと同じく固定。絵文字が見えなければ、<code>":)"</code> などでも試せる。',
    'Reorder <code>faces</code> to change the sequence of expressions. Like the spinner, the face stays in one spot. If your terminal can’t display emoji, try <code>":)"</code>.',
)
TINY_HINT = (
    'スピナーは <code>| / - \\</code> を順番に出す。ドットは空白の数、絵文字はリストの何番目を選ぶかで変わる。絵文字はASCIIではなく、端末によって幅が違うことがある。',
    'The spinner cycles through <code>| / - \\</code>. Spaces move the dot, and a list supplies the faces. Emoji are Unicode and may take up different widths in different terminals.',
)
RAIN_HINT = (
    r'雨の行だけを変えて、屋根は固定。<code>\033[2J\033[H</code> はターミナルを消去して左上に戻す合図。複数行を描き直したいときだけ使う。',
    r'Change the rain while the roof stays still. <code>\033[2J\033[H</code> clears the terminal and moves the cursor to the top left. Use it only when you want to redraw several lines.',
)
SKYLINE_HINT = (
    '<code>level</code> は今描く段。ループは各ビルの高さを調べ、届くなら <code>[#]</code>、届かないなら空白にする。',
    '<code>level</code> is the row being drawn. For each building, the loop adds <code>[#]</code> if the building reaches that level, or spaces if it doesn’t.',
)
SIGNAL_HINT = (
    '位置は変えず、<code>active</code> と同じ行だけに <code>*</code> を表示する。リストの順番を変えると、何が変わる？',
    'Nothing moves across the screen. Only the row that matches <code>active</code> gets a <code>*</code>. What happens if you change the order of the states?',
)
LAUNCH_HINT = (
    '外側の <code>for step</code> が時間を進める。<code>flight_frame</code> の中の <code>for y</code> は一コマを上から1行ずつ描き、必要な行にだけロケットを重ねる。',
    'The outer <code>for step</code> advances time. Inside <code>flight_frame</code>, <code>for y</code> builds one frame top to bottom and overlays the rocket only on the rows it occupies.',
)
PITCHES = (
    'たとえば、終電の発車案内、3秒で変身するキャラクター、1軒だけ明かりがつく夜の街。テーマは自由。サンプルを使うなら文字を置き換えるだけでなく、変化のルールを一つ変える。',
    'Try a last-train departure board, a character that transforms on cue, or a skyline with one lit window. Your own idea is welcome. If you start from an example, change a rule that controls what we see.',
)
ARCADE_ROUNDS = [
    (20, ('個人制作', 'Solo build'),
     ('ターミナルで動く短いASCII作品を一人で作る。<code>dot.py</code> の小さな改造でもOK。チームに見せる前に一度実行する。',
      'Make a short ASCII piece on your own. A small remix of <code>dot.py</code> counts. Run it in the terminal before you join your team.')),
    (8, ('3人で試す', 'Team playtest'),
     ('3人チームで、全員が自分の作品を実行して見せる。「面白くできそう」と思う1本を選ぶ。',
      'In teams of three, everyone runs their own script. Pick the one you have the best idea for improving.')),
    (12, ('1本を改良', 'Team remix'),
     ('選んだ1本だけを改良する。速さやコマ数など、見てわかる変化をコマンドラインの引数1つで操作できるようにする。',
      'Improve just that one script. Use one command-line argument to control a visible change, such as speed or frame count.')),
]
ARCADE_TEAM_STEPS = [
    (f'<strong>{minutes}分：</strong> {ja}', f'<strong>{minutes} min:</strong> {en}')
    for minutes, _, (ja, en) in ARCADE_ROUNDS[1:]
]
ARCADE_TEAM_ROLES = (
    '1台のPCを使う。1人がコードを編集し、1人が引数を変えて2回テスト。もう1人は見せ方を考え、発表の準備をする。',
    'Work on one laptop. One person edits the script, one tests both argument values, and one decides how to show the change and prepares the demo.',
)
ARCADE_SHOW = (
    '1チーム1分。同じファイルをターミナルで2回実行し、同じ引数に違う値を渡す。実行の間にコードは編集せず、何が変わったか一言で説明する。',
    'One minute per team. Run the same script twice in the terminal with two values for the same argument. Change only the command, then explain what changed on screen.',
)
ARCADE_SHOW_EXAMPLE = (
    '例：引数がコマ数の場合。ファイル名と値はチームの作品に合わせる。',
    'Example: the argument controls frame count. Use your team’s filename and values.',
)
ARCADE_SHOW_COMMANDS = 'python3 arcade.py 6\npython3 arcade.py 12'
STRETCH = (
    '発展：背景と動くものを別々の関数で作る。位置が端に着いたら、台詞や次の場面を切り替える。',
    'Stretch: draw the background and moving object in separate functions, or switch the caption or scene when the object reaches an edge.',
)


def output(source, *, stdin=None):
    """Run a trusted example in a fresh interpreter and capture its stdout."""
    return subprocess.run([sys.executable, '-c', source], capture_output=True,
                          input=stdin, check=True, timeout=10).stdout.decode('utf-8')


def frames(source, separator, *, delay_seconds=None):
    """Keep the frame text and timing from the same code the students receive."""
    text = output(source)
    if delay_seconds is None:
        args = re.findall(r'^ +sleep\(([\d.]+)\)$', source, re.M)
        assert len(args) == 1
        delay_seconds = float(args[0])
    pictures = text.split(separator)[1:]
    if separator == '\r':
        pictures[-1] = pictures[-1].rstrip('\n')
    return {'frames': pictures, 'delay': round(delay_seconds * 1000)}


def build(root: Path, c):
    dest = root/'weeks/week-10'
    scripts = {name: (dest/name).read_text(encoding='utf-8').rstrip() for name in SCRIPTS}
    cat, cats_cli, tiny, spinner, dot, emoji, draw_cli, train, route, rain, skyline, signal, launch = scripts.values()
    cat_prompt = 'How many cats? '
    cat_answer = '4'
    # A terminal echoes what the student types. Piped input does not.
    cat_result = output(cat, stdin=(cat_answer+'\n').encode('utf-8'))
    assert cat_result.startswith(cat_prompt)
    cat_output = f'{cat_prompt}{cat_answer}\n{cat_result[len(cat_prompt):].rstrip()}\n'
    cats_commands = '\n'.join(f'python3 cats.py {count}' for count in CAT_CLI_CALLS)
    cats_output = '\n'.join(
        subprocess.check_output([sys.executable, str(dest/'cats.py'), count], text=True, timeout=3).rstrip()
        for count in CAT_CLI_CALLS
    )
    camera_preview = subprocess.check_output([sys.executable, str(dest/'camera.py'), '--preview'],
                                             text=True, timeout=6).strip('\n')
    train_body, default_call = train.rsplit('\n', 1)
    train_calls = [(name, f'animate_train({steps}, {delay})') for name, steps, delay in TRAIN_CALLS]
    assert default_call == train_calls[0][1]
    demos = {
        name: frames(train_body + '\n' + call, '\r', delay_seconds=delay)
        for (name, call), (_, _, delay) in zip(train_calls, TRAIN_CALLS)
    }
    demos.update(route=frames(route, '\x1b[2J\x1b[H'), rain=frames(rain, '\x1b[2J\x1b[H'))
    demos.update(tiny=frames(tiny, '\x1b[2J\x1b[H'), signal=frames(signal, '\x1b[2J\x1b[H'),
                 launch=frames(launch, '\x1b[2J\x1b[H'))
    demos.update(spinner=frames(spinner, '\r'), dot=frames(dot, '\r'), emoji=frames(emoji, '\r'))
    train_art = next(line for line in train.splitlines() if line.startswith('train = '))
    frame_def = train[train.index(train_art):train.index('\n\ndef animate_train')]
    single_train = train_art + '\nprint(train)'
    one_frame = frame_def + '\n\n# 同じ関数に違う値を渡して表示\nprint(train_frame(0))\nprint(train_frame(6))'
    frame_loop = frame_def + '\n\n# 位置を変えて、1コマずつ別の行に表示\nfor position in range(0, 10, 3):\n    print(train_frame(position))'
    one_dot = 'print(".")\nprint("🙂")'
    dots = 'print("." * 5)\nprint(" " * 4 + ".")'
    draw_def = draw_cli.split('\n\n')[1]
    character = draw_def + '''

# 一度に1つだけ、渡す値を変える
print(draw(".", 0))
print(draw(".", 4))
print(draw("*", 4))'''
    character_output = output(character)
    alien_starter = draw_def[draw_def.index('def draw('):] + '\n\nprint(draw("^   ^", 2))'
    alien = alien_starter + '\nprint(draw("(o o)", 2))\nprint(draw("---", 3))'
    alien_output = output(alien)
    countdown = '''from time import sleep

for number in [3, 2, 1]:
    print(number)
    sleep(1)  # 1秒待つ

print("GO!")'''
    countdown_lines = output(countdown).splitlines()
    countdown_preview = {'frames': ['\n'.join(countdown_lines[:n]) for n in range(1, len(countdown_lines) + 1)],
                         'delay': 1000}
    countdown_cli = countdown.replace(
        'from time import sleep',
        'from sys import argv\nfrom time import sleep\n\n# 引数の文字列を、小数も使える数値に変換する\nseconds = float(argv[1])',
    ).replace('sleep(1)  # 1秒待つ', 'sleep(seconds)')
    countdown_return = r'''from time import sleep

for number in [3, 2, 1]:
    print(f"\r{number}", end="", flush=True)
    sleep(1)

print("\rGO!")'''
    countdown_return_preview = frames(countdown_return, '\r')
    train_cli_edits = ('# 先頭に追加\nfrom sys import argv\n\n# 最後の呼び出しを置き換える\n'
                       'steps = int(argv[1])\ndelay = float(argv[2])\nanimate_train(steps, delay)')
    train_cli_example = 'python3 my_train.py 8 0.24'
    train_cli_commands = '\n'.join(('python3 my_train.py 8 0.12', train_cli_example, 'python3 my_train.py 12 0.24'))
    color_code = '''red = chr(27) + "[31m"
reset = chr(27) + "[0m"

print(red + "* * *" + reset)'''
    color_output = re.fullmatch(r'\x1b\[31m([^\x1b\n]*)\x1b\[0m\n', output(color_code))[1]+'\n'
    spin_steps = 'for symbol in ["|", "/", "-", "\\\\"]:\n    print(symbol)'
    skyline_output = output(skyline)
    examples = [(one_dot, output(one_dot)), (dots, output(dots)), (spin_steps, output(spin_steps)),
                (character, character_output), (alien, alien_output), (single_train, output(single_train)),
                (one_frame, output(one_frame)), (frame_loop, output(frame_loop)), (skyline, skyline_output)]
    bi, p = c.bi, c.p
    heading = lambda ja, en: '<h2>'+bi(ja, en)+'</h2>'
    cmd = c.code_html(COMMANDS, language='shell')
    links = lambda items: c.links(items)
    def ascii_assets(version):
        return f'<link rel="stylesheet" href="ascii.css?v={version}"><script src="ascii.js?v={version}" defer></script>'
    def page_header(*, fixed_return=False):
        fixed = ' data-fixed-return' if fixed_return else ''
        label = bi('第10回','Week 10') if fixed_return else bi('授業予定','Agenda')
        return ('<header class="lecture-header"><a id="lecture-return" class="return-link"'+fixed
                +' href="../../agenda.html?open=10#week-10">← '+label+'</a><span class="lecture-mark">PRG / 26–2</span>'
                '<button id="language-toggle" class="language-toggle" type="button" aria-label="Switch language">EN</button></header>')
    slides = {}

    def demo(name, mode='', delays=(), variants=(), example=None):
        if example is None:
            example = demos[name]
        first = html.escape(example['frames'][0].rstrip('\n'))
        target = f'ascii-{name}-{mode}'
        if variants:
            controls = ''.join(
                f'<button data-ascii-play data-ascii-variant="{variant}" type="button" aria-controls="{target}" aria-pressed="false">▶ <code>{call}</code></button>'
                for variant, call in variants
            )
            label = ''
        elif delays:
            controls = ''.join(f'<button data-ascii-play="{ms}" type="button" aria-controls="{target}">▶ {ms/1000:g} s</button>'
                               for ms in delays)
            label = f'<code class="ascii-delay" data-ascii-delay>sleep({example["delay"]/1000:g})</code>'
        else:
            controls = f'<button data-ascii-play type="button" aria-controls="{target}">▶ '+bi('再生','Play')+'</button>'
            label = ''
        return (f'<div class="ascii-demo {mode}" data-ascii-demo="{name}"><div class="ascii-preview">'
                f'<pre id="{target}" class="ascii-output" tabindex="0">{first}</pre></div>'
                '<div class="ascii-actions">'+controls
                +f'<button data-ascii-step type="button" aria-controls="{target}">'+bi('1コマ進む','Next frame')+'</button>'
                +f'<span data-ascii-index>01 / {len(example["frames"]):02d}</span>{label}</div></div>')

    def add(key, ja, en, body, layout=''):
        assert key not in slides
        tag = 'h1' if key == SLIDES[0] or layout in ('curtain','camera-opening') else 'h2'
        slides[key] = f'<section class="slide lesson-slide ascii-slide ascii-{layout or "plain"}" data-slide data-ink-id="w10-ascii-{key}" hidden><{tag}>{bi(ja,en)}</{tag}>{body}</section>'

    def practice_feedback(hint, solution):
        return ('<details><summary>'+bi('ヒント','Hint')+'</summary>'+p(*hint)+'</details>'
                '<details><summary>'+bi('解答例','One solution')+'</summary>'+c.code_html(solution)+'</details>')

    def cli_remix():
        return (p(*CLI_REMIX_PROMPT, 'lesson-lead')+c.code_html(CLI_REMIX_COMMANDS, language='shell')
                +p(*CLI_REMIX_RUN, 'ascii-caption')
                +'<details><summary>'+bi('ヒント','Hint')+'</summary>'+p(*CLI_REMIX_HINT)+'</details>')

    def clock_display(initial):
        return ('<div class="arcade-clock"><output data-arcade-clock role="timer" aria-label="Time remaining / 残り時間">'
                +initial+'</output>'
                '<div class="arcade-controls"><button type="button" data-arcade-toggle>'+bi('開始','Start')+'</button>'
                '<button type="button" data-arcade-reset>'+bi('リセット','Reset')+'</button></div>'
                '<p data-arcade-status role="status"></p></div>')

    def arcade_timer():
        choices = []
        details = []
        for index, (minutes, label, instructions) in enumerate(ARCADE_ROUNDS):
            current = ' aria-current="step"' if index == 0 else ''
            hidden = ' hidden' if index else ''
            choices.append(f'<button type="button" data-arcade-round="{minutes * 60}"{current}>'
                           f'<span>{bi(*label)}</span><strong>{minutes:02d}:00</strong></button>')
            roles = p(*ARCADE_TEAM_ROLES, 'ascii-caption') if index == 2 else ''
            details.append(f'<div data-arcade-instructions{hidden}>{p(*instructions,"ascii-caption")}{roles}</div>')
        return ('<div class="arcade-timeline ascii-argument-grid" data-arcade-timer>'
                '<div><div class="arcade-rounds" role="group" aria-label="Rounds / ラウンド">'
                +''.join(choices)+'</div>'+''.join(details)+'</div>'
                +clock_display(f'{ARCADE_ROUNDS[0][0]:02d}:00')+'</div>')

    note = p('Pythonで実行した出力をブラウザで再生。','The browser replays output captured from Python.','simulation-note')
    add('moriumi-corner','Moriumiさんのコーナー','Moriumi’s Corner',
        '<div class="moriumi-timer" data-ascii-timer="600">'+clock_display('10:00')+'</div>', 'curtain')
    add('camera','カメラが文字になる','A camera made of characters',
        '<div class="camera-opening-grid"><div>'
        +c.code_html('\n'.join(CAMERA_COMMAND + options for options in CAMERA_OPTIONS),language='shell')
        +p('<code>--color</code> でカラー表示。<code>--width 160</code> は、<strong>ASCII文字を1行に160文字</strong>並べる指定。ピクセル数ではない。',
           '<code>--color</code> adds color. <code>--width 160</code> means <strong>160 ASCII characters per row</strong>, not pixels.','ascii-caption')
        +p('<code>--chars</code> で使う文字を選ぶ。暗い部分にはインクの少ない文字、明るい部分にはインクの多い文字を使う。',
           '<code>--chars</code> picks the symbols. The script uses glyphs with less ink for darker areas and more ink for brighter areas.','ascii-caption')
        +p('カメラなしなら <code>--demo</code> を追加。終了はウィンドウで <kbd>Q</kbd> または <kbd>Esc</kbd>。',
           'Add <code>--demo</code> to run without a webcam. Press <kbd>Q</kbd> or <kbd>Esc</kbd> in the window to quit.','ascii-caption')
        +links([('challenge.html#camera','Mac・Windowsでの実行手順','Mac and Windows setup')])
        +'</div><figure class="camera-opening-frame"><pre class="ascii-output" data-no-copy>'+html.escape(camera_preview)+'</pre>'
        +'<figcaption>'+bi('サンプル出力（カメラなし）','Sample output (no camera)')+'</figcaption></figure></div>', 'camera-opening')
    add('save','最初の .py：ターミナルの猫','Your first .py: a terminal cat',
        p(*SAVE,'ascii-caption')+c.code_html(cat), 'code')
    add('run','ターミナルで猫を呼ぶ','A cat at the command line',
        p(*RUN)+c.code_html(COMMANDS,cat_output,language='shell')+p(*CAT_TRY,'ascii-caption')
        +p('<code>input()</code> は入力を待つ。<code>int()</code> は入力された文字を整数に変える。<code>*</code> で猫の顔をその回数だけ並べる。',
           '<code>input()</code> waits for you to type. <code>int()</code> turns the answer into a whole number. <code>*</code> repeats the cat face that many times.','ascii-caption')
        +'<details><summary>'+bi('うまく動かないとき','If it doesn’t run')+'</summary>'+p(*FIX)+'</details>', 'command')
    add('spinner','4文字で回転','Four characters make a spinner',
        demo('spinner','single')+c.code_html(spinner)
        +p('<code>symbols * 3</code> で4つの記号を3周。カウントダウンと同じように、同じ場所の文字を入れ替える。',
           '<code>symbols * 3</code> cycles through the four characters three times. Like the countdown, each character replaces the one before it.','ascii-caption')+note, 'example')
    add('timer','sleep()：カウントダウン','sleep(): A countdown',
        c.code_html(countdown)
        +demo('countdown','countdown',(1000,200),example=countdown_preview)
        +p('<code>from time import sleep</code> で待つ関数を読み込む。<code>sleep(1)</code> は次の処理まで1秒待つ。ループの中にあるので、数字を出すたびに待つ。',
           '<code>from time import sleep</code> imports the function. <code>sleep(1)</code> pauses the program for one second before continuing. Inside the loop, it runs after each number.','ascii-caption')
        +p('<code>0.2 s</code> を押して比較。数字は同じで、待ち時間だけが変わる。',
           'Play it at <code>0.2 s</code>. The numbers stay the same. Only the pause changes.','ascii-caption')
        +note, 'example')
    add('try-timer-cli','2分：待ち時間を引数で変える','2 minutes: A countdown with adjustable pauses',
        p('前のカウントダウンを <code>time.py</code> として保存。ファイル名の後ろに書く数字で、何秒待つかを変えよう。',
          'Save the previous countdown as <code>time.py</code>. Make the number after the filename control the pause in seconds.','lesson-lead')
        +c.code_html('python3 time.py 2\npython3 time.py 0.2',language='shell')
        +p('コードを変えずに2回実行。<code>3, 2, 1, GO!</code> の表示は同じで、間隔だけが2秒・0.2秒に変わる。',
           'Run both commands without editing the file. The countdown stays the same. Only the pause changes: 2 seconds or 0.2 seconds.','ascii-caption')
        +p('<code>argv[1]</code> は文字列。<code>int("0.2")</code> は整数の形ではないので <code>ValueError</code>。<code>float("0.2")</code> なら数値の <code>0.2</code> にできる。',
           '<code>argv[1]</code> is text. <code>int("0.2")</code> raises <code>ValueError</code> because the text is not a whole number. <code>float("0.2")</code> converts it to the number <code>0.2</code>.','ascii-caption')
        +p(*CLI_WINDOWS,'ascii-caption')
        +practice_feedback(('<code>from sys import argv</code> を追加。<code>float(argv[1])</code> で待ち時間を読み取り、<code>sleep(1)</code> の <code>1</code> をその変数に置き換える。',
                             'Import <code>argv</code> from <code>sys</code>. Use <code>float(argv[1])</code> to read the delay, then replace the <code>1</code> in <code>sleep(1)</code> with that variable.'), countdown_cli), 'challenge')
    add('timer-return',r'\r：同じ行でカウントダウン',r'\r: A countdown on one line',
        c.code_html(countdown_return)
        +demo('countdown-return','single',example=countdown_return_preview)
        +p(r'<code>\r</code> はカーソルを今の行の先頭に戻す。次の数字が同じ場所に上書きされる。',
           r'<code>\r</code> moves the cursor back to the start of this line. The next number overwrites the old one.','ascii-caption')
        +p('<code>end=""</code> で改行せず、<code>flush=True</code> ですぐ表示する。',
           '<code>end=""</code> skips the newline. <code>flush=True</code> displays the number right away.','ascii-caption')
        +note, 'example')
    add('dot','空白が1つ増えるたびに','One more space moves the dot',
        demo('dot','single')+c.code_html(dot)+p(*DOT_HINT,'ascii-caption')
        +p('<code>dot.py</code> として保存。<code>range(5)</code> にすると、どこで止まる？','Save as <code>dot.py</code>. Where does it stop if you use <code>range(5)</code>?','ascii-caption')+note, 'example')
    add('emoji','同じ場所、違う表情','One spot, changing faces',
        demo('emoji','single')+c.code_html(emoji)+p(*EMOJI_HINT,'ascii-caption')
        +p('<strong>3分：</strong> <code>emoji.py</code> として保存。表情を一つ選び直し、<code>sleep()</code> の秒数も変えて実行。',
           '<strong>3 minutes:</strong> Save as <code>emoji.py</code>. Swap one face and change the pause. Run it in your terminal.','ascii-caption')+note, 'example')
    add('character','記号と位置を指定する関数','A function for symbol and position',
        c.code_html(character,character_output)
        +p('<code>symbol</code> は表示する記号。<code>position</code> はその前の空白の数。まず位置だけ、次に記号だけを変えて比べる。',
           '<code>symbol</code> is the character to draw. <code>position</code> is the number of spaces before it. Compare the calls: first change only the position, then only the character.','ascii-caption')
        +p('予想：<code>draw("+", 2)</code> は何を返す？',
           'Predict: What does <code>draw("+", 2)</code> return?','ascii-caption'), 'code')
    add('try-alien','3分：エイリアンの顔を3行で描く','3 minutes: An alien face in three lines',
        p('最初の1行は見本。<code>print(draw(...))</code> をあと2行書いて、同じ顔を描こう。',
          'The first row is done. Type two more <code>print(draw(...))</code> lines to finish the face.','lesson-lead')
        +'<div class="ascii-argument-grid"><div class="ascii-preview ascii-alien-art"><pre class="ascii-output" data-no-copy>'
        +html.escape(alien_output.rstrip('\n'))+'</pre></div><div>'
        +c.code_html(alien_starter)
        +practice_feedback(('左端の空白は文字列に入れず、2つ目の引数に空白の数を書く。',
                             'Count the spaces before each row. Pass that count as the second argument, outside the quotes.'), alien)
        +'</div></div>', 'challenge')
    add('train-print','列車を1つ表示する','One train, one print',
        c.code_html(single_train,output(single_train)), 'code')
    add('frame','空白で列車の位置を変える','Spaces set the train’s position',
        c.code_html(one_frame,output(one_frame))
        +p('前のスライドと同じ <code>train</code> を使う。関数は <code>" " * position</code> で作った空白をその前につなぐ。<code>0</code> と <code>6</code> を比べよう。',
           'Keep the same <code>train</code> string. The function puts <code>" " * position</code> in front of it. Compare positions <code>0</code> and <code>6</code>.','ascii-caption'), 'code')
    add('loop','ループで列車の位置を変える','A loop prints several train frames',
        c.code_html(frame_loop,output(frame_loop))
        +p('同じ関数を <code>for</code> で呼び出す。位置を 0、3、6、9 に変えて、1コマずつ別の行に表示する。',
           'The loop calls the same function at positions 0, 3, 6, and 9. Each frame is printed on its own line.','ascii-caption'), 'code')
    add('train',r'\r で列車を動かす',r'The train moves with \r',
        c.code_html(train)+demo('train','compact',variants=train_calls)
        +p(r'<code>\r</code> で同じ行を描き直す。<code>animate_train(steps, delay)</code> の <code>steps</code> はコマ数、<code>delay</code> は待ち時間。ボタンで一方だけ変えてみよう。',
           r'<code>\r</code> redraws the line. In <code>animate_train(steps, delay)</code>, <code>steps</code> sets the frame count and <code>delay</code> sets the pause in seconds. Try changing one at a time.','ascii-caption')
        +note, 'example')
    add('try-train','2分：列車の距離と速さを引数で変える','2 minutes: Train distance and speed',
        p('前のコードを <code>my_train.py</code> として保存。1つ目の引数をコマ数（距離）、2つ目を1コマの待ち時間（秒）にしよう。',
          'Save the previous example as <code>my_train.py</code>. Use the first argument for the frame count (distance) and the second for the pause between frames (seconds).','lesson-lead')
        +c.code_html(train_cli_commands,language='shell')
        +p('コードを変えずに3回実行。最初の2回は同じ距離で、2回目は待ち時間が2倍なので速さは半分。3回目は同じ速さで、さらに遠くへ進む。',
           'Run all three commands without editing the script. The second train goes the same distance at half the speed. The third goes farther at that same slower speed.','ascii-caption')
        +p(*CLI_WINDOWS,'ascii-caption')
        +practice_feedback(('<code>from sys import argv</code> を追加。コマ数は整数、待ち時間は小数。<code>argv[1]</code> と <code>argv[2]</code> をそれぞれ変換し、<code>animate_train()</code> に渡す。',
                             'Import <code>argv</code> from <code>sys</code>. Convert <code>argv[1]</code> to a whole number and <code>argv[2]</code> to a decimal, then pass both to <code>animate_train()</code>.'), train_cli_edits), 'challenge')
    add('cli-one','引数を1つ：猫は何匹？','One argument: How many cats?',
        '<div class="ascii-argument-grid"><div>'
        +c.code_html(cats_cli)+p(*CAT_CLI_HINT,'ascii-caption')
        +'</div><div>'+c.code_html(cats_commands,cats_output,language='shell')
        +p(*CAT_CLI_TRY,'ascii-caption')+p(*CLI_WINDOWS,'ascii-caption')+'</div></div>', 'command')
    add('train-cli','2つの引数：コマ数と待ち時間','Two arguments: frames and pause',
        p('関数の中身はそのまま。追加するのはインポートと、ファイルの最後で引数を読み取る処理だけ。',
          'Keep both functions unchanged. Add the import at the top, then replace the last line with the argument conversion and function call.','lesson-lead')
        +'<div class="ascii-argument-grid"><div>'+c.code_html(train_cli_edits)
        +'</div><div>'+c.code_html(train_cli_example,language='shell')
        +p('<code>argv[1]</code> の <code>"8"</code> は <code>int()</code> でコマ数にする。コマ数が多いほど遠くへ進む。',
           '<code>int()</code> turns <code>argv[1]</code>, the text <code>"8"</code>, into the frame count. More frames take the train farther.','ascii-caption')
        +p('<code>argv[2]</code> の <code>"0.24"</code> は <code>float()</code> で秒数にする。待ち時間が長いほど遅くなる。',
           '<code>float()</code> turns <code>argv[2]</code>, the text <code>"0.24"</code>, into seconds per frame. A longer pause makes the train slower.','ascii-caption')
        +'</div></div>', 'command')
    add('cli-remix', *CLI_REMIX_TITLE, cli_remix(), 'challenge')
    add('ascii-color','ターミナルで文字に色を付ける','Color in the terminal',
        c.code_html(color_code,color_output)
        +p('<code>chr(27)</code> は色コードの始まりを示す文字（ESC）。<code>[31m</code> で赤にして、<code>[0m</code> で元に戻す。緑なら <code>[32m</code>。',
           '<code>chr(27)</code> gives you ESC, the character that starts the color code. <code>[31m</code> turns on red, and <code>[0m</code> resets it. Try <code>[32m</code> for green.','ascii-caption')
        +p('<code>color.py</code> として保存してターミナルで実行。Macは <code>python3 color.py</code>、Windowsは <code>python color.py</code>。',
           'Save as <code>color.py</code> and run it in your terminal: <code>python3 color.py</code> on Mac or <code>python color.py</code> on Windows.','ascii-caption'), 'color')
    add('challenge','Terminal Arcade：進行','Terminal Arcade timeline',
        arcade_timer()
        +links([('challenge.html#make','チャレンジの手順','Challenge instructions'),
                ('challenge.html#examples','作品づくりの参考例','Example scripts')]), 'challenge')
    add('share','15分：Terminal Arcade 上映会','15 minutes: Terminal Arcade showcase',
        p(*ARCADE_SHOW,'lesson-lead')+c.code_html(ARCADE_SHOW_COMMANDS,language='shell')
        +p(*ARCADE_SHOW_EXAMPLE,'ascii-caption')
        +p('宿題は個人提出。自分の作品を仕上げ、名前を付けて UNIPA へ（例：<code>yoh_ascii.py</code>）。',
           'Homework is individual. Finish your own piece and submit it to UNIPA with your first name in the filename (e.g., <code>yoh_ascii.py</code>).','ascii-caption')
        +links([('challenge.html#homework','宿題・提出方法','Homework and submission')])
        +p('最後に、最終作品のアイデアを一つメモ。今日の作品から発展させてもOK。','Before you leave, jot down one final-project idea. You can build on today’s piece.','ascii-caption'), 'share')
    nav = ('<nav class="slide-controls" aria-label="Slide navigation"><div class="slide-nav-group">'
           '<button id="previous-slide" type="button">←</button><span id="slide-count" aria-live="polite"></span>'
           '<button id="next-slide" type="button">→</button></div><button id="slide-fullscreen" type="button" '
           'class="slide-fullscreen" aria-pressed="false" aria-label="Fullscreen">⛶</button></nav>')
    def demo_data(examples):
        payload = json.dumps(examples).replace('</','<\\/')
        return f'<script type="application/json" id="ascii-data">{payload}</script>'
    head = c.page_head('Week 10 · ASCII Studio','course-decks.css','course-decks.js',VERSION)
    head += '<link rel="stylesheet" href="../../assets/slide-annotations.css"><script src="../../assets/slide-annotations.js" defer></script><script src="../../assets/slide-swipe.js" defer></script>'
    head += f'<script src="../week-07/hackathon.js?v={VERSION}" defer></script>'
    assert set(slides) == set(SLIDES)
    lecture_demos = {key: demos[key] for key in ('spinner','dot','emoji','train','train-short','train-slow')}
    lecture_demos.update({'countdown': countdown_preview, 'countdown-return': countdown_return_preview})
    c.write(dest/'lecture.html',head+ascii_assets(VERSION)+f'</head><body class="lecture-page course-deck ascii-week" data-week="10" data-release="{RELEASE}">'
            +page_header()+'<main><div id="slides-view" class="view">'+nav+'<div class="slide-stage">'+''.join(slides[key] for key in SLIDES)+'</div></div></main>'
            +'<script type="application/json" id="lesson-data">{}</script>'
            +demo_data(lecture_demos)+'</body></html>\n')

    body = p(*BRIEF)+'<section id="camera">'+heading('ASCIIカメラのデモ','ASCII camera demo')
    body += p('授業のオープニング用。課題にはカメラも追加パッケージも不要。',
              'This is the opening demo. Students do not need a camera or any packages for the assignment.')
    camera_query = urlencode({'file': 'weeks/week-10/camera.py', 'title': 'camera.py',
                              'return': 'weeks/week-10/challenge.html#camera'})
    body += ('<div class="lesson-links"><a href="../../viewer.html?'+html.escape(camera_query)+'">'
             +bi('camera.py のコードを見る','Preview camera.py')+'</a>'
             '<a href="camera.py" download="camera.py">'+bi('camera.py をダウンロード','Download camera.py')+'</a></div>')
    body += p('<code>camera.py</code> を保存したフォルダで、デスクトップ版 <a href="https://pypi.org/project/opencv-python/">OpenCV</a> の入ったPythonを使う。ウィンドウで <kbd>Q</kbd> または <kbd>Esc</kbd> を押すと終了。映像は録画・送信しない。',
              'Run in the folder containing <code>camera.py</code> with a Python environment that has desktop <a href="https://pypi.org/project/opencv-python/">OpenCV</a>. Press <kbd>Q</kbd> or <kbd>Esc</kbd> in the window to quit. The script does not record or upload video.')
    body += c.code_html(CAMERA_COMMAND+'\npython3 camera.py --color  # カラー / color'
                        +'\npython3 camera.py --width 160  # 高解像度 / more detail'
                        +'\npython3 camera.py --color --width 160  # カラー＋高解像度 / color and more detail'
                        +'\n'+CAMERA_COMMAND+' '+CAMERA_CHARS+'  # 文字を選ぶ / choose symbols'
                        +'\npython3 camera.py --demo  # カメラなし / no camera',language='shell')
    body += p('<code>--color</code> を付けると、映像の色で文字を表示。カメラなしでカラーを試すには <code>python3 camera.py --demo --color</code>。',
              'Add <code>--color</code> to tint each character using the image. Try <code>python3 camera.py --demo --color</code> to see it without a camera.')
    body += p('<code>--width</code> は横に並ぶ文字数。標準は96文字。160にすると細部が見える。動きが重ければ120を試そう。カメラなしでは <code>--demo --color --width 160</code>。',
              '<code>--width</code> sets the number of characters across. The default is 96. Try 160 for more detail or 120 if it runs slowly. To try it without a camera, add <code>--demo --color --width 160</code>.')
    body += p('暗い部分は空白や小さな点、明るい部分は <code>#</code> や <code>@</code>。その間も英数字や記号で表す。',
              'Dark areas use spaces and dots. Bright areas use dense characters like <code>#</code> and <code>@</code>. Letters, digits, and punctuation fill in the shades between.')
    body += p('<code>--chars</code> の後ろに使いたい文字を引用符で囲んで書く。入力順に関係なく、表示したときのインクが少ない順に並べる。カメラなしなら <code>--demo</code> も付ける。',
              'Put your symbols in quotes after <code>--chars</code>. The script sorts them by how much ink they cover in the display font, regardless of the order you type them. Add <code>--demo</code> to try it without a webcam.')
    body += ('<details><summary>'+bi('Macでの初回セットアップ','First-time setup on Mac')+'</summary>'
             +c.code_html(CAMERA_SETUP,language='shell')
             +p('カメラの許可が出たら、講義で使うターミナルに許可する。確認先：<a href="https://support.apple.com/en-gb/guide/mac-help/mchlf6d108da/26/mac/26">システム設定 → プライバシーとセキュリティ → カメラ</a>。',
                'If macOS asks, grant camera access to the terminal you’ll use in class. See <a href="https://support.apple.com/en-gb/guide/mac-help/mchlf6d108da/26/mac/26">System Settings → Privacy &amp; Security → Camera</a>.')+'</details>')
    body += ('<details><summary>'+bi('Windowsでの初回セットアップ','First-time setup on Windows')+'</summary>'
             +p('<code>camera.py</code> のフォルダをPowerShellで開く。3行目でカメラなしの確認（3秒）、4行目でカメラを起動。<code>python</code> が見つからなければ、1行目だけ <code>py -3 -m venv .camera-env</code> を試す。',
                'Open PowerShell in the folder with <code>camera.py</code>. Line 3 tests the display for three seconds without using a camera. Line 4 opens the live camera. If <code>python</code> is unavailable, try <code>py -3 -m venv .camera-env</code> for line 1.')
             +c.code_html(WINDOWS_CAMERA_SETUP,language='shell')
             +p('カメラが動かない場合はカメラを使用中のアプリを閉じ、<a href="https://support.microsoft.com/en-au/windows/privacy/manage-app-permissions-for-a-camera-in-windows">Windowsのカメラ設定</a>でカメラへのアクセスとデスクトップアプリへの許可を確認。',
                'If the webcam does not open, close other apps using it. In <a href="https://support.microsoft.com/en-au/windows/privacy/manage-app-permissions-for-a-camera-in-windows">Windows camera settings</a>, check Camera access and Let desktop apps access your camera.')
             +'</details></section>')
    body += '<section id="first-file">'+heading('最初の .py：ターミナルの猫','Your first .py: a terminal cat')+p(*SAVE)+c.code_html(cat)+p(*RUN)+cmd
    body += '<pre class="ascii-hello-output">'+html.escape(cat_output.rstrip('\n'))+'</pre>'+p(*CAT_TRY)
    body += ('<details><summary>'+bi('うまく動かないとき','If it doesn’t run')+'</summary>'+p(*FIX)
             +p('<a href="https://code.visualstudio.com/docs/python/run">VS Code公式：Pythonを実行する</a>',
                '<a href="https://code.visualstudio.com/docs/python/run">VS Code documentation: Running Python code</a>')
             +'</details></section>')
    body += '<section id="examples">'+heading('ASCII作品のサンプル','ASCII examples')
    body += p('コードをコピーして、見出しの名前で保存。cat.py と同じように、コマンドのファイル名を変えて実行する。','Copy the code and save it using the name shown above each script. Run it like cat.py, replacing the file name in the command.')
    script_examples = [('spinner',spinner,SPIN_HINT),('dot',dot,DOT_HINT),('emoji',emoji,EMOJI_HINT),
                       ('train',train,TRAIN_HINT),('route',route,ROUTE_HINT),
                       ('tiny',tiny,TINY_HINT),('rain',rain,RAIN_HINT),
                       ('skyline',skyline,SKYLINE_HINT),('signal',signal,SIGNAL_HINT),
                       ('launch',launch,LAUNCH_HINT)]
    for name, code, hint in script_examples:
        body += f'<h3 id="{name}">{name}.py</h3>'
        if name == 'skyline':
            body += '<div class="ascii-preview"><pre class="ascii-output">'+html.escape(skyline_output.rstrip('\n'))+'</pre></div>'
        else:
            body += demo(name,'page',variants=train_calls if name == 'train' else ())
        body += c.code_html(code)+p(*hint)+(note if name != 'skyline' else '')
        if name == 'train':
            body += p(*PARAMETER_HINT)
        if name == 'spinner':
            body += p(*TIME_HINT)
    body += links([('starter-files.zip','サンプル .py（ZIP）','Example scripts (ZIP)')])+'</section>'
    body += '<section id="cli-challenge">'+heading('コマンドラインのミニチャレンジ','Command-line mini-challenges')
    body += '<h3>'+bi('引数を1つ：猫は何匹？','One argument: How many cats?')+'</h3>'
    body += c.code_html(cats_cli)+p(*CAT_CLI_HINT)+c.code_html(cats_commands,language='shell')
    body += '<pre class="ascii-hello-output">'+html.escape(cats_output)+'</pre>'+p(*CAT_CLI_TRY)
    body += '<h3>'+bi(*CLI_REMIX_TITLE)+'</h3>'+cli_remix()
    body += '<h3>'+bi(*CLI_DRAW_TITLE)+'</h3>'
    body += c.code_html(draw_cli)+c.list_html(CLI_CHALLENGE)+p(*CLI_WINDOWS)+'</section>'
    solo_minutes, _, solo_instructions = ARCADE_ROUNDS[0]
    body += '<section id="make">'+heading(f'{solo_minutes}分：個人制作',f'{solo_minutes} minutes: Solo build')+p(*solo_instructions)+p(*PITCHES)+'</section>'
    body += '<section id="feedback">'+heading('3人チームで1本を改良','Three people, one script')
    body += c.list_html(ARCADE_TEAM_STEPS)+p(*ARCADE_TEAM_ROLES)
    body += p('<a href="#cli-challenge">コマンドラインの引数のヒント</a>','<a href="#cli-challenge">Help with command-line arguments</a>')+'</section>'
    body += '<section id="showcase">'+heading('15分：上映会','15 minutes: Arcade showcase')+p(*ARCADE_SHOW)
    body += c.code_html(ARCADE_SHOW_COMMANDS,language='shell')+p(*ARCADE_SHOW_EXAMPLE)+'</section>'
    body += '<section id="homework">'+heading('個人の宿題・提出','Individual homework and submission')+p(*HOMEWORK)
    body += c.list_html(HOMEWORK_REQUIREMENTS)+p(*STRETCH)+p(f'締切：{DUE} 23:59 JST',f'Due: {DUE}, 23:59 JST')+'</section>'
    contents = [
        ('camera','カメラデモ','Camera demo'),
        ('first-file','最初の .py','First .py'),
        ('examples','コード例','Code examples'),
        ('cli-challenge','コマンドライン','Command-line challenge'),
        ('make','個人制作','Solo build'),
        ('feedback','チームで改良','Team remix'),
        ('showcase','上映会','Arcade showcase'),
        ('homework','個人の宿題','Individual homework'),
    ]
    example_links = ''.join(f'<li><a href="#{name}"><code>{name}.py</code></a></li>' for name, _, _ in script_examples)
    toc = '<nav class="ascii-contents" aria-labelledby="ascii-contents-label"><p id="ascii-contents-label">'+bi('目次','Contents')+'</p><ul>'
    for target, ja, en in contents:
        toc += f'<li><a href="#{target}">{bi(ja,en)}</a>'
        if target == 'examples':
            toc += '<ul class="ascii-example-links">'+example_links+'</ul>'
        toc += '</li>'
    toc += '</ul></nav>'
    head = c.page_head('Week 10 challenge · Terminal Arcade','course-pages.css','course-page.js',CHALLENGE_VERSION)
    c.write(dest/'challenge.html',head+ascii_assets(CHALLENGE_VERSION)+f'</head><body class="course-challenge ascii-week" data-release="{RELEASE}">'+page_header(fixed_return=True)
            +'<main id="course-page" hidden><h1>Terminal Arcade</h1><div class="ascii-studio-grid">'+toc
            +'<div class="ascii-studio-content">'+body+links([('lecture.html','講義スライド','Lecture slides')])
            +'</div></div></main>'+demo_data(demos)+'</body></html>\n')

    cells = [c.mdcell('# ASCII Studio\n\n授業の提出形式は .py です。スライドとチャレンジページの手順に沿ってターミナルで実行しましょう。\n\nThis notebook is a reference. Save and run your own .py in a terminal for the assignment.')]
    cells += [c.codecell(code,result,i) for i,(code,result) in enumerate(examples,1)]
    cells += [c.mdcell('## Terminal examples\n\n'+''.join(f'### {name}\n\n```python\n{code}\n```\n\n' for name,code in scripts.items()))]
    for name in ['practice.ipynb','week-10-in-class-systems.ipynb']:
        c.notebook(dest/name,cells)
    with zipfile.ZipFile(dest/'starter-files.zip','w') as pack:
        for name in SCRIPTS:
            item=zipfile.ZipInfo('week-10/'+name,date_time=(2026,11,27,0,0,0))
            item.compress_type=zipfile.ZIP_DEFLATED
            pack.writestr(item,(dest/name).read_bytes())

    source = root/'content/weeks/10-systems.md'
    front = source.read_text().split('---',2)[1].rstrip()
    values = dict(title=SPEC['title'], title_ja=SPEC['title_ja'], overview=GOAL[1], overview_ja=GOAL[0],
                  homework_title='Your terminal ASCII piece', homework_title_ja='ターミナルで動くASCII作品',
                  notebook_title='First .py file', notebook_title_ja='最初の .py ファイル',
                  challenge_title='Terminal Arcade', challenge_title_ja='Terminal Arcade')
    for key,value in values.items():
        front = re.sub(r'^'+key+r':.*$',key+': '+value,front,flags=re.M) if re.search(r'^'+key+r':',front,re.M) else front+'\n'+key+': '+value
    sections = [
        ('In-Class Notebook', ('cat.py を3行で作り、ターミナルで実行。入力した数だけ猫が並ぶ。次はスピナー・ドット・絵文字を動かし、train.py の関数でコマ数と速さを変える。',
                               'Type and run a three-line cat.py in the terminal. Enter a number to see that many cats. Next, build small animations and change the train’s frame count and speed with function arguments.')),
        ('In-Class Challenge', BRIEF),
        ('Take-Home Assignment', HOMEWORK),
        ('Aha!', ('関数の中身はそのまま。渡す値を変えるだけで動きが変わる。','Keep the function the same. Change what it does by passing in different values.')),
    ]
    agenda = '---'+front+'\n---\n'+''.join(f'## {name}\nEN: {en}\nJP: {ja}\n' for name,(ja,en) in sections)
    agenda += '''## Resources
- [Week 10 Lecture — ASCII Studio](weeks/week-10/lecture.html) {lecture}
- [最初の .py とコード例 / First .py and examples](weeks/week-10/challenge.html#first-file) {fundamentals}
- [コマンドラインのミニチャレンジ / Command-line mini-challenge](weeks/week-10/challenge.html#cli-challenge) {support}
- [Terminal Arcade](weeks/week-10/challenge.html) {challenge}
- [宿題・提出方法 / Homework and Submission](weeks/week-10/challenge.html#homework) {homework}
- [Final Project Requirements](content/final-project.md) {support}
'''
    c.write(source,agenda)
