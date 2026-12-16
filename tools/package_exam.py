"""Build the offline form from a private paper. Never put the result on Pages."""
from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "weeks/week-14"


def package(source, destination):
    for path in (source, destination):
        resolved = path.resolve()
        if resolved.is_relative_to(ROOT) and not resolved.is_relative_to(ROOT / "admin"):
            raise ValueError("Keep exam files outside the site or in the ignored admin folder")
    paper = json.loads(source.read_text(encoding="utf-8"))
    html = (TEMPLATE / "exam.html").read_text(encoding="utf-8")
    marker = '<script id="paper" type="application/json">'
    before, data = html.split(marker)
    example, after = data.split("</script>", 1)
    practice = json.loads(example)
    def structure(data):
        return [(q["level"], q["kind"], q["points"], len(q.get("items", [])),
                 len(q.get("options", [])), bool(q.get("followUp"))) for q in data["questions"]]

    if paper["edition"] != "final" or structure(paper) != structure(practice):
        raise ValueError("The final paper must follow the practice form's question structure")
    payload = json.dumps(paper, ensure_ascii=False, indent=2).replace("<", r"\u003c")
    html = before + marker + payload + "</script>" + after
    html, removed = re.subn(r'<script src="practice-grader\.js(?:\?[^"]*)?"></script>', '', html)
    if removed != 1:
        raise ValueError("Expected exactly one practice-only grader")
    css = (TEMPLATE / "exam.css").read_text(encoding="utf-8")
    js = (TEMPLATE / "exam.js").read_text(encoding="utf-8")
    html, styles = re.subn(r'<link rel="stylesheet" href="exam\.css(?:\?[^"]*)?">',
                           lambda _: f"<style>{css}</style>", html)
    html, scripts = re.subn(r'<script src="exam\.js(?:\?[^"]*)?"></script>',
                            lambda _: f"<script>{js}</script>", html)
    if (styles, scripts) != (1, 1):
        raise ValueError("Missing offline exam stylesheet or script")
    destination.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python tools/package_exam.py PRIVATE_PAPER.json PRIVATE_FORM.html")
    package(Path(sys.argv[1]), Path(sys.argv[2]))
