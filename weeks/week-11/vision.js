(() => {
  const payload = document.getElementById('vision-data');
  if (!payload) return;
  const runs = JSON.parse(payload.textContent);
  for (const lab of document.querySelectorAll('[data-vision-lab]')) {
    const buttons = [...lab.querySelectorAll('[data-vision-choice]')];
    const image = lab.querySelector('[data-vision-image]');
    const original = lab.querySelector('[data-vision-original]');
    const code = lab.querySelector('[data-vision-code]');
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
