/* Runtime bytes arrive from the parent. Python can only see the worker's memory. */
self.onmessage = async ({data: job}) => {
  const launch = Object.freeze({
    'pyodide.js': 'text/javascript',
    'pyodide.asm.js': 'text/javascript',
    'pyodide.asm.wasm': 'application/wasm',
    'pyodide-lock.json': 'application/json',
    'python_stdlib.zip': 'application/zip',
  });
  const blobs = Object.fromEntries(Object.entries(launch).map(([name, type]) =>
    [job.runtimeBase + name, URL.createObjectURL(new Blob([job.assets[name]], {type}))]));
  const fetchBlob = self.fetch.bind(self);
  const importBlob = self.importScripts.bind(self);
  function localAsset(request) {
    const key = typeof request === 'string' ? request : request.url || String(request);
    if (!Object.hasOwn(blobs, key)) throw new Error('External resources are unavailable to Python previews');
    return blobs[key];
  }
  self.fetch = (request, options) => fetchBlob(localAsset(request), options);
  self.importScripts = (...urls) => importBlob(...urls.map(localAsset));

  try {
    self.importScripts(job.runtimeBase + 'pyodide.js');
    const pyodide = await self.loadPyodide({indexURL: job.runtimeBase, jsglobals: Object.create(null)});
    const frames = [];
    let elapsed = 0, size = 0, limited = false;
    function emit(text) {
      size += text.length;
      if (size > 150_000 || frames.length >= 1000) { limited = true; return false; }
      const at = Math.round(elapsed);
      if (frames.at(-1)?.[0] === at) frames.at(-1)[1] += text;
      else frames.push([at, text]);
      return true;
    }
    function advance(seconds) {
      elapsed += seconds * 1000;
      if (elapsed <= 16_000) return true;
      limited = true;
      return false;
    }
    for (const [name, value] of Object.entries({
      source: job.source, filename: job.filename, mode: job.mode, input_value: job.value, emit, advance,
    })) pyodide.globals.set(name, value);
    pyodide.runPython(PYTHON_DRIVER);
    self.postMessage({frames, status: limited ? 'excerpt' : 'complete'});
  } catch (error) {
    self.postMessage({error: 'runner'});
  }
};

const PYTHON_DRIVER = `
import builtins
import io
import math
import os
import sys
import time
import traceback

class PreviewLimit(BaseException):
    pass

class Terminal(io.TextIOBase):
    def write(self, text):
        if not emit(text):
            raise PreviewLimit()
        return len(text)

    def isatty(self):
        return True

class Input(io.StringIO):
    def isatty(self):
        return True

def wait(seconds):
    if not math.isfinite(seconds) or seconds < 0:
        raise ValueError("sleep length must be finite and nonnegative")
    if not advance(seconds):
        raise PreviewLimit()

def system(command):
    if command.strip() in {"clear", "cls"}:
        sys.stdout.write("\\x1b[2J\\x1b[H")
        return 0
    return 0 if not command.strip() else 1

def run():
    sys.argv = [filename, input_value] if mode == "argv" else [filename]
    sys.stdin = Input(input_value + "\\n0\\n" if mode == "stdin" else "")
    sys.stdout = sys.stderr = Terminal()
    time.sleep = wait
    os.system = system
    try:
        exec(compile(source, filename, "exec"), {"__name__": "__main__", "__file__": filename})
    except PreviewLimit:
        pass
    except SystemExit as error:
        if error.code not in (None, 0):
            print(error.code)
    except Exception:
        traceback.print_exc(limit=3)

run()
`;
