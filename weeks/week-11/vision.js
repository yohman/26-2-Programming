(() => {
  const payload = document.getElementById('vision-data');
  if (!payload) return;
  const runs = JSON.parse(payload.textContent);
  for (const lab of document.querySelectorAll('[data-vision-lab]')) {
    const buttons = [...lab.querySelectorAll('[data-vision-choice]')];
    const image = lab.querySelector('[data-vision-image]');
    const original = lab.querySelector('[data-vision-original]');
    const code = lab.querySelector('[data-vision-code] code');
    const summary = lab.querySelector('[data-vision-summary]');
    let selected;
    let showOriginal = false;

    function showImage() {
      image.src = showOriginal ? selected.photo : selected.output;
      image.alt = showOriginal ? 'Input photo' : 'Python output with green face boxes';
      original.setAttribute('aria-pressed', String(showOriginal));
    }

    function show(button) {
      const run = runs[button.dataset.visionChoice];
      if (!run) return;
      selected = run;
      showOriginal = false;
      buttons.forEach(choice => choice.setAttribute('aria-pressed', String(choice === button)));
      showImage();
      summary.textContent = run.summary;
      code.textContent = lab.closest('[data-ink-id="w11-vision-tune"]')
        ? 'faces = detector.detectMultiScale(\n'
          + `    gray, scaleFactor=${run.scale},\n`
          + `    minNeighbors=${run.neighbors}, minSize=(${run.size}, ${run.size})\n`
          + ')'
        : `photo = "${run.photo}"`;
      window.highlightCoursePython?.(code);
    }

    buttons.forEach(button => button.addEventListener('click', () => show(button)));
    original.addEventListener('click', () => {
      if (!selected) return;
      showOriginal = !showOriginal;
      showImage();
    });
    if (buttons.length) show(buttons[0]);
  }
})();

(() => {
  const toc = document.querySelector('[data-vision-toc]');
  if (!toc) return;
  const menu = toc.closest('details');
  const compact = window.matchMedia('(max-width: 760px)');
  const links = [...toc.querySelectorAll('a[href]')];
  const sections = [...document.querySelectorAll('[data-vision-topic]')];

  function showCurrentLink() {
    const link = toc.querySelector('[aria-current="location"]');
    if (!link || !menu.open) return;
    const bounds = toc.getBoundingClientRect();
    const item = link.getBoundingClientRect();
    if (item.top < bounds.top) toc.scrollTop += item.top - bounds.top - 8;
    if (item.bottom > bounds.bottom) toc.scrollTop += item.bottom - bounds.bottom + 8;
  }

  function selectTopic() {
    const requested = location.hash.slice(1);
    const active = sections.find(section => section.id === requested) || sections[0];
    for (const section of sections) section.hidden = section !== active;
    for (const link of links) {
      if (link.hash === '#' + active.id) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    }
    showCurrentLink();
    return active;
  }

  for (const link of links) {
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      if (location.hash !== link.hash) history.pushState(null, '', link.hash);
      if (compact.matches) menu.open = false;
      const topic = selectTopic();
      topic.querySelector('h2').focus({preventScroll: true});
      window.scrollTo({top: 0});
    });
  }

  function adjustMenu() {
    menu.open = !compact.matches;
  }

  compact.addEventListener('change', adjustMenu);
  menu.addEventListener('toggle', showCurrentLink);
  window.addEventListener('hashchange', selectTopic);
  window.addEventListener('popstate', selectTopic);
  adjustMenu();
  selectTopic();
})();

document.querySelectorAll('[data-vision-switch]').forEach(group => {
  const buttons = [...group.querySelectorAll('[data-vision-select]')];
  const panels = [...group.querySelectorAll('[data-vision-panel]')];
  for (const button of buttons) {
    button.addEventListener('click', () => {
      for (const control of buttons) control.setAttribute('aria-pressed', String(control === button));
      for (const panel of panels) panel.hidden = panel.dataset.visionPanel !== button.dataset.visionSelect;
    });
  }
});

document.getElementById('slides-view')?.addEventListener('lecture:slidechange', () => {
  document.querySelectorAll('.vision-slide[hidden] .vision-video').forEach(video => video.pause());
});

document.querySelectorAll('.vision-deck .vision-video').forEach(video => {
  video.addEventListener('touchstart', event => event.stopPropagation(), { passive: true });
  video.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') event.stopPropagation();
  });
});
