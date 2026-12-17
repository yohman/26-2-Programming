// The same questions and controls appear in the deck and on the activity page.
(() => {
  const root = document.querySelector('[data-test]');
  if (!root) return;
  const text = (ja,en) => document.documentElement.lang === 'ja' ? ja : en;
  const questions = JSON.parse(document.getElementById('practice-data').textContent);
  const tabs = root.querySelector('[data-tabs]');
  const paper = root.querySelector('[data-paper]');
  const report = root.querySelector('[data-report]');
  const responses = questions.map(() => '');
  const timers = [];
  let index = 0;
  const el = (parent, tag, content, cls) => {
    const node = document.createElement(tag);
    if (content !== undefined) node.textContent = content;
    if (cls) node.className = cls;
    if (tag === 'button') node.type = 'button';
    parent.append(node);
    return node;
  };
  const button = (parent, label, fn, cls) => {
    const node=el(parent,'button',label,cls);
    node.onclick=fn;
    return node;
  };
  // Elapsed time is measured against the clock so background tabs do not slow it down.
  for (const box of document.querySelectorAll('.timer[data-seconds]')) {
    const start=box.querySelector('[data-start]'), time=box.querySelector('time');
    const duration = Number(box.dataset.seconds)*1000;
    let remaining=duration, until=0, interval=null;
    function refresh(){
      if (interval!==null) remaining=Math.max(0,until-Date.now());
      if (!remaining && interval!==null) {clearInterval(interval);interval=null;}
      const seconds=Math.ceil(remaining/1000);
      time.textContent=[Math.floor(seconds/60),seconds%60].map(n=>String(n).padStart(2,'0')).join(':');
      start.textContent=interval!==null ? text('一時停止','Pause') :
        !remaining ? text('時間です','Time’s up') : remaining===duration ? text('開始','Start') : text('再開','Resume');
      start.disabled=!remaining;
    }
    function pause(){
      refresh();
      clearInterval(interval);interval=null;refresh();
    }
    function reset(){pause();remaining=duration;refresh();}
    start.onclick=()=>{
      if (interval!==null) return pause();
      until=Date.now()+remaining;
      interval=setInterval(refresh,250);refresh();
    };
    box.querySelector('[data-reset]').onclick=reset;
    timers.push({refresh,pause,reset});
    refresh();
  }
  const normalize = value => value.normalize('NFKC').trim();
  const correct = i => normalize(responses[i]) === questions[i].answer;
  const answered = i => normalize(responses[i]) !== '';
  function progress() {
    [...tabs.children].forEach((btn,i)=>{
      btn.setAttribute('aria-current',String(report.hidden && i===index));
      btn.classList.toggle('filled',answered(i));
      btn.setAttribute('aria-label',text('問題 ','Question ')+(i+1)+(answered(i)?text(' 解答済み',' answered'):''));
    });
  }
  function show(i){
    index=i;report.hidden=true;report.replaceChildren();
    paper.hidden=false;paper.replaceChildren();progress();
    const q=questions[i];
    const area=el(paper,'div',undefined,'q-area');
    el(area,'small','LEVEL '+q.level+'  /  '+text(...q.title),'folio');
    el(area,'h2',text(...q.prompt));
    const pre=el(area,'pre',undefined,'source');
    const code=el(pre,'code',q.code);
    window.highlightCoursePython?.(code);
    const side=el(paper,'div',undefined,'q-side');
    const last=i===questions.length-1;
    const advance=last?grade:()=>show(i+1);
    if(q.options){
      const group=el(side,'fieldset',undefined,'q-choices');
      el(group,'legend',text('答えを一つ選ぶ','Select one answer'),'sr');
      q.options.forEach((option,k)=>{
        const label=el(group,'label');
        const radio=el(label,'input');
        radio.type='radio';radio.name='option'+i;radio.value=option;
        radio.checked=responses[i]===option;
        radio.onchange=()=>{responses[i]=option;progress();};
        el(label,'small','ABCD'[k]);el(label,'code',option);
      });
    }else{
      const label=el(side,'label',text('数字で解答','Enter a number'),'short-answer');
      const field=el(label,'input');
      field.type='text';field.inputMode='numeric';field.autocomplete='off';field.maxLength=16;
      field.value=responses[i];
      field.oninput=()=>{responses[i]=field.value;progress();};
      field.onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing) advance();};
    }
    const actions=el(side,'div',undefined,'q-actions');
    if(i) button(actions,text('戻る','Back'),()=>show(i-1));
    button(actions,last?text('採点する','Grade'):text('次へ','Next'),advance,'primary');
  }
  function grade(){
    timers[0].pause();
    report.hidden=false;paper.hidden=true;report.replaceChildren();progress();
    const head=el(report,'div',undefined,'report-head');
    const total=questions.filter((_,i)=>correct(i)).length;
    const heading=el(head,'h2',text('結果　','Score  ')+total+' / '+questions.length);
    heading.tabIndex=-1;
    button(head,text('解き直す','Review answers'),()=>show(Math.max(0,questions.findIndex((_,i)=>!correct(i)))));
    button(head,text('最初から','New attempt'),()=>{
      timers[0].reset();responses.fill('');show(0);
    });
    questions.forEach((q,i)=>{
      const row=el(report,'div',undefined,'q-result '+(correct(i)?'ok':'miss'));
      button(row,(correct(i)?'✓ ':'× ')+(i+1)+'  '+text(...q.title),()=>show(i));
      const values=el(row,'div');
      if(!correct(i)){
        el(values,'small',text('解答','Yours'));
        el(values,'code',answered(i)?responses[i]:text('未解答','Blank'),'mistake');
      }
      el(values,'small',text('正解','Answer'));
      el(values,'code',q.answer);
      el(row,'p',text(...q.why));
    });
    heading.focus({preventScroll:true});
  }
  questions.forEach((_,i)=>button(tabs,String(i+1).padStart(2,'0'),()=>show(i)));
  show(0);
  new MutationObserver(()=>{
    timers.forEach(t=>t.refresh());
    if(report.hidden) show(index); else grade();
  }).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
})();
