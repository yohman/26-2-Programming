/* Display a local Python run as text. The uploaded code never runs in the page. */
const PythonRunner = (() => {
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
      const output = TerminalOutput.create(screen);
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
