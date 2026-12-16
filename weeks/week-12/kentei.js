(() => {
  const deck=document.getElementById('slides-view');
  if(!deck) return;
  const $=s=>deck.querySelector(s);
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
  const rain=$('#rain');
  function weather() {
    const wet=Number(rain.value)>=60;
    $('.umbrella').classList.toggle('dry',!wet);
    $('#chance').textContent=rain.value+'%';
    $('#advice').textContent=wet?text('傘を持とう','Pack one'):text('今日は身軽に','Leave it home');
  }
  rain.oninput=weather;
  const seats=[...deck.querySelectorAll('.seats i')];
  let group=2;
  function findSeats(){
    let first=-1;
    for(let i=0;i<seats.length;i++){
      if(i%6+group>6)continue;
      if(seats.slice(i,i+group).every(s=>s.classList.contains('free'))){first=i;break;}
    }
    seats.forEach((s,i)=>s.classList.toggle('found',first>=0&&i>=first&&i<first+group));
    deck.querySelectorAll('[data-size]').forEach(btn=>btn.setAttribute('aria-pressed',String(Number(btn.dataset.size)===group)));
    $('#seat-status').textContent=first<0?text('連続した空席なし','No seats together'):
      text((1+Math.floor(first/6))+'列目で並んで座れる','Sit together in row '+(1+Math.floor(first/6)));
  }
  deck.querySelectorAll('[data-size]').forEach(btn=>btn.onclick=()=>{group=Number(btn.dataset.size);findSeats();});
  let game,score=0,end=0;
  const cat=$('#tap-cat');
  function tick(){
    const left=Math.max(0,(end-performance.now())/1000);
    $('#playtime').textContent=left.toFixed(1)+' s';
    if(left<=0) {
      clearInterval(game);game=null;cat.firstElementChild.textContent='=^.^=';
      $('#cat-caption').textContent=text('もう一度？','Play again?');
    }
  }
  cat.onclick=()=>{
    if(!game || performance.now()>=end){
      clearInterval(game);
      score=0;end=performance.now()+5000;game=setInterval(tick,60);tick();
      $('#cat-caption').textContent=text('あと何回？','Keep tapping!');
    }
    score++;
    $('#taps').textContent=String(score).padStart(2,'0');
    cat.firstElementChild.textContent=score%2?'=^o^=':'=^.^=';
  };
  const source=$('.rule code'), example=source.textContent;
  function trace(limit){
    source.textContent=example.replace('rain, 60','rain, '+limit);
    window.highlightCoursePython(source);
    deck.querySelectorAll('[data-limit]').forEach(btn=>btn.setAttribute('aria-pressed',String(Number(btn.dataset.limit)===limit)));
    const chart=$('.rain-bars');
    chart.replaceChildren();
    for(const value of [20,60,80,40,70]){
      const bar=document.createElement('div');
      bar.style.setProperty('--value',value+'%');
      bar.classList.toggle('bring',value>=limit);
      bar.textContent=value+'%';chart.append(bar);
    }
    $('.threshold-output').textContent='OUTPUT    '+[...chart.querySelectorAll('.bring')].map(n=>n.textContent.slice(0,-1)).join('   ');
  }
  deck.querySelectorAll('[data-limit]').forEach(btn=>btn.onclick=()=>trace(Number(btn.dataset.limit)));
  trace(60);weather();findSeats();
  new MutationObserver(()=>{weather();findSeats();trace(Number($('.settings [aria-pressed="true"]').dataset.limit));})
    .observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  // Return focus to the stage after operating a slide control with a pointer.
  deck.addEventListener('click',event=>{
    const btn=event.target.closest('button');
    if(event.detail && btn && !btn.closest('form,.annotation-tools')) btn.blur();
  });
})();
