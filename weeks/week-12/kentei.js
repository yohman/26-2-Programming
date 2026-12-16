(() => {
  const deck=document.getElementById('slides-view');
  if(!deck) return;
  const text=(ja,en)=>document.documentElement.lang==='ja'? ja:en;
  // Vote first. Reveal the correct choice and the trace together.
  for (const puzzle of deck.querySelectorAll('.riddle')) {
    const slide=puzzle.closest('.ks'), buttons=[...puzzle.querySelectorAll('button')];
    const reveal=slide.querySelector('[data-reveal]'),reason=slide.querySelector('.reason');
    const mark=visible=>{
      reason.hidden=!visible;
      reveal.setAttribute('aria-expanded',String(visible));
      buttons.forEach((b,i)=>b.classList.toggle('right',visible && i===Number(puzzle.dataset.correct)));
      reveal.querySelector('.ja').textContent=visible?'答えを隠す':'答えを見る';
      reveal.querySelector('.en').textContent=visible?'Hide':'Reveal';
    };
    buttons.forEach(btn=>btn.onclick=()=>{
      buttons.forEach(b=>b.setAttribute('aria-pressed',String(b===btn)));
      mark(true);
    });
    reveal.onclick=()=>{mark(reason.hidden);buttons.forEach(b=>b.setAttribute('aria-pressed','false'));};
  }
  // Return focus to the stage after operating a slide control with a pointer.
  deck.addEventListener('click',event=>{
    const btn=event.target.closest('button');
    if(event.detail && btn && !btn.closest('form,.annotation-tools')) btn.blur();
  });
})();
