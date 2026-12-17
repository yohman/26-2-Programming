// Presentation controls only. All program output comes from the .py files.
(() => {
  const deck=document.getElementById('slides-view');
  if(!deck)return;
  const $=s=>deck.querySelector(s),all=s=>[...deck.querySelectorAll(s)];
  const tabs=all('[data-pick]');
  let timer;
  const frames=JSON.parse($('#wave-frames').textContent);
  const replay=$('.replay'),screen=$('[data-wave]');
  function stop(){clearTimeout(timer);}
  replay.onclick=()=>{
    stop();
    let i=0;
    function show(){
      screen.textContent=frames[i++];
      if(i<frames.length)timer=setTimeout(show,Number(replay.dataset.delay));
    }
    show();
  };
  function choose(key){
    stop();
    tabs.forEach(tab=>{
      const selected=tab.dataset.pick===key;
      tab.setAttribute('aria-pressed',String(selected));
      document.getElementById(tab.getAttribute('aria-controls')).hidden=!selected;
    });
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

  const runs=JSON.parse($('#form-traces').textContent);
  for(const btn of all('[data-tasks]')){
    btn.onclick=()=>{
      const run=runs.find(r=>r.tasks===Number(btn.dataset.tasks));
      const code=$('.rule code');
      code.textContent=run.code;
      window.highlightCoursePython(code);
      for(const b of all('[data-tasks]'))b.setAttribute('aria-pressed',String(b===btn));
      $('#life-output').textContent=run.forms.join('\n');
      const download=$('.form-test a');
      download.href=run.tasks===3?'life.py':'data:text/plain;charset=utf-8,'+encodeURIComponent(run.code+'\n');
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
