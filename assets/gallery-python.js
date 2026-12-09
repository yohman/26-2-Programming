/* Replay a reviewed terminal recording. Only text is rendered in the browser. */
const GalleryPython = (() => {
  let recordings, current;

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

  function bilingual(ja, en) {
    return ['ja', 'en'].map((language, index) => {
      const label = document.createElement('span');
      label.className = 'lang-' + language;
      label.textContent = [ja, en][index];
      return label;
    });
  }

  function preview(record) {
    if (current?.id === record.id) return current.host;

    const host = document.createElement('section');
    host.className = 'gallery-python-preview';
    current = { id: record.id, host };

    const screen = document.createElement('pre');
    screen.tabIndex = 0;
    screen.setAttribute('aria-label', 'Python terminal output');
    screen.textContent = record.script_preview || '';
    screen.hidden = !screen.textContent;
    const controls = document.createElement('div');
    controls.className = 'gallery-playback-controls';
    const caption = document.createElement('p');
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'gallery-playback-button';
    button.hidden = true;
    caption.append(...bilingual('実行プレビューを読み込み中…', 'Loading recorded run…'));
    controls.append(caption, button);
    host.append(screen, controls);

    function unavailable() {
      caption.replaceChildren(...bilingual('再生できる出力がありません。', 'No recording available.'));
    }

    loadRecordings().then(data => {
      if (!Object.hasOwn(data, record.id) || !data[record.id]?.frames?.length) return unavailable();
      const { frames, status, adjustment, arguments: args } = data[record.id];
      caption.replaceChildren(...(status === 'complete' ?
        bilingual('Pythonの実行記録', 'Recorded Python run') :
        bilingual('Pythonの実行記録（一部）', 'Excerpt from the Python run')));
      if (adjustment === 'muted') caption.append(...bilingual(' · 音声なし', ' · Audio omitted'));
      if (adjustment === 'no-keyboard') caption.append(...bilingual(' · タイトル行はコメント化、キー入力なし', ' · Title treated as a comment, no keyboard input'));
      if (args?.length) caption.append(' · ', ...bilingual('引数 ', 'Argument '), args.join(' '));
      screen.hidden = false;
      button.hidden = false;

      let frameIndex, elapsed, previous, print, motion, playing = false;
      function setPlaying(value) {
        playing = value;
        const label = value ? bilingual('一時停止', 'Pause') :
          frameIndex === frames.length ? bilingual('最初から再生', 'Replay') : bilingual('再生', 'Play');
        button.replaceChildren(...label);
        previous = undefined;
        if (value) motion = requestAnimationFrame(tick);
        else cancelAnimationFrame(motion);
      }
      function tick(time) {
        if (!host.isConnected) return setPlaying(false);
        elapsed += previous === undefined ? 0 : Math.min(time - previous, 120);
        previous = time;
        while (frameIndex < frames.length && frames[frameIndex][0] <= elapsed) {
          print(frames[frameIndex++][1]);
        }
        if (frameIndex === frames.length) setPlaying(false);
        else motion = requestAnimationFrame(tick);
      }
      function start() {
        screen.replaceChildren();
        print = TerminalOutput.create(screen);
        frameIndex = elapsed = 0;
        setPlaying(true);
      }
      button.onclick = () => {
        if (frameIndex === frames.length) start();
        else setPlaying(!playing);
      };
      start();
    }).catch(unavailable);
    return host;
  }

  return { preview };
})();
