/* Replay a reviewed terminal recording. Only text is rendered in the browser. */
const GalleryPython = (() => {
  let recordings, inputSettings, files, current;

  const glyphs = {
    enter: '<path d="M13 4v5H3m4-4L3 9l4 4"/>',
    pause: '<path d="M6 4v8m4-8v8"/>',
    play: '<path d="m6 4 6 4-6 4Z" fill="currentColor" stroke="none"/>',
    replay: '<path d="M3 7a5 5 0 1 1 1.2 4.7M3 3.5v4h4"/>',
    download: '<path d="M8 2v8m-3-3 3 3 3-3M3 12v2h10v-2"/>',
    code: '<path d="m5.5 5-3 3 3 3m5-6 3 3-3 3"/>',
  };

  function icon(name) {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', '0 0 16 16');
    svg.setAttribute('aria-hidden', 'true');
    svg.setAttribute('fill', 'none');
    svg.setAttribute('stroke', 'currentColor');
    svg.setAttribute('stroke-width', '1.3');
    svg.setAttribute('stroke-linecap', 'round');
    svg.setAttribute('stroke-linejoin', 'round');
    svg.innerHTML = glyphs[name];
    return svg;
  }

  function loadRecordings() {
    if (!recordings) recordings = fetch('submissions/python-replays.json')
      .then(response => {
        if (!response.ok) throw new Error('Recording unavailable');
        return response.json();
      })
      .catch(error => {
        recordings = undefined;
        throw error;
      });
    return recordings;
  }

  async function getRecording(id) {
    const data = await loadRecordings();
    return Object.hasOwn(data, id) ? data[id] : null;
  }

  function createPlayback(screen, frames, { onState, onFrame } = {}) {
    let frameIndex = 0, elapsed = 0, previous, print, motion, playing = false;
    const finished = () => frameIndex === frames.length;

    function setPlaying(value) {
      playing = value;
      previous = undefined;
      onState?.(playing, finished());
      if (value) motion = requestAnimationFrame(tick);
      else cancelAnimationFrame(motion);
    }
    function tick(time) {
      if (!screen.isConnected) return setPlaying(false);
      elapsed += previous === undefined ? 0 : Math.min(time - previous, 120);
      previous = time;
      while (frameIndex < frames.length && frames[frameIndex][0] <= elapsed) {
        print(frames[frameIndex++][1]);
      }
      if (finished()) setPlaying(false);
      else motion = requestAnimationFrame(tick);
    }
    function start() {
      screen.replaceChildren();
      print = TerminalOutput.create(screen, onFrame);
      frameIndex = elapsed = 0;
      setPlaying(true);
    }
    return {
      start,
      stop: () => setPlaying(false),
      toggle: () => { if (finished()) start(); else setPlaying(!playing); },
    };
  }

  function bindThumbnail(card, thumb, record) {
    let request = 0;
    let cleanup;

    function stop() {
      request++;
      cleanup?.();
      cleanup = undefined;
    }

    async function start() {
      if (cleanup || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
      const pending = ++request;
      try {
        const recording = await getRecording(record.id);
        if (pending !== request || !thumb.isConnected || !recording?.frames?.length) return;

        const panel = document.createElement('div');
        panel.className = 'gallery-thumb-playback';
        const screen = document.createElement('pre');
        panel.append(screen);
        thumb.append(panel);
        let scale = 1;
        const player = createPlayback(screen, recording.frames, { onFrame: () => {
          // Fit the recording inside the tile without zooming back in between frames.
          scale = Math.min(scale, (panel.clientWidth - 16) / (screen.offsetWidth || 1),
            (panel.clientHeight - 16) / (screen.offsetHeight || 1));
          screen.style.transform = 'scale(' + Math.max(0, scale) + ')';
        }});
        cleanup = () => { player.stop(); panel.remove(); };
        player.start();
      } catch {
        // Keep the still thumbnail when a recording cannot be loaded.
      }
    }

    card.addEventListener('pointerenter', event => { if (event.pointerType !== 'touch') start(); });
    card.addEventListener('pointerleave', stop);
    card.addEventListener('focus', () => { if (card.matches(':focus-visible')) start(); });
    card.addEventListener('blur', stop);
  }

  function bilingual(ja, en) {
    return ['ja', 'en'].map((language, index) => {
      const label = document.createElement('span');
      label.className = 'lang-' + language;
      label.textContent = [ja, en][index];
      return label;
    });
  }

  function labelAction(control, glyph, ja, en) {
    const label = document.createElement('span');
    label.className = 'sr-only';
    label.append(...bilingual(ja, en));
    control.title = ja + ' / ' + en;
    control.replaceChildren(icon(glyph), label);
  }

  function addInputs(record, actions, run) {
    if (!inputSettings) inputSettings = fetch('submissions/python-inputs.json?v=20261210-live')
      .then(response => {
        if (!response.ok) throw new Error('Input settings unavailable');
        return response.json();
      })
      .catch(() => { inputSettings = undefined; });

    inputSettings.then(index => {
      if (!index || !Object.hasOwn(index, record.id)) return;
      const config = index[record.id];
      const form = document.createElement('form');
      form.className = 'gallery-python-input';
      const label = document.createElement('label');
      label.append(...bilingual(...config.label));
      const input = document.createElement('input');
      input.type = 'text';
      input.inputMode = config.numeric ? 'numeric' : 'text';
      input.value = config.default;
      input.placeholder = config.example;
      input.maxLength = 80;
      input.required = true;
      input.autocomplete = 'off';
      input.spellcheck = false;
      label.append(input);
      const submit = document.createElement('button');
      submit.type = 'submit';
      submit.className = 'gallery-action';
      labelAction(submit, 'enter', '入力して実行', 'Run with this input');
      form.append(label, submit);
      form.onsubmit = event => {
        event.preventDefault();
        run(input.value, config.mode);
      };
      actions.prepend(form);
    });
  }

  function sourceFiles() {
    if (!files) files = fetch('submissions/python/index.json')
      .then(response => {
        if (!response.ok) throw new Error('Source listing unavailable');
        return response.json();
      })
      .catch(() => { files = undefined; });
    return files;
  }

  function sourceURL(record, file) {
    return 'submissions/python/' + record.id + '.py?v=' + encodeURIComponent(file.revision);
  }

  async function readSource(url, file, signal) {
    const response = await fetch(url, {signal});
    if (!response.ok) throw new Error('Source unavailable');
    return new TextDecoder(file.encoding).decode(await response.arrayBuffer());
  }

  function addSource(record, actions, host) {
    if (!/^[a-f0-9]{20}$/.test(record.id)) return;
    sourceFiles().then(index => {
      if (!index || !Object.hasOwn(index, record.id)) return;
      const file = index[record.id];
      const url = sourceURL(record, file);
      const download = document.createElement('a');
      download.className = 'gallery-action gallery-python-download';
      download.href = url;
      download.download = file.name;
      labelAction(download, 'download', '.py を保存', 'Download .py');

      const codeButton = document.createElement('button');
      codeButton.type = 'button';
      codeButton.className = 'gallery-action gallery-source-toggle';
      codeButton.setAttribute('aria-expanded', 'false');
      codeButton.setAttribute('aria-controls', 'python-source-' + record.id);
      labelAction(codeButton, 'code', 'コードを見る', 'View code');

      const panel = document.createElement('div');
      panel.className = 'gallery-python-source';
      panel.id = 'python-source-' + record.id;
      panel.hidden = true;
      const loading = document.createElement('p');
      loading.setAttribute('role', 'status');
      loading.append(...bilingual('読み込み中…', 'Loading code…'));
      panel.append(loading);

      let sourceLoad;
      codeButton.onclick = () => {
        panel.hidden = !panel.hidden;
        codeButton.setAttribute('aria-expanded', String(!panel.hidden));
        if (panel.hidden) labelAction(codeButton, 'code', 'コードを見る', 'View code');
        else labelAction(codeButton, 'code', 'コードを閉じる', 'Hide code');
        if (panel.hidden || sourceLoad) return;
        loading.replaceChildren(...bilingual('読み込み中…', 'Loading code…'));
        sourceLoad = readSource(url, file).then(source => {
          const pre = document.createElement('pre');
          pre.tabIndex = 0;
          const code = document.createElement('code');
          code.innerHTML = notebookCodeHtml(source);
          pre.append(code);
          panel.replaceChildren(pre);
        }).catch(() => {
          sourceLoad = undefined;
          loading.replaceChildren(...bilingual('コードを読み込めませんでした。', 'Unable to load the code.'));
        });
      };

      actions.append(download, codeButton);
      host.append(panel);
    });
  }

  function preview(record) {
    if (current?.id === record.id) return current.host;

    const host = document.createElement('section');
    host.className = 'gallery-python-preview';
    current = { id: record.id, host };

    const screen = document.createElement('pre');
    screen.className = 'gallery-terminal';
    screen.tabIndex = 0;
    screen.setAttribute('aria-label', 'Python terminal output');
    screen.textContent = record.script_preview || '';
    screen.hidden = !screen.textContent;
    const controls = document.createElement('div');
    controls.className = 'gallery-playback-controls';
    const caption = document.createElement('p');
    caption.className = 'sr-only';
    caption.setAttribute('role', 'status');
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'gallery-action gallery-playback-button';
    button.hidden = true;
    caption.append(...bilingual('実行プレビューを読み込み中…', 'Loading recorded run…'));
    const actions = document.createElement('div');
    actions.className = 'gallery-python-actions';
    actions.append(button);
    controls.append(caption, actions);
    host.append(screen, controls);
    addSource(record, actions, host);

    function unavailable() {
      caption.classList.remove('sr-only');
      caption.replaceChildren(...bilingual('再生できる出力がありません。', 'No recording available.'));
    }

    let player, activeRun;
    function play(recording) {
      if (!recording?.frames?.length) return unavailable();
      const { frames, status, adjustment, arguments: args, live } = recording;
      caption.classList.add('sr-only');
      caption.replaceChildren(...(live ? bilingual('Pythonの実行結果', 'Python run output') : status === 'complete' ?
        bilingual('Pythonの実行記録', 'Recorded Python run') :
        bilingual('Pythonの実行記録（一部）', 'Excerpt from the Python run')));
      if (adjustment === 'muted') caption.append(...bilingual(' · 音声なし', ' · Audio omitted'));
      if (adjustment === 'no-keyboard') caption.append(...bilingual(' · タイトル行はコメント化、キー入力なし', ' · Title treated as a comment, no keyboard input'));
      if (args?.length) caption.append(' · ', ...bilingual('引数 ', 'Argument '), args.join(' '));
      screen.hidden = false;
      button.hidden = false;

      player?.stop();
      player = createPlayback(screen, frames, { onState: (playing, finished) => {
        if (playing) labelAction(button, 'pause', '一時停止', 'Pause');
        else if (finished) labelAction(button, 'replay', '最初から再生', 'Replay');
        else labelAction(button, 'play', '再生', 'Play');
      }});
      button.onclick = () => player.toggle();
      player.start();
    }
    async function runInput(value, mode) {
      activeRun?.abort();
      const controller = new AbortController();
      const {signal} = controller;
      activeRun = controller;
      player?.stop();
      screen.hidden = button.hidden = false;
      screen.replaceChildren(...bilingual('Pythonを起動しています…', 'Starting Python…'));
      labelAction(button, 'pause', '停止', 'Stop');
      button.onclick = () => controller.abort();

      try {
        const index = await sourceFiles();
        if (!index || !Object.hasOwn(index, record.id)) throw new Error('Source unavailable');
        const file = index[record.id];
        const source = await readSource(sourceURL(record, file), file, signal);
        const output = await GalleryLivePython.run({source, filename: file.name, mode, value}, signal);
        if (signal.aborted) return;
        if (!output.frames.length) output.frames.push([0, '']);
        play({...output, live: true});
      } catch (error) {
        if (activeRun !== controller) return;
        screen.replaceChildren(...(signal.aborted ? bilingual('停止しました。', 'Stopped.') :
          bilingual('Pythonを実行できませんでした。', 'Unable to run Python.')));
        labelAction(button, 'replay', 'もう一度実行', 'Run again');
        button.onclick = () => runInput(value, mode);
      } finally {
        if (activeRun === controller) activeRun = undefined;
      }
    }

    getRecording(record.id).then(recording => {
      play(recording);
      addInputs(record, actions, runInput);
    }).catch(unavailable);
    return host;
  }

  return { preview, bindThumbnail };
})();
