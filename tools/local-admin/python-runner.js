/* Display a local Python run as text. The uploaded code never runs in the page. */
const PythonRunner = (() => {
  const colors = ['#abb6c3','#ff828c','#79d9a6','#ffd47b','#8bbcff','#e3a7f6','#7de0df','#f2f6ff'];

  function consoleView(screen) {
    let rows = [[]], row = 0, col = 0, color = '', pending = '', frame = 0;
    function line() { return rows[row] ||= []; }
    function escape(sequence) {
      const action = sequence.at(-1), params = sequence.slice(2,-1).split(';').map(Number);
      const distance = params[0] || 1;
      if (action === 'J' && params[0] === 2) { rows = [[]]; row = col = 0; }
      if (action === 'K') { if (params[0] === 2) rows[row] = []; else line().length = Math.min(col, line().length); }
      if (action === 'H' || action === 'f') { row = Math.min(259, distance - 1); col = Math.min(399, (params[1] || 1) - 1); }
      if (action === 'A') row = Math.max(0, row - distance);
      if (action === 'B') row = Math.min(259, row + distance);
      if (action === 'C') col = Math.min(399, col + distance);
      if (action === 'D') col = Math.max(0, col - distance);
      if (action === 'm') for (const value of params) {
        if (value === 0 || value === 39) color = '';
        if (value >= 30 && value <= 37) color = colors[value - 30];
        if (value >= 90 && value <= 97) color = colors[value - 90];
      }
    }
    function refresh() {
      frame = 0;
      const fragment = document.createDocumentFragment();
      for (let i = 0; i < rows.length; i++) {
        const cells = rows[i] || [];
        let text = '', ink = '';
        function flush() {
          if (!text) return;
          if (ink) {
            const run = document.createElement('span');run.style.color = ink;run.textContent = text;fragment.append(run);
          } else fragment.append(text);
          text = '';
        }
        for (const cell of cells) {
          const next = cell?.color || '';
          if (next !== ink) { flush(); ink = next; }
          text += cell?.char || ' ';
        }
        flush();
        if (i < rows.length-1) fragment.append('\n');
      }
      screen.replaceChildren(fragment);
      screen.scrollTop = screen.scrollHeight;
    }
    return chunk => {
      const input = pending + chunk;
      pending = '';
      for (let i = 0; i < input.length;) {
        const char = String.fromCodePoint(input.codePointAt(i));
        if (char === '\x1b') {
          const match = /^\x1b\[[0-?]*[ -/]*[@-~]/.exec(input.slice(i));
          if (match) { escape(match[0]); i += match[0].length; continue; }
          if (/^\x1b(?:\[[0-?]*[ -/]*)?$/.test(input.slice(i))) { pending = input.slice(i); break; }
        } else if (char === '\r') col = 0;
        else if (char === '\n') {
          row++;col=0;
          if (row >= 260) { rows.shift(); row--; }
          line();
        } else if (char === '\b') col = Math.max(0,col-1);
        else if (char === '\t') col = Math.min(399,col+8-col%8);
        else if (char >= ' ' && char !== '\x7f' && col < 400) line()[col++] = {char,color};
        i += char.length;
      }
      if (!frame) frame = requestAnimationFrame(refresh);
    };
  }

  let active;
  function stop() { active?.abort(); }

  function panel(record, file, index) {
    const host = document.createElement('section');
    host.className = 'review-python';
    host.innerHTML = '<form class="python-controls"><label>引数 <input name="args" placeholder="例: 0.2  10" maxlength="500"></label>'
      + '<button type="submit">▶ 実行</button><button type="button" class="python-stop" disabled>停止</button>'
      + '<details><summary>入力が必要な場合</summary><label>入力する値を1行ずつ<textarea name="stdin" rows="2" maxlength="4000"></textarea></label></details></form>'
      + '<pre class="python-terminal" aria-label="Python の出力" tabindex="0"></pre><p class="review-legend" role="status"></p>';
    const form = host.querySelector('form'), screen = host.querySelector('pre'), status = host.querySelector('[role=status]');
    const run = form.querySelector('[type=submit]'), cancel = form.querySelector('.python-stop');
    const download = document.createElement('a');
    download.className = 'admin-button python-download';
    download.href = fileURL(file.path);
    download.download = file.name;
    download.textContent = '↓ .py を保存';
    cancel.after(download);
    cancel.onclick = stop;
    form.onsubmit = async event => {
      event.preventDefault();
      stop();
      const controller = new AbortController();
      active = controller;
      run.disabled = true;
      cancel.disabled = false;
      screen.replaceChildren();
      const output = consoleView(screen);
      status.textContent = '実行中…';
      try {
        const result = await fetch('/__admin/run-python', {
          method:'POST', signal:controller.signal,
          headers:{'Content-Type':'application/json','X-Admin-Request':'run-python'},
          body:JSON.stringify({id:record.id,file:index,args:form.elements.args.value,stdin:form.elements.stdin.value}),
        });
        if (!result.ok) throw new Error(await result.text());
        const reader = result.body.pipeThrough(new TextDecoderStream()).getReader();
        let buffered = '';
        while (true) {
          const {value,done} = await reader.read();
          if (done) break;
          const messages = (buffered+value).split('\n');
          buffered = messages.pop();
          for (const message of messages) {
            const data = JSON.parse(message);
            if (data.output) output(data.output);
            if (data.error) status.textContent = data.error;
            if ('exit' in data) status.textContent = data.exit === 0 ? '実行完了' : '終了コード '+data.exit;
          }
        }
      } catch (error) {
        status.textContent = controller.signal.aborted ? '停止しました。' : '実行できませんでした。 '+error.message;
      } finally {
        if (active === controller) active = undefined;
        run.disabled = false;
        cancel.disabled = true;
      }
    };
    if (file.source != null) {
      const details = document.createElement('details');
      const summary = document.createElement('summary');summary.textContent = 'Python コード';
      const code = document.createElement('pre');code.className = 'review-code';code.textContent = file.source;
      details.append(summary,code);host.append(details);
    }
    return host;
  }

  window.addEventListener('pagehide', stop);
  return {panel,stop};
})();
