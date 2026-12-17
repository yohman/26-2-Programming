// Three original prototypes. Inputs stay in this page.
(() => {
  const deck=document.getElementById('slides-view');
  if(!deck) return;
  const $=selector=>deck.querySelector(selector);
  const all=selector=>[...deck.querySelectorAll(selector)];
  const t=(ja,en)=>document.documentElement.lang==='ja'?ja:en;
  const el=(tag,cls,parent,text)=>{
    const item=document.createElement(tag);
    item.className=cls;
    if(text!==undefined)item.textContent=text;
    parent.append(item);
    return item;
  };

  // Each sprite is drawn on a grid, like a list of ASCII rows.
  const colors={x:'#111a39',g:'#269955',m:'#64dd73',l:'#b8f869',b:'#197650',w:'#fffdf2',p:'#ff8195',
    f:'#ffe2a5',s:'#efa860',v:'#9871f5',d:'#613fb1',a:'#e6dcff',y:'#ffcc3c',o:'#f48934',c:'#4ac9db'};
  const forms={
    BROCCOLI:{num:2,name:['限界ブロッコリー','Broccoli on 1%'],
      move:['必殺技　光合成だけで１限を乗り切る。','Special move · Photosynthesize through first period.'],
      pixel:[
      '.........xxxxx.........',
      '.......xxllmmmx........',
      '....xxxllmmmmmgxxx.....',
      '...xlmmlmmggmmmllmx....',
      '..xlmmggmggggmgmmmgx...',
      '..xmmgmgmmgggmmggggx...',
      '.xggmgmmmggbbggmmgmgx..',
      'xlmmgmmggbbbbggmmggggx.',
      'xmmggbbbbggggbbggbbbgx.',
      'xggbbxxggxxxxgggxxbgxx.',
      '.xxxxllxxllllxxxlxxxx..',
      '....xlmlllllllllmx.....',
      '....xlmxxllllxxlmx.....',
      '....xllxxllllxxllx.....',
      '....xlppplxxlppplx.....',
      '....xllllllmllllmx.....',
      '...xxgmmmmmmmmmgxx.....',
      '..xwwxxxxxxxxxxxwwx....',
      '..xwxlllllllllmlxwx....',
      '...xxlmmmllmlmmlxx.....',
      '....xxxxxxxxxxxxx......',
      '....xwwx.....xwwx......',
      '...xxxxx.....xxxxx.....']},
    GHOST:{num:1,name:['未提出おばけ','Ghost of Missing Work'],
      move:['口ぐせ　「提出ボタン、押したと思ってた。」','“Wait. I thought I clicked Submit.”'],
      pixel:[
      '........xxxxx.........',
      '......xxwwwwwxx.......',
      '.....xwwwwwwwwwx......',
      '....xwwwwwwwwwwax.....',
      '...xwwwwwwwwwwwaax....',
      '...xwwwwwwwwwwwaax....',
      '...xwwxxwwwwxxwaax....',
      '...xwwxxwwwwxxwaax....',
      '..xxwwccwwwwccwaaxx...',
      '.xwwwwccwxxwccwaaawx..',
      'xwaawwccwwwwccwaaawwx.',
      'xwaaxwwwwwwwwwwaxawwx.',
      '.xxxxwwwaaaaawwaxxxx..',
      '....xwwavvvvvaawax....',
      '....xwwavxvxvaawax....',
      '...xwwaavvxvvaaawax...',
      '...xwaaavvvvvaaaaax...',
      '..xwaaaaaaaaaaaaavx...',
      '..xwaaaxaaaxxaaaavx...',
      '..xaaxx.xax..xxavx....',
      '...xx....x.....xx.....']},
    LEGEND:{num:3,name:['前日提出の神','Early Submission Deity'],
      move:['固有スキル　「もう出したよ」でグループを凍らせる。','“Already submitted.” The group chat falls silent.'],
      pixel:[
      '...........x...........',
      '....x.....xyx.....x....',
      '...xyx...xyyyx...xyx...',
      '...xyyxxxyywyyxxxyyx...',
      '....xyyyyooyoooyyyx....',
      '....xoyyyyypyyyyyox....',
      '....xxxxxxxxxxxxxxx....',
      '...xwfffffffffffsxx....',
      '...xfffffffffffffsx....',
      '...xffxxfffffxxffsx....',
      '...xffxxfffffxxffsx....',
      '...xfpppfxffxfpppsx....',
      '...xsfffffxxfffffsx....',
      '.xx.xssssssssssssx.xx..',
      'xwwxxxxxxxxyxxxxxxxwwx.',
      'xwaaxvvvxyyyxvvvxaawx..',
      '.xwaxvvvxxyxxvvvxawx...',
      '..xxxvvvvdydvvvvxxx....',
      '...xvvvvvdydvvvvvvx....',
      '..xvvvvddxxxddvvvvvx...',
      '..xxxxxxx...xxxxxxxx...',
      '....xyyx.......xyyx....',
      '....xxxx.......xxxx....']}
  };
  function sprite(kind){
    const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
    svg.setAttribute('viewBox','0 0 23 23');
    svg.setAttribute('aria-hidden','true');
    svg.setAttribute('shape-rendering','crispEdges');
    const paths={};
    forms[kind].pixel.forEach((row,y)=>[...row].forEach((key,x)=>{
      if(colors[key])paths[key]=(paths[key]||'')+'M'+x+' '+y+'h1v1h-1Z';
    }));
    for(const [color,d] of Object.entries(paths)){
      const path=document.createElementNS(svg.namespaceURI,'path');
      path.setAttribute('d',d);path.setAttribute('fill',colors[color]);svg.append(path);
    }
    return svg;
  }
  function character(hours,tasks){
    const hp=hours-tasks;
    return hp<=0?'GHOST':hp<4?'BROCCOLI':'LEGEND';
  }
  const sleep=$('#hours'),work=$('#work');
  function updateDex(){
    const kind=character(+sleep.value,+work.value), form=forms[kind];
    $('#hours-val').textContent=sleep.value+t(' 時間',' h');
    $('#work-val').textContent=work.value+t(' 個','');
    $('#app-life').dataset.form=kind;
    if($('#creature').dataset.kind!==kind){
      $('#creature').replaceChildren(sprite(kind));
      $('#creature').dataset.kind=kind;
    }
    $('#dex-number').textContent='No. 00'+form.num+'   /   '+kind;
    $('#form-title').textContent=t(...form.name);
    $('#move').textContent=t(...form.move);
  }
  sleep.oninput=work.oninput=updateDex;
  $('#shuffle-life').onclick=()=>{
    // Guarantee a different form with each draw.
    const current=character(+sleep.value,+work.value);
    const pairs=[[1,5],[3,4],[4,2],[6,3],[7,1],[9,4]].filter(pair=>character(...pair)!==current);
    [sleep.value,work.value]=pairs[Math.floor(Math.random()*pairs.length)];
    updateDex();
  };

  // The reveal shows Python output captured at build time, not a second scoring rule.
  const runs=JSON.parse($('#form-traces').textContent);
  function showRun(tasks){
    const run=runs.find(r=>r.tasks===tasks);
    const source=$('.rule code');
    source.textContent=run.code;
    window.highlightCoursePython(source);
    all('[data-tasks]').forEach(btn=>btn.setAttribute('aria-pressed',String(+btn.dataset.tasks===tasks)));
    const out=$('.form-list');out.replaceChildren();
    run.forms.forEach((name,i)=>{
      const line=el('div','form-line',out);
      el('span','',line,'sleep = '+[2,5,8][i]);
      line.append(sprite(name));el('code','',line,name);
    });
  }
  all('[data-tasks]').forEach(btn=>btn.onclick=()=>showRun(+btn.dataset.tasks));
  showRun(3);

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

  // A two-decision story. All messages are fictional and local.
  const team=[['全肯定くん','Hype Bot'],['ミナ','Mina'],['レン','Ren']];
  const lines=[
    {say:['誰か提出お願い！','Can someone submit?'],replies:[
      [0,'いいね！ 誰かならできる！','Yes! I believe in someone!'],
      [1,'誰かって、誰？','Who is “someone”?']],
      endings:[
        [['じゃあ、多数決で。','Let’s vote.'],2,['投票結果　全員「自分以外」','Poll results. Everyone voted “someone else.”'],['投票だけ提出完了','Only the poll made it']],
        [['私が出す。最新版はどれ？','I’ll do it. Which version?'],1,['「最終_本当の最終_これ提出.pdf」だよ！','Use “FINAL_final_actual_final.pdf”!'],['23:59　滑り込み成功','23:59 · Just made it']]]},
    {say:['PDFにして！ 提出は私がやる。','Make a PDF. I’ll submit.'],replies:[
      [1,'変換した！ 全部で12ページ。','Done! All 12 pages.'],
      [2,'あれ、最後のページ見た？','Did you check the last page?']],
      endings:[
        [['時間ない！ このまま提出。','No time. Submit now.'],2,['12ページ目「ここにかっこいい結論を入れる」','Page 12 says “Put an impressive conclusion here.”'],['提出成功。結論は募集中。','Submitted. Conclusion pending.']],
        [['最後だけ見せて。','Show me page 12.'],1,['あっ。下書きだった。差し替えたよ！','Oops. Wrong draft. Here’s the real one!'],['23:58　全員、生還。','23:58 · Team saved.']]]},
    {say:['おつかれ！','Nice work, everyone!'],replies:[
      [0,'今日もみんな最高！ おやすみ！','You’re all amazing! Good night!'],
      [2,'レンが退出しました。','Ren left the chat.']],
      endings:[
        [['待って、誰が出した？','Wait. Who submitted?'],1,['全員、提出「予定」だった。','We were all *going to* submit.'],['00:00　反省会スタート','00:00 · Emergency meeting']],
        [['起きて。私が今出す！','Wake up! I’m submitting!'],0,['提出確認！ 起きた記念に朝ごはん行こう。','Confirmed! Since we’re up, breakfast?'],['23:59　奇跡の復活','23:59 · The comeback']]]}
  ];
  let branch=null,ending=null;
  function conversation(){
    const thread=$('#thread'),replies=$('#replies');
    thread.replaceChildren();replies.replaceChildren();
    const message=(speaker,body)=>{
      const msg=el('div','bubble '+(speaker===null?'mine':'other'),thread);
      if(speaker!==null)el('b','',msg,t(...team[speaker]));
      el('span','',msg,t(...body));
    };
    const option=(pair,onClick)=>{
      const btn=el('button','',replies,t(...pair));
      btn.onclick=()=>{onClick();conversation();};
    };
    $('#chat-clock').textContent=branch===null?'23:54':ending===null?'23:57':'23:59';
    if(branch===null){
      message(1,['レポート完成！ あとはUNIPAに出すだけ。','Report finished! Just upload it to UNIPA.']);
      message(2,['え、まだ誰も出してないの？','Wait. Has nobody submitted it?']);
      lines.forEach((l,i)=>option(l.say,()=>branch=i));
    }else if(ending===null){
      message(null,lines[branch].say);
      for(const [who,ja,en] of lines[branch].replies)message(who,[ja,en]);
      lines[branch].endings.forEach(([pair],i)=>option(pair,()=>ending=i));
    }else{
      const [choice,who,response,outcome]=lines[branch].endings[ending];
      message(null,choice);message(who,response);
      const time=outcome[0].match(/^\d{2}:\d{2}/);
      if(time)$('#chat-clock').textContent=time[0];
      el('small','micro',replies,'ENDING  0'+(branch*2+ending+1)+' / 06');
      el('strong','outcome',replies,t(...outcome));
    }
  }
  $('#rewind').onclick=()=>{branch=null;ending=null;conversation();};


  // Eight beats. The three rows trigger different tones and particle shapes.
  const canvas=$('#sky'),ctx=canvas.getContext('2d'),pads=$('#pads');
  const colorsByRow=['#66e5ff','#ff72c6','#ffcf52'];
  const names=[['青','Blue'],['桃','Pink'],['金','Gold']];
  const pattern=()=>[[1,0,1,0,1,0,1,0],[0,0,1,0,0,0,1,0],[0,0,0,1,0,0,0,1]];
  let notes=pattern(),playing=false,sound=false,audio=null,step=-1,next=0,frame=0;
  let sparks=[],width=0,height=0,scene=document.createElement('canvas');
  const reduce=matchMedia('(prefers-reduced-motion: reduce)');
  function landscape(){
    const box=canvas.getBoundingClientRect();
    if(!box.width || !box.height)return;
    const scale=Math.min(window.devicePixelRatio||1,2);
    width=box.width;height=box.height;
    canvas.width=scene.width=Math.round(width*scale);
    canvas.height=scene.height=Math.round(height*scale);
    ctx.setTransform(scale,0,0,scale,0,0);
    const g=scene.getContext('2d');g.setTransform(scale,0,0,scale,0,0);
    const bg=g.createLinearGradient(0,0,0,height);
    bg.addColorStop(0,'#090e2e');bg.addColorStop(.65,'#22205c');bg.addColorStop(1,'#844578');
    g.fillStyle=bg;g.fillRect(0,0,width,height);
    for(let i=0;i<115;i++){
      g.fillStyle=i%3?'#fbf7ff60':'#fbf7ffbd';
      g.fillRect((i*113.57)%width,(i*i*5.62)%(.79*height),1.35,1.35);
    }
    for(let i=0;i<36;i++){
      const x=i*width/36,w=width/36+1,top=height*(.77+Math.sin(i*15)*.059+Math.cos(i)*.057);
      g.fillStyle='#121433';g.fillRect(x,top,w,height-top);
      for(let y=top+6,j=0;y<height;y+=8,j++)if((i+j)%3===1) {
        g.fillStyle=i%3?'#fcd98892':'#97d2ff8c';
        g.fillRect(x+3,y,Math.min(5,w/2),2);
      }
    }
    g.fillStyle='#060d23';g.fillRect(0,height*.91,width,height*.09);
    g.font='bold '+Math.max(11,width*.019)+'px monospace';g.fillStyle='#fff8d4';
    g.fillText('K A S H I W A   /   柏',width*.08,height*.964);
    still();
  }
  function burst(row,beat,now){
    const x=width*([.26,.7,.5][row]+.11*Math.sin(beat*4.7));
    const y=height*([.56,.46,.36][row]+.07*Math.cos(beat*4.1));
    const r=Math.min(height,width)*[.23,.28,.36][row];
    const count=[46,82,125][row];
    for(let i=0;i<count;i++){
      const a=2*Math.PI*i/count+.08*beat;
      const speed=row===0 ? .99 : row===1 ? .78+.23*Math.sin(a*5):.36+.66*((i*31)%97)/97;
      sparks.push({x,y,dx:Math.cos(a)*speed*r,dy:Math.sin(a)*speed*r,life:930+row*230+(i%5)*40,
        born:now,color:colorsByRow[row],size:1.1+(i%3)*.52});
    }
  }
  function draw(now){
    if(!width)return;
    ctx.drawImage(scene,0,0,width,height);
    ctx.globalCompositeOperation='lighter';
    sparks=sparks.filter(f=>now-f.born<f.life);
    for(const f of sparks){
      const t=(now-f.born)/f.life, spread=1-Math.exp(-3*t),prev=1-Math.exp(-3*Math.max(0,t-.045));
      const x=f.x+f.dx*spread,y=f.y+f.dy*spread+height*.19*t*t;
      ctx.globalAlpha=Math.max(0,1-t*t);
      ctx.strokeStyle=ctx.fillStyle=f.color;ctx.lineWidth=f.size*.68;
      ctx.beginPath();ctx.moveTo(f.x+f.dx*prev,f.y+f.dy*prev+height*.19*(t-.045)**2);
      ctx.lineTo(x,y);ctx.stroke();
      ctx.fillRect(x-f.size/2,y-f.size/2,f.size,f.size);
    }
    ctx.globalAlpha=1;ctx.globalCompositeOperation='source-over';
  }
  function still(){
    sparks=[];
    if(!width)return;
    const now=performance.now();
    for(let r=0;r<3;r++)if(notes[r].some(Boolean))burst(r,[2,1,4][r],now-410);
    draw(now);
  }
  function tone(row,beat){
    if(!sound||!audio||audio.state!=='running')return;
    const osc=audio.createOscillator(), gain=audio.createGain(),now=audio.currentTime;
    osc.type=row===0?'triangle':'sine';
    osc.frequency.value=[110,[329.63,440,493.88,587.33][beat%4],659.25][row];
    gain.gain.setValueAtTime(0,now);gain.gain.linearRampToValueAtTime(.085,now+.012);
    gain.gain.exponentialRampToValueAtTime(.0001,now+.39);
    osc.connect(gain);gain.connect(audio.destination);osc.start(now);osc.stop(now+.42);
  }
  const padButtons=[];
  for(let row=0;row<3;row++){
    el('span','color-name',pads).style.setProperty('--pad',colorsByRow[row]);
    for(let i=0;i<8;i++){
      const pad=el('button','step',pads);
      pad.style.setProperty('--pad',colorsByRow[row]);
      pad.onclick=()=>{
        notes[row][i]=1-notes[row][i];labels();
        if(!playing)still();
        if(notes[row][i])tone(row,i);
      };
      padButtons.push({pad,row,i});
    }
  }
  function labels(){
    for(const {pad,row,i} of padButtons){
      pad.setAttribute('aria-pressed',String(!!notes[row][i]));
      pad.setAttribute('aria-label',t(...names[row])+t('・第',' beat ')+(i+1)+t('拍',''));
    }
    $('#play-beats').textContent=playing?t('■ 停止','■ Stop'):t('▶ 打ち上げ','▶ Play');
    $('#play-beats').setAttribute('aria-pressed',String(playing));
    $('#sound').textContent=t('音 ','Sound ')+(sound?'ON':'OFF');
    $('#sound').setAttribute('aria-pressed',String(sound));
  }
  function light(){
    for(const {pad,i} of padButtons)pad.classList.toggle('current',i===step);
  }
  function loop(now){
    if(!playing)return;
    if(now>=next){
      step=(step+1)%8;light();
      const duration=60000/Number($('#bpm').value);
      next+=duration;
      if(next<=now)next=now+duration;
      if(reduce.matches)sparks=[];
      for(let row=0;row<3;row++)if(notes[row][step]){
        burst(row,step,now-(reduce.matches?460:0));tone(row,step);
      }
      if(reduce.matches)draw(now);
    }
    if(!reduce.matches)draw(now);
    frame=requestAnimationFrame(loop);
  }
  function stop(){
    playing=false;step=-1;cancelAnimationFrame(frame);light();labels();still();
  }
  $('#play-beats').onclick=()=>{
    if(playing){stop();return;}
    if(sound&&audio)audio.resume();
    playing=true;sparks=[];next=performance.now();labels();frame=requestAnimationFrame(loop);
  };
  $('#sound').onclick=async()=>{
    const Context=window.AudioContext||window.webkitAudioContext;
    if(!Context)return;
    sound=!sound;
    if(sound){
      audio??=new Context();
      await audio.resume();
      if(!playing)tone(1,1);
    }
    labels();
  };
  $('#bpm').oninput=e=>$('#speed-val').textContent=e.target.value+' BPM';
  $('#restore-beats').onclick=()=>{notes=pattern();labels();if(!playing)still();};
  new ResizeObserver(landscape).observe(canvas);

  const inspirations={
    life:['ブロッコリーの冒険 × 顔ルーレット','Broccoli adventures × face roulette'],
    chat:['全肯定ボット × ゲームの相棒','Hype bot × game companion'],
    beats:['花火の効果音 × 好きな曲のデータ','Firework sounds × favourite tracks']
  };
  const query=new URL(location.href);
  let selected=Object.hasOwn(inspirations,query.searchParams.get('demo'))?query.searchParams.get('demo'):'life';
  function localize(){
    $('#inspiration').textContent=t(...inspirations[selected]);
    $('#bpm').setAttribute('aria-label',t('テンポ（BPM）','Tempo (BPM)'));
    updateDex();conversation();labels();
  }
  function switchApp(name){
    if(name!=='beats' && playing)stop();
    selected=name;
    for(const btn of all('[data-pick]')){
      const current=btn.dataset.pick===name;
      btn.setAttribute('aria-pressed',String(current));
      document.getElementById(btn.getAttribute('aria-controls')).hidden=!current;
    }
    localize();
    if(name==='beats')landscape();
  }
  all('[data-pick]').forEach(btn=>btn.onclick=()=>{
    switchApp(btn.dataset.pick);
    const url=new URL(location.href);url.searchParams.set('demo',selected);
    history.replaceState(null,'',url);
  });
  deck.addEventListener('lecture:slidechange',()=>{
    if($('.k-apps').hidden && playing)stop();
  });
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&playing)stop();});
  new MutationObserver(localize).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  switchApp(selected);
})();
