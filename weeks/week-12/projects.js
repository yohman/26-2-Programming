// Python produces all transcripts, charts, puzzle moves and concert frames.
(() => {
  const deck=document.getElementById('slides-view');
  const $=s=>deck.querySelector(s),all=s=>[...deck.querySelectorAll(s)];
  function switchView(parent,control,panel,value){
    for(const b of parent.querySelectorAll('['+control+']')){
      b.setAttribute('aria-pressed',String(b.getAttribute(control)===value));
    }
    for(const item of parent.querySelectorAll('['+panel+']')){
      item.hidden=item.getAttribute(panel)!==value;
    }
  }
  for(const panel of document.querySelectorAll('.lab-panel,.work-example')){
    for(const b of panel.querySelectorAll('[data-case]')){
      b.onclick=()=>{
        switchView(panel,'data-case','data-result',b.dataset.case);
        const map=panel.querySelector('[data-result]:not([hidden]) iframe[data-map]');
        if(map && !map.hasAttribute('src'))map.src=map.dataset.map;
      };
    }
    for(const b of panel.querySelectorAll('[data-city],[data-plan]')){
      b.onclick=()=>{
        for(const option of b.parentElement.querySelectorAll('button')){
          option.setAttribute('aria-pressed',String(option===b));
        }
        const city=panel.querySelector('[data-city][aria-pressed=true]').dataset.city;
        const plan=panel.querySelector('[data-plan][aria-pressed=true]').dataset.plan;
        const result=2*Number(city)+Number(plan);
        for(const item of panel.querySelectorAll('[data-result]'))item.hidden=Number(item.dataset.result)!==result;
      };
    }
    for(const b of panel.querySelectorAll('[data-part]')){
      b.onclick=()=>switchView(panel,'data-part','data-source',b.dataset.part);
    }
  }
  if(!deck)return;

  const board=JSON.parse($('#wave-board').textContent);
  const screen=$('[data-wave]'),seats=all('[data-seat]');
  const score=$('[data-score]'),undo=$('[data-undo]');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let position=0,timer,beat=0,encore=false;
  const historyStack=[];
  function paint(lines){
    screen.textContent='';
    lines.forEach((text,i)=>{
      const line=document.createElement('span');
      line.className='band-'+(lines.length-i);
      line.textContent=text;
      screen.append(line);
    });
  }
  function paintStage(){
    const state=board.states[position];
    paint(board.beams[beat%12].concat(board.lights[state.hands][beat%12],state.steps[beat%2]));
  }
  function showBoard(){
    const state=board.states[position];
    paintStage();
    score.textContent=state.hands+' / 7   ·   '+historyStack.length+' moves';
    undo.disabled=!historyStack.length;
    for(const seat of seats)seat.disabled=!state.moves.length;
  }
  function stop(){
    clearTimeout(timer);
    encore=false;
    for(const seat of seats)seat.classList.remove('chosen');
    showBoard();
  }
  function animate(index){
    encore=true;
    score.textContent='ENCORE!   ·   '+historyStack.length+' moves';
    paint(board.frames[index]);
    if(index+1<board.frames.length)timer=setTimeout(()=>animate(index+1),110);
  }
  function move(n){
    if(!board.states[position].moves.length)return;
    for(const seat of seats)seat.classList.toggle('chosen',seat.dataset.seat===String(n));
    historyStack.push(position);
    position=board.states[position].moves[n-1];
    showBoard();
    if(!board.states[position].moves.length){
      if(reduced.matches)animate(board.frames.length-1);
      else timer=setTimeout(()=>animate(0),350);
    }
  }
  // Keep the speakers and feet moving only when the stage is in view.
  let pulse;
  new IntersectionObserver(([entry])=>{
    clearInterval(pulse);
    if(entry.isIntersecting && !reduced.matches){
      pulse=setInterval(()=>{
        if(encore || document.hidden)return;
        beat++;
        paintStage();
      },350);
    }
  }).observe(screen);
  for(const button of seats)button.onclick=()=>{stop();move(Number(button.dataset.seat));};
  function reset(){position=0;historyStack.length=0;stop();}
  undo.onclick=()=>{position=historyStack.pop()??0;stop();};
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
