(() => {
  const data = document.getElementById('ascii-data');
  if (!data) return;
  const examples = JSON.parse(data.textContent);
  const demos = [];
  for (const demo of document.querySelectorAll('[data-ascii-demo]')) {
    let {frames, delay} = examples[demo.dataset.asciiDemo];
    const picture = demo.querySelector('.ascii-output');
    const count = demo.querySelector('[data-ascii-index]');
    const plays = demo.querySelectorAll('[data-ascii-play]');
    const step = demo.querySelector('[data-ascii-step]');
    const delayReadout = demo.querySelector('[data-ascii-delay]');
    let index = 0;
    let timer = null;
    const show = () => {
      picture.textContent = frames[index].trimEnd();
      count.textContent = String(index + 1).padStart(2, '0') + ' / ' + String(frames.length).padStart(2, '0');
    };
    const stop = () => {
      clearInterval(timer);
      timer = null;
      plays.forEach(play => { play.disabled = false; });
    };
    plays.forEach(play => play.addEventListener('click', () => {
      demos.forEach(reset => reset());
      ({frames, delay} = examples[play.dataset.asciiVariant || demo.dataset.asciiDemo]);
      plays.forEach(button => {
        if (button.dataset.asciiVariant) button.setAttribute('aria-pressed', String(button === play));
      });
      const pause = Number(play.dataset.asciiPlay) || delay;
      if (delayReadout) delayReadout.textContent = 'sleep(' + (pause / 1000) + ')';
      index = 0;
      show();
      if (frames.length < 2) return;
      play.disabled = true;
      timer = setInterval(() => {
        index += 1;
        show();
        if (index === frames.length - 1) stop();
      }, pause);
    }));
    step.addEventListener('click', () => {
      stop();
      index = (index + 1) % frames.length;
      show();
    });
    demos.push(stop);
  }
  document.getElementById('slides-view')?.addEventListener('lecture:slidechange', () => demos.forEach(stop => stop()));
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) demos.forEach(stop => stop());
  });

  const clock = globalThis.WeatherHackathon;
  for (const arcade of [document.querySelector?.('[data-ascii-timer]'), document.querySelector?.('[data-arcade-timer]')]) {
    if (!arcade || !clock) continue;
    const rounds = Array.from(arcade.querySelectorAll('[data-arcade-round]'));
    const instructions = arcade.querySelectorAll('[data-arcade-instructions]');
    const readout = arcade.querySelector('[data-arcade-clock]');
    const toggle = arcade.querySelector('[data-arcade-toggle]');
    const reset = arcade.querySelector('[data-arcade-reset]');
    const status = arcade.querySelector('[data-arcade-status]');
    const durations = rounds.length ? rounds.map(round => round.dataset.arcadeRound) : [arcade.dataset.asciiTimer];
    const states = durations.map(seconds => clock.reset(Number(seconds) * 1000));
    let active = 0;
    const setText = (node, text) => {
      if (node.textContent !== text) node.textContent = text;
    };
    const renderClock = () => {
      const now = Date.now();
      const state = states[active];
      const left = clock.remaining(state, now);
      if (left === 0 && state.deadline !== null) states[active] = clock.pause(state, now);
      const running = states[active].deadline !== null;
      const paused = !running && left > 0 && left < state.durationMs;
      const ja = document.documentElement.lang === 'ja';
      setText(readout, clock.format(left));
      setText(toggle, running ? (ja ? '一時停止' : 'Pause') :
        paused ? (ja ? '再開' : 'Resume') : (ja ? '開始' : 'Start'));
      setText(status, left === 0 ? (ja ? '時間です' : 'Time is up') :
        running ? (ja ? '進行中' : 'Running') : paused ? (ja ? '一時停止中' : 'Paused') : '');
      toggle.disabled = left === 0;
      arcade.classList.toggle('arcade-time-up', left === 0);
    };
    rounds.forEach((round, index) => {
      round.addEventListener('click', () => {
        if (index === active) return;
        states[active] = clock.pause(states[active], Date.now());
        rounds[active].removeAttribute('aria-current');
        instructions[active].hidden = true;
        active = index;
        round.setAttribute('aria-current', 'step');
        instructions[active].hidden = false;
        renderClock();
      });
    });
    toggle.addEventListener('click', () => {
      const state = states[active];
      states[active] = state.deadline === null ? clock.start(state, Date.now()) : clock.pause(state, Date.now());
      renderClock();
    });
    reset.addEventListener('click', () => {
      states[active] = clock.reset(states[active].durationMs);
      renderClock();
    });
    setInterval(renderClock, 250);
    renderClock();
  }

  const contents = document.querySelector?.('.ascii-contents');
  if (contents) {
    const links = contents.querySelectorAll('a[href]');
    const markLocation = () => links.forEach(link => {
      if (link.hash === location.hash) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
    markLocation();
    window.addEventListener('hashchange', markLocation);
  }
})();
