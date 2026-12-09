"""Record the public gallery's Python animations in the local review sandbox."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing, contextmanager
import hashlib
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
from time import monotonic

from python_runner import read_python, resolve_attachment, stream, submitted_name

ROOT = Path(__file__).resolve().parents[2]
SHORT_PREVIEW_SECONDS = 15
OUTPUT_CHARS = 48_000

CONTACT_OR_SECRET = re.compile(
    r'[\w.+-]+@[A-Za-z\d.-]+\.[A-Za-z]{2,}|'
    r'(?:/Users/|[A-Za-z]:[\\/](?:Users|ユーザー)[\\/])[^\r\n\s]+|'
    r'\b(?:sk-[\w-]{20,}|AIza[\w-]{25,}|Bearer[ \t]+[\w-]{20,})',
    re.IGNORECASE,
)


def public_id(week, item):
    key = (week, item['student'], item['file'] or '')
    return hashlib.sha256(json.dumps(key).encode()).hexdigest()[:20]


# One script requires a number, one has a plain-text heading above its imports,
# and one uses Windows sound playback. Adapt only the recording copies.
PREVIEW_ARGUMENTS = {'4986d0613fe2ff43caae': ['3']}
PREVIEW_ADJUSTMENTS = {
    '45ccf35fb22b2c48a2e4': 'no-keyboard',
    '6a28fae8609206a69302': 'muted',
}


PREVIEW_INPUTS = {
    '4986d0613fe2ff43caae': (('飾りの間隔', 'Ornament spacing'), '3', {'3': ('3', '3'), '7': ('7', '7')}),
    '51a055b1e0713510c545': (('ビーム出力', 'Beam power'), '2', {'1': ('1 · 通常', '1 · Normal'), '2': ('2 · フルバースト', '2 · Full burst')}),
    '7aea3dedbd6fc0a513af': (('走行ステップ', 'Driving steps'), '10', {value: (value, value) for value in ('5', '10', '15')}),
    '812cd37aa285acf57673': (('周回数', 'Loading rounds'), '2', {'2': ('2', '2'), '5': ('5', '5')}),
    '97fa5328fd0d1c50f535': (('発射モード', 'Launch mode'), 'normal', {'normal': ('通常', 'Normal'), 'turbo': ('ターボ', 'Turbo')}),
    '726b3d60fecabb0f50d6': (('花火の番号', 'Firework number'), '2', {
        '1': ('1 · 小さな花火', '1 · Small fireworks'),
        '2': ('2 · 大きな虹色花火', '2 · Rainbow fireworks'),
        '3': ('3 · 3連発フィナーレ', '3 · Grand finale'),
    }),
}
FIREWORKS = '726b3d60fecabb0f50d6'


@contextmanager
def recording_files(admin, script, attachments, adjustment):
    if not adjustment:
        yield admin, script, attachments
        return
    with TemporaryDirectory(prefix='gallery-recording-') as directory:
        staging = Path(directory).resolve()
        week = staging / script.parent.relative_to(admin).parts[0]
        week.mkdir()
        staged_files = []
        for attachment in attachments:
            original = resolve_attachment(admin, attachment['path'])
            copy = week / original.name
            shutil.copyfile(original, copy)
            staged_files.append({'path': str(copy.relative_to(staging))})
        staged_script = week / script.name
        if adjustment == 'fireworks-menu':
            wrapper = week / 'fireworks_preview.py'
            wrapper.write_text(
                'import runpy, sys\n'
                f'project = runpy.run_path({submitted_name(script)!r})\n'
                'show = project["launch_show"]\n'
                'show.__globals__.update(ANIMATE=True, USE_COLOR=True)\n'
                'show(sys.argv[1])\n',
                encoding='utf-8',
            )
            yield staging, wrapper, staged_files
            return
        if adjustment == 'no-keyboard':
            code = read_python(script)
            staged_script.write_text('# ' + code, encoding='utf-8')
            module = week / 'msvcrt.py'
            module.write_text('def kbhit():\n    return False\n', encoding='utf-8')
        else:
            module = week / 'winsound.py'
            module.write_text(
                'SND_FILENAME = 1\nSND_ASYNC = 2\nSND_NODEFAULT = 4\n'
                'def PlaySound(sound, flags):\n    pass\n',
                encoding='utf-8',
            )
        staged_files.append({'path': str(module.relative_to(staging))})
        yield staging, staged_script, staged_files


def capture(job):
    admin, item, week, student_ids, option = job
    record = json.loads((admin / '_review' / item['id'] / 'submission.json').read_text())
    attachment = next(file for file in record['attachments'] if file['type'] == 'PY')
    script = resolve_attachment(admin, attachment['path'])
    entry_id = public_id(week, item)
    adjustment = PREVIEW_ADJUSTMENTS.get(entry_id)
    arguments = PREVIEW_ARGUMENTS.get(entry_id, []) if option is None else [option]
    if option is not None and entry_id == FIREWORKS:
        adjustment = 'fireworks-menu'
    limit = OUTPUT_CHARS if option is None else 140_000
    frames, length, status = [], 0, 'excerpt'
    with recording_files(admin, script, record['attachments'], adjustment) as (folder, entry, files):
        start = monotonic()
        with closing(stream(folder, entry, files, arguments, '', include_stderr=False)) as events:
            for event in events:
                elapsed = monotonic() - start
                if 'exit' in event:
                    status = 'complete' if event['exit'] == 0 else 'excerpt'
                if 'output' in event:
                    output = CONTACT_OR_SECRET.sub('[redacted]', event['output'])
                    for student_id in student_ids:
                        output = output.replace(student_id, '[ID]')
                    tick = int(elapsed * 25) * 40
                    length += len(output)
                    if frames and tick == frames[-1][0]:
                        frames[-1][1] += output
                    else:
                        frames.append([tick, output])
                if elapsed >= SHORT_PREVIEW_SECONDS or length >= limit:
                    break
    combined = ''.join(text for _, text in frames)
    visible = re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]', '', combined).strip()
    if (not visible or CONTACT_OR_SECRET.search(combined)
            or any(student_id in combined for student_id in student_ids)):
        return entry_id, option, None
    offset = frames[0][0]
    recording = {'status': status, 'frames': [[at-offset, text] for at, text in frames]}
    if adjustment:
        recording['adjustment'] = adjustment
    if arguments:
        recording['arguments'] = arguments
    return entry_id, option, recording


def write_inputs(jobs, output):
    projects = {}
    runs = []
    for admin, item, week, student_ids, _ in jobs:
        entry_id = public_id(week, item)
        if entry_id not in PREVIEW_INPUTS:
            continue
        label, default, options = PREVIEW_INPUTS[entry_id]
        projects[entry_id] = {'label': label, 'default': default, 'choices': {}}
        runs.extend((admin, item, week, student_ids, value) for value in options)
    with ProcessPoolExecutor(max_workers=4) as pool:
        for entry_id, value, recording in pool.map(capture, runs):
            if not recording or recording['status'] != 'complete':
                raise ValueError(f'Incomplete recording for {entry_id}, input {value}.')
            if entry_id == FIREWORKS:
                recording.pop('arguments', None)
            projects[entry_id]['choices'][value] = {
                'label': PREVIEW_INPUTS[entry_id][2][value],
                'recording': recording,
            }
    output.write_text(
        '{\n' + ',\n'.join(json.dumps(key)+':'+json.dumps(value, ensure_ascii=False, separators=(',', ':'))
                           for key, value in sorted(projects.items())) + '\n}\n',
        encoding='utf-8',
    )
    print(f'{len(runs)} input recordings for {len(projects)} Python projects.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--inputs', action='store_true', help='Record the supported public project inputs.')
    parser.add_argument('--project', action='append', help='Refresh one public project ID. Repeat for more projects.')
    args = parser.parse_args()
    root = args.root.resolve()
    index = json.loads((root / 'admin/_review/index.json').read_text())
    gallery = json.loads((root / 'submissions/gallery.json').read_text())
    published = {entry['id'] for entry in gallery['submissions']
                 if entry.get('has_python') and not entry.get('has_notebook')}
    student_ids = tuple(sorted({item['student'] for week in index['weeks']
                                for item in week['submissions'] if re.fullmatch(r'\d{8,12}', item['student'])}))
    jobs = [(root / 'admin', item, week['week'], student_ids, None) for week in index['weeks']
            for item in week['submissions'] if item.get('has_python') and public_id(week['week'], item) in published]
    if args.project:
        jobs = [job for job in jobs if public_id(job[2], job[1]) in args.project]
    if args.inputs:
        output = args.output or root / 'submissions/python-inputs.json'
        write_inputs(jobs, output)
        return
    output = args.output or root / 'submissions/python-replays.json'
    replays = json.loads(output.read_text()) if args.project and output.exists() else {}
    with ProcessPoolExecutor(max_workers=4) as pool:
        for entry_id, _, recording in pool.map(capture, jobs):
            if recording:
                replays[entry_id] = recording
            else:
                replays.pop(entry_id, None)
    output.write_text(
        '{\n' + ',\n'.join(json.dumps(key)+':'+json.dumps(value, ensure_ascii=False, separators=(',', ':'))
                           for key, value in sorted(replays.items())) + '\n}\n',
        encoding='utf-8',
    )
    print(f'{len(replays)} recordings for {len(published)} published Python projects.')


if __name__ == '__main__':
    main()
