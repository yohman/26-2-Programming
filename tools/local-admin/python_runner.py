"""Local, bounded execution of a selected submission; importing does not run it."""

import ast
import codecs
from contextlib import ExitStack
import errno
import fcntl
import json
import os
from pathlib import Path
import pty
import re
import select
import shlex
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import termios
import threading
from time import monotonic
import tokenize


LIMIT_SECONDS = 25
LIMIT_OUTPUT = 256 * 1024
RUN_SLOT = threading.Lock()
MAC_SANDBOX = Path("/usr/bin/sandbox-exec")

# Run this trusted wrapper inside the OS sandbox before loading any submission.
LAUNCHER = """
import os
import resource
import runpy
import sys

resource.setrlimit(resource.RLIMIT_CPU, (8, 8))
resource.setrlimit(resource.RLIMIT_FSIZE, (16 * 1024 * 1024,) * 2)
resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

def clear(command):
    if command.strip() in {"clear", "cls"}:
        print("\\x1b[2J\\x1b[H", end="", flush=True)
        return 0
    print("External commands are unavailable in this runner.", file=sys.stderr)
    return 1

os.system = clear
sys.argv = sys.argv[1:]
sys.path.insert(0, os.getcwd())
runpy.run_path(sys.argv[0], run_name="__main__")
"""


def submitted_name(path):
    return re.sub(r'^\d{8,12}_\d+_\d+_', '', path.name)


def read_python(path):
    if path.stat().st_size > LIMIT_OUTPUT:
        raise ValueError("Python file is too large for the preview.")
    try:
        with tokenize.open(path) as handle:
            return handle.read()
    except (LookupError, UnicodeError, SyntaxError):
        return path.read_text(encoding="cp932")


