// All transcripts, puzzle moves and animation frames come from the Python files.
(() => {
  const deck=document.getElementById('slides-view');
  if(!deck)return;
  const $=s=>deck.querySelector(s),all=s=>[...deck.querySelectorAll(s)];
  function switchView(parent,control,panel,value){
    for(const b of parent.querySelectorAll('['+control+']')){
      b.setAttribute('aria-pressed',String(b.getAttribute(control)===value));
    }
    for(const item of parent.querySelectorAll('['+panel+']')){
      item.hidden=item.getAttribute(panel)!==value;
    }
  }
  for(const panel of all('.lab-panel')){
    for(const b of panel.querySelectorAll('[data-case]')){
      b.onclick=()=>switchView(panel,'data-case','data-result',b.dataset.case);
    }
    for(const b of panel.querySelectorAll('[data-part]')){
      b.onclick=()=>switchView(panel,'data-part','data-source',b.dataset.part);
    }
  }

  const board=JSON.parse($('#wave-board').textContent);
  const screen=$('[data-wave]'),seats=all('[data-seat]');
  let position=0,timer;
  function showBoard(){
    const state=board.states[position];
    screen.textContent=state.text;
    for(const seat of seats)seat.disabled=!state.moves.length;
    screen.classList.remove('encore');
  }
  function stop(){
    clearTimeout(timer);
    for(const seat of seats)seat.classList.remove("chosen");
    showBoard();
  }
  function animate(index){
    screen.textContent=board.frames[index];
    if(index+1<board.frames.length)timer=setTimeout(()=>animate(index+1),120);
    else screen.classList.add('encore');
  }
  function move(n){
    for(const seat of seats)seat.classList.toggle('chosen',seat.dataset.seat===String(n));
    position=board.states[position].moves[n-1];
    showBoard();
    if(!board.states[position].moves.length){
      if(matchMedia('(prefers-reduced-motion: reduce)').matches)animate(board.frames.length-1);
      else timer=setTimeout(()=>animate(0),370);
    }
  }
  for(const button of seats){
    button.onclick=()=>{stop();move(Number(button.dataset.seat));};
  }
  function reset(){position=0;stop();}
  $('[data-again]').onclick=reset;
  $('[data-solve]').onclick=()=>{
    reset();
    const turn=i=>{
      move(board.solution[i]);
      if(i+1<board.solution.length)timer=setTimeout(()=>turn(i+1),700);
    };
    timer=setTimeout(()=>turn(0),330);
  };
  showBoard();
  const tabs=all('[data-pick]');
  function choose(key){
    stop();
    for(const tab of tabs){
      const selected=tab.dataset.pick===key;
      tab.setAttribute('aria-pressed',String(selected));
      document.getElementById(tab.getAttribute('aria-controls')).hidden=!selected;
    }
  }
  const initial=new URL(location.href).searchParams.get('demo');
  choose(tabs.some(tab=>tab.dataset.pick===initial)?initial:'chat');
  tabs.forEach(tab=>tab.onclick=()=>{
    choose(tab.dataset.pick);
    const url=new URL(location.href);
    url.searchParams.set('demo',tab.dataset.pick);
    history.replaceState(null,'',url);
  });
  deck.addEventListener('lecture:slidechange',stop);

  const runs=JSON.parse($('#rule-traces').textContent);
  const waveSource=$('#app-wave [data-source="full"] code').textContent;
  for(const btn of all('[data-reach]')){
    btn.onclick=()=>{
      const run=runs.find(r=>r.reach===Number(btn.dataset.reach));
      const code=$('.rule code');
      code.textContent=run.code;
      window.highlightCoursePython(code);
      for(const b of all('[data-reach]'))b.setAttribute('aria-pressed',String(b===btn));
      $('#wave-after').textContent=run.after;
      const download=$('.form-test a');
      download.href=run.reach===1?'wave.py':'data:text/plain;charset=utf-8,'+encodeURIComponent(waveSource.replace(runs[0].code,run.code)+'\n');
    };
  }
  // A fresh line hides the explanation until the class has had a guess.
  const lineButtons=all('.line-lab [data-line]');
  function selectLine(current){
    for(const line of lineButtons) line.setAttribute('aria-pressed',String(line===current));
    for(const hint of all('.line-lab [data-hint]')){
      hint.hidden=hint.dataset.hint!==current.dataset.line;
      hint.querySelector('details').open=false;
    }
  }
  for(const button of lineButtons){
    window.highlightCoursePython(button.querySelector('code'));
    button.onclick=()=>selectLine(button);
  }
  $('.another-line').onclick=()=>{
    const available=lineButtons.filter(btn=>btn.getAttribute('aria-pressed')!=='true');
    selectLine(available[Math.floor(Math.random()*available.length)]);
  };

})();
