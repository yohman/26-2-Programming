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

from python_runner import read_python, resolve_attachment, stream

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
    admin, item, week, student_ids = job
    record = json.loads((admin / '_review' / item['id'] / 'submission.json').read_text())
    attachment = next(file for file in record['attachments'] if file['type'] == 'PY')
    script = resolve_attachment(admin, attachment['path'])
    entry_id = public_id(week, item)
    adjustment = PREVIEW_ADJUSTMENTS.get(entry_id)
    arguments = PREVIEW_ARGUMENTS.get(entry_id, [])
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
                if elapsed >= SHORT_PREVIEW_SECONDS or length >= OUTPUT_CHARS:
                    break
    combined = ''.join(text for _, text in frames)
    visible = re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]', '', combined).strip()
    if (not visible or CONTACT_OR_SECRET.search(combined)
            or any(student_id in combined for student_id in student_ids)):
        return entry_id, None
    offset = frames[0][0]
    recording = {'status': status, 'frames': [[at-offset, text] for at, text in frames]}
    if adjustment:
        recording['adjustment'] = adjustment
    if arguments:
        recording['arguments'] = arguments
    return entry_id, recording


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--project', action='append', help='Refresh one public project ID. Repeat for more projects.')
    args = parser.parse_args()
    root = args.root.resolve()
    index = json.loads((root / 'admin/_review/index.json').read_text())
    gallery = json.loads((root / 'submissions/gallery.json').read_text())
    published = {entry['id'] for entry in gallery['submissions']
                 if entry.get('has_python') and not entry.get('has_notebook')}
    student_ids = tuple(sorted({item['student'] for week in index['weeks']
                                for item in week['submissions'] if re.fullmatch(r'\d{8,12}', item['student'])}))
    jobs = [(root / 'admin', item, week['week'], student_ids) for week in index['weeks']
            for item in week['submissions'] if item.get('has_python') and public_id(week['week'], item) in published]
    output = args.output or root / 'submissions/python-replays.json'
    replays = json.loads(output.read_text()) if args.project and output.exists() else {}
    if args.project:
        jobs = [job for job in jobs if public_id(job[2], job[1]) in args.project]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for entry_id, recording in pool.map(capture, jobs):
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