def visual_sample(source):
    """Extract decorative strings for the class gallery without executing code."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return ""
    candidates = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.List, ast.Tuple)) and all(
            isinstance(item, ast.Constant) and isinstance(item.value, str) for item in node.elts
        ):
            value = "\n".join(item.value for item in node.elts)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            value = node.value
        else:
            continue
        lines = []
        for line in value.strip("\n").splitlines()[:10]:
            if re.search(r'\d|[^\W\d_]{3}|://|[\x00-\x08\x0b-\x1f]', line):
                break
            if line.strip() and not re.search(r'[^\w\s]', line):
                break
            lines.append(line[:100].rstrip())
        art = "\n".join(lines).strip("\n")
        if len(art.strip()) >= 4 and len(re.findall(r'[^\w\s]', art)) >= 3:
            candidates.append(art)
    return max(candidates, key=lambda text: (text.count("\n"), len(text)), default="")


def resolve_attachment(admin, relative):
    path = (admin / relative).resolve()
    if not path.is_relative_to(admin):
        raise ValueError("File is outside the submission folder.")
    parts = path.relative_to(admin).parts
    if not parts or not re.fullmatch(r"week[-_]?0?\d+", parts[0]) or not path.is_file():
        raise ValueError("Submission file was not found.")
    return path


def script_request(admin, index_path, request):
    record_id = request.get("id")
    number = request.get("file")
    if not isinstance(record_id, str) or not re.fullmatch(r"[a-f0-9]{20}", record_id):
        raise ValueError("Invalid submission.")
    if type(number) is not int or number < 0:
        raise ValueError("Invalid Python file.")
    index = json.loads(index_path.read_text())
    if not any(entry.get("id") == record_id for week in index["weeks"] for entry in week["submissions"]):
        raise ValueError("Reload the submission list before trying again.")
    record = json.loads((index_path.parent / record_id / "submission.json").read_text())
    files = record["attachments"]
    if number >= len(files) or files[number]["type"] != "PY":
        raise ValueError("Select an uploaded .py file.")
    script = resolve_attachment(admin, files[number]["path"])
    if script.suffix.lower() != ".py" or script.stat().st_size > LIMIT_OUTPUT:
        raise ValueError("Invalid Python file or file is too large.")
    raw_args, stdin = request.get("args", ""), request.get("stdin", "")
    if not isinstance(raw_args, str) or len(raw_args) > 500 or "\0" in raw_args:
        raise ValueError("Arguments are too long or invalid.")
    if not isinstance(stdin, str) or len(stdin) > 4000:
        raise ValueError("Input is too long.")
    return script, files, shlex.split(raw_args), stdin


def profile(work):
    python = Path(sys.executable).absolute()
    reads = ["/System", "/usr/lib", "/private/var/db/dyld", "/Library/Apple",
             Path(sys.base_prefix).resolve(), Path(sys.prefix).resolve(), work]
    subpaths = " ".join("(subpath " + json.dumps(str(path)) + ")" for path in reads)
    executable = " ".join("(literal " + json.dumps(str(path)) + ")" for path in {python, python.resolve()})
    return (
        '(version 1)(deny default)(deny network*)(allow sysctl-read)(allow file-read-metadata)'
        f'(allow process-exec {executable})'
        f'(allow file-read* (literal "/") {subpaths} (literal "/dev/null") (literal "/dev/urandom"))'
        f'(allow file-write* (subpath {json.dumps(str(work))}) (literal "/dev/null"))'
    )


def stop(process):
    if process.poll() is None:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    process.wait()


def stream(admin, script, attachments, args, stdin, *, include_stderr=True):
    """Yield output and status records. The command has no network or personal files."""
    if sys.platform != "darwin" or not MAC_SANDBOX.is_file():
        yield {"error": "The macOS sandbox is unavailable."}
        return
    # Give a disconnected review time to stop before trying its replacement.
    if not RUN_SLOT.acquire(timeout=1):
        yield {"error": "Another Python submission is running."}
        return
    try:
        with tempfile.TemporaryDirectory(prefix="course-python-") as directory, ExitStack() as cleanup:
            work = Path(directory).resolve()
            entry = work / submitted_name(script)
            for attachment in attachments:
                path = resolve_attachment(admin, attachment["path"])
                destination = work / submitted_name(path)
                if path.stat().st_size <= 8 * 1024 * 1024 and not destination.exists():
                    shutil.copyfile(path, destination)
            # Always run the exact attachment selected when filenames overlap.
            shutil.copyfile(script, entry)
            input_file = cleanup.enter_context(tempfile.TemporaryFile(dir=work))
            if stdin:
                input_file.write((stdin.rstrip("\n") + "\n").encode())
                input_file.seek(0)
            master, slave = pty.openpty()
            cleanup.callback(os.close, master)
            cleanup.callback(os.close, slave)
            fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 26, 100, 0, 0))
            process = subprocess.Popen(
                [str(MAC_SANDBOX), "-p", profile(work), sys.executable, "-I", "-B", "-u",
                 "-c", LAUNCHER, entry.name, *args],
                cwd=work, stdin=input_file, stdout=slave,
                stderr=slave if include_stderr else subprocess.DEVNULL, start_new_session=True,
                env={"HOME": str(work), "TMPDIR": str(work), "PATH": "",
                     "TERM": "xterm-256color", "LANG": "en_US.UTF-8", "MPLBACKEND": "Agg"},
            )
            cleanup.callback(stop, process)
            decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
            deadline = monotonic() + LIMIT_SECONDS
            received = 0
            yield {"running": True}
            while monotonic() < deadline:
                if not select.select([master], [], [], .25)[0]:
                    if process.poll() is not None:
                        break
                    yield {"heartbeat": True}
                    continue
                try:
                    data = os.read(master, 4096)
                except OSError as error:
                    if error.errno != errno.EIO:
                        raise
                    break
                if not data:
                    break
                received += len(data)
                output = decoder.decode(data)
                if output:
                    yield {"output": output}
                if received >= LIMIT_OUTPUT:
                    yield {"error": "Stopped after reaching the output limit."}
                    return
            if tail := decoder.decode(b"", final=True):
                yield {"output": tail}
            if monotonic() >= deadline:
                yield {"error": "Stopped after 25 seconds."}
                return
            yield {"exit": process.wait(timeout=1)}
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        yield {"error": str(error)}
    finally:
        RUN_SLOT.release()
