/* Give each run an opaque origin and a fresh worker with no external network access. */
const GalleryLivePython = (() => {
  const runtimeBase = 'https://cdn.jsdelivr.net/pyodide/v0.29.4/full/';
  const integrity = {
    'pyodide.js': 'sha384-wkkA2EvfjhI/Ka1xso+9XYjVf5am63bStLbKX4X5gkFcHcfY5QLUMsFf7AsnoXCU',
    'pyodide.asm.js': 'sha384-IrtCi8LbaIRVombLv3qRhcVvKgO4pWA/DW2sULOF6kYao+TEHIIRFWVnsJkmYDwn',
    'pyodide.asm.wasm': 'sha384-a5lWtbti0CA8KyqgVA/xfDmkS2AXbcUaRQ3YJo/UWD0fZqfs1HJZPA3JICU9WwWB',
    'pyodide-lock.json': 'sha384-xDHcZeNLjl7+brzrlYDRbrxe3I9kROtVuWNljcqvsUtLl47M+jg2UGQ13S7KV5Xc',
    'python_stdlib.zip': 'sha384-Njy8v1YoUI5VFDRgunoUG1jbPVo1PX9Co5310B9Xh4uyGHZpwMguBf/MQZpm5xjC',
  };
  const policy = "default-src 'none'; script-src 'unsafe-inline' 'wasm-unsafe-eval' blob:; worker-src blob:; connect-src blob:; base-uri 'none'; form-action 'none'";
  const sandbox = `<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="${policy}">
<script>
addEventListener('message', function start(event) {
  if (event.source !== parent || event.data?.type !== 'gallery-python-run') return;
  removeEventListener('message', start);
  const job = event.data;
  const url = URL.createObjectURL(new Blob([job.worker], {type:'text/javascript'}));
  const worker = new Worker(url);
  URL.revokeObjectURL(url);
  const send = message => parent.postMessage(message, event.origin);
  worker.onmessage = ({data}) => { worker.terminate(); send(data); };
  worker.onerror = () => { worker.terminate(); send({error:'runner'}); };
  worker.postMessage(job);
});
</script>`;

  let runtime;
  function fetchRuntime() {
    if (!runtime) runtime = Promise.all(Object.entries(integrity).map(async ([name, hash]) => {
      const response = await fetch(runtimeBase + name, {
        integrity: hash, mode: 'cors', credentials: 'omit', signal: AbortSignal.timeout(20_000),
      });
      if (!response.ok) throw new Error('Runtime download failed');
      return [name, await response.arrayBuffer()];
    })).then(Object.fromEntries).catch(error => { runtime = undefined; throw error; });
    return runtime;
  }

  let workerCode;
  function fetchWorker() {
    if (!workerCode) workerCode = fetch('assets/gallery-python-worker.js?v=20261210-live', {
      signal: AbortSignal.timeout(15_000),
    }).then(response => {
      if (!response.ok) throw new Error('Python worker unavailable');
      return response.text();
    }).catch(error => { workerCode = undefined; throw error; });
    return workerCode;
  }

  async function run(job, signal) {
    const [assets, worker] = await Promise.all([fetchRuntime(), fetchWorker()]);
    signal.throwIfAborted();
    return new Promise((resolve, reject) => {
      const frame = document.createElement('iframe');
      frame.hidden = true;
      frame.title = 'Python preview';
      frame.sandbox = 'allow-scripts';
      frame.srcdoc = sandbox;

      function finish(error, result) {
        clearTimeout(deadline);
        window.removeEventListener('message', receive);
        signal.removeEventListener('abort', cancel);
        frame.remove();
        if (error) reject(error);
        else resolve(result);
      }
      function cancel() { finish(signal.reason); }
      function receive(event) {
        if (event.source !== frame.contentWindow || event.origin !== 'null') return;
        const result = event.data;
        if (result?.error || !Array.isArray(result?.frames) || result.frames.length > 1000) {
          finish(new Error('Could not run the Python preview'));
        } else {
          finish(null, result);
        }
      }

      const deadline = setTimeout(() => finish(new Error('Python run timed out')), 15_000);
      signal.addEventListener('abort', cancel, {once: true});
      window.addEventListener('message', receive);
      frame.addEventListener('load', () => {
        frame.contentWindow.postMessage({type: 'gallery-python-run', runtimeBase, assets, worker, ...job}, '*');
      }, {once: true});
      document.body.append(frame);
    });
  }

  return {run};
})();
