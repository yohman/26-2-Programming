"""Export original Python files for the published script projects in the gallery."""

import argparse
import hashlib
import json
from pathlib import Path
import re

from gallery_python_replays import CONTACT_OR_SECRET, ROOT, public_id
from python_runner import resolve_attachment


PRIVATE_FIELDS = re.compile(
    r'(?:学籍番号|student[ _-]*id)\s*[:：=]\s*\d{6,12}|'
    r'\b(?:gh[pousr]_[\w]{20,}|AKIA[A-Z0-9]{16})',
    re.IGNORECASE,
)


def export(root, output):
    admin = (root / 'admin').resolve()
    review = admin / '_review'
    index = json.loads((review / 'index.json').read_text(encoding='utf-8'))
    gallery = json.loads((root / 'submissions/gallery.json').read_text(encoding='utf-8'))
    published = {entry['id'] for entry in gallery['submissions']
                 if entry.get('has_python') and entry.get('has_notebook') is False}
    student_ids = {item['student'] for week in index['weeks'] for item in week['submissions']
                   if re.fullmatch(r'\d{8,12}', item['student'])}
    files = {}
    for week in index['weeks']:
        for item in week['submissions']:
            project_id = public_id(week['week'], item)
            if project_id not in published or not item.get('has_python'):
                continue
            record = json.loads((review / item['id'] / 'submission.json').read_text(encoding='utf-8'))
            attachment = next(file for file in record['attachments'] if file['type'] == 'PY')
            path = resolve_attachment(admin, attachment['path'])
            data = path.read_bytes()
            name = attachment['name']
            try:
                encoding = 'utf-8'
                source = data.decode('utf-8-sig')
            except UnicodeDecodeError:
                encoding = 'shift_jis'
                source = data.decode('cp932')
            content = name + '\n' + source
            if (CONTACT_OR_SECRET.search(content) or PRIVATE_FIELDS.search(content)
                    or any(student_id in content for student_id in student_ids)):
                raise ValueError(f'Possible private information in gallery project {project_id}.')
            if path.suffix.lower() != '.py' or Path(name).name != name or '\\' in name:
                raise ValueError(f'Invalid Python attachment for gallery project {project_id}.')
            files[project_id] = (data, {
                'name': name,
                'encoding': encoding,
                'revision': hashlib.sha256(data).hexdigest()[:12],
            })

    if files.keys() != published:
        raise ValueError('Some published Python projects did not match the local submissions.')
    output.mkdir(parents=True, exist_ok=True)
    for project_id, (data, _) in files.items():
        (output / (project_id + '.py')).write_bytes(data)
    manifest = {project_id: metadata for project_id, (_, metadata) in sorted(files.items())}
    (output / 'index.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return len(files)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    count = export(root, args.output or root / 'submissions/python')
    print(f'Exported {count} original Python files.')
