const assert=require('node:assert/strict');
const test=require('node:test');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const models=require('../../assets/course-models.js');
const root=path.resolve(__dirname,'../..');
test('Week 10 ASCII demo plays, steps, and stops on slide change',()=>{
 const dir=path.join(root,'weeks/week-10');
 const deck=fs.readFileSync(path.join(dir,'lecture.html'),'utf8');
 const data={textContent:deck.match(/id="ascii-data">(.*?)<\/script>/s)[1]};
 const dot=JSON.parse(data.textContent).dot;
 const picture={},count={};
 const button=(asciiPlay='')=>({dataset:{asciiPlay},addEventListener(type,click){this[type]=click;}});
 const play=button(),step=button(),view=button();
 const elements={'.ascii-output':picture,'[data-ascii-index]':count,
  '[data-ascii-play]':play,'[data-ascii-step]':step};
 let tick;
 vm.runInNewContext(fs.readFileSync(path.join(dir,'ascii.js'),'utf8'),{
  document:{getElementById:id=>id==='ascii-data'?data:view,addEventListener(){},
   querySelectorAll:()=>[{dataset:{asciiDemo:'dot'},querySelectorAll:()=>[play],querySelector:key=>elements[key]}]},
  setInterval(fn,delay){assert.equal(delay,200);tick=fn;return 1;},
  clearInterval(){tick=null;}
 });
 step.click();assert.equal(picture.textContent,dot.frames[1].trimEnd());
 play.click();assert.equal(picture.textContent,dot.frames[0].trimEnd());
 assert.equal(play.disabled,true);
 tick();assert.equal(count.textContent,'02 / 12');
 view['lecture:slidechange']();assert.equal(tick,null);assert.equal(play.disabled,false);
 play.click();for(let i=1;i<dot.frames.length;i++)tick();
 assert.equal(tick,null);assert.equal(count.textContent,'12 / 12');
});
test('Week 10 countdown timing controls replay the same output with different pauses',()=>{
 const dir=path.join(root,'weeks/week-10');
 const deck=fs.readFileSync(path.join(dir,'lecture.html'),'utf8');
 const data={textContent:deck.match(/id="ascii-data">(.*?)<\/script>/s)[1]};
 const button=(asciiPlay='')=>({dataset:{asciiPlay},addEventListener(type,click){this[type]=click;}});
 const fast=button('200'),slow=button('1000'),step=button(),picture={},count={},readout={};
 const elements={'.ascii-output':picture,'[data-ascii-index]':count,'[data-ascii-step]':step,'[data-ascii-delay]':readout};
 let tick, pause;
 vm.runInNewContext(fs.readFileSync(path.join(dir,'ascii.js'),'utf8'),{
  document:{getElementById:id=>id==='ascii-data'?data:null,addEventListener(){},
   querySelectorAll:()=>[{dataset:{asciiDemo:'countdown'},querySelectorAll:()=>[fast,slow],querySelector:key=>elements[key]}]},
  setInterval(fn,delay){pause=delay;tick=fn;return 1;},clearInterval(){tick=null;}
 });
 fast.click();assert.equal(pause,200);assert.equal(readout.textContent,'sleep(0.2)');
 tick();assert.equal(picture.textContent,'3\n2');
 slow.click();assert.equal(pause,1000);assert.equal(readout.textContent,'sleep(1)');
 assert.equal(picture.textContent,'3');assert.equal(fast.disabled,false);
 tick();assert.equal(picture.textContent,'3\n2');
 tick();tick();assert.equal(tick,null);assert.equal(picture.textContent,'3\n2\n1\nGO!');
 step.click();assert.equal(picture.textContent,'3');
});
test('Moriumi’s Corner has an independent clock; Arcade highlights and pauses rounds on switch',()=>{
 const clock=require('../../weeks/week-07/hackathon.js');
 const button=(seconds)=>({dataset:{arcadeRound:seconds},addEventListener(type,action){this[type]=action;},
  setAttribute(key,value){this[key]=value;},removeAttribute(key){delete this[key];}});
 const rounds=[1200,480,720].map(button),instructions=[{},{hidden:true},{hidden:true}];
 rounds[0]['aria-current']='step';
 const toggle=button(),reset=button(),readout={},status={};
 let now=0,timeUp=false;
 const ticks=[],tick=()=>ticks.forEach(fn=>fn());
 const queries={'[data-arcade-clock]':readout,'[data-arcade-toggle]':toggle,
  '[data-arcade-reset]':reset,'[data-arcade-status]':status};
 const arcade={querySelector:key=>queries[key],querySelectorAll:key=>key==='[data-arcade-round]'?rounds:instructions,
  classList:{toggle(_class,value){timeUp=value;}}};
 const cornerReadout={},cornerToggle=button(),cornerReset=button();
 const cornerQueries={...queries,'[data-arcade-clock]':cornerReadout,'[data-arcade-toggle]':cornerToggle,
  '[data-arcade-reset]':cornerReset,'[data-arcade-status]':{}};
 const corner={dataset:{asciiTimer:'600'},querySelector:key=>cornerQueries[key],querySelectorAll:()=>[],
  classList:{toggle(){}}};
 vm.runInNewContext(fs.readFileSync(path.join(root,'weeks/week-10/ascii.js'),'utf8'),{
  WeatherHackathon:clock,Date:{now:()=>now},
  document:{getElementById:id=>id==='ascii-data'?{textContent:'{}'}:null,querySelectorAll:()=>[],
   querySelector:key=>key==='[data-arcade-timer]'?arcade:key==='[data-ascii-timer]'?corner:null,
   documentElement:{lang:'en'},addEventListener(){}},
  setInterval(fn){ticks.push(fn);return ticks.length;}
 });
 assert.equal(readout.textContent,'20:00');
 assert.equal(cornerReadout.textContent,'10:00');
 toggle.click();now=3500;tick();assert.equal(readout.textContent,'19:57');
 assert.equal(cornerReadout.textContent,'10:00');
 cornerToggle.click();
 rounds[1].click();assert.equal(readout.textContent,'08:00');assert.equal(toggle.textContent,'Start');
 assert.deepEqual(rounds.map(round=>round['aria-current']),[undefined,'step',undefined]);
 assert.deepEqual(instructions.map(content=>content.hidden),[true,false,true]);
 rounds[2].click();assert.equal(readout.textContent,'12:00');
 now=15000;rounds[0].click();assert.equal(readout.textContent,'19:57');assert.equal(toggle.textContent,'Resume');
 tick();assert.equal(cornerReadout.textContent,'09:49');
 cornerReset.click();assert.equal(cornerReadout.textContent,'10:00');
 assert.equal(readout.textContent,'19:57');
 reset.click();assert.equal(readout.textContent,'20:00');
 rounds[2].click();toggle.click();now+=720000;tick();
 assert.equal(readout.textContent,'00:00');assert.equal(status.textContent,'Time is up');
 assert.equal(toggle.disabled,true);assert.equal(timeUp,true);
 reset.click();assert.equal(readout.textContent,'12:00');assert.equal(timeUp,false);
});
test('Week 10 train function calls switch frame count and pace independently',()=>{
 const dir=path.join(root,'weeks/week-10');
 const deck=fs.readFileSync(path.join(dir,'lecture.html'),'utf8');
 const data={textContent:deck.match(/id="ascii-data">(.*?)<\/script>/s)[1]};
 const button=asciiVariant=>({dataset:{asciiVariant},addEventListener(type,click){this[type]=click;},
  setAttribute(key,value){this[key]=value;}});
 const normal=button('train'),short=button('train-short'),slow=button('train-slow'),step=button();
 const picture={},count={};
 const elements={'.ascii-output':picture,'[data-ascii-index]':count,'[data-ascii-step]':step};
 let tick, pause;
 vm.runInNewContext(fs.readFileSync(path.join(dir,'ascii.js'),'utf8'),{
  document:{getElementById:id=>id==='ascii-data'?data:null,addEventListener(){},
   querySelectorAll:()=>[{dataset:{asciiDemo:'train'},querySelectorAll:()=>[normal,short,slow],querySelector:key=>elements[key]}]},
  setInterval(fn,delay){pause=delay;tick=fn;return 1;},clearInterval(){tick=null;}
 });
 normal.click();assert.equal(pause,120);assert.equal(count.textContent,'01 / 18');
 short.click();assert.equal(pause,120);assert.equal(count.textContent,'01 / 08');
 assert.equal(short['aria-pressed'],'true');assert.equal(normal['aria-pressed'],'false');
 for(let i=1;i<8;i++)tick();
 assert.equal(tick,null);assert.equal(count.textContent,'08 / 08');
 const shortEndpoint=picture.textContent;
 slow.click();assert.equal(pause,250);assert.equal(count.textContent,'01 / 18');
 for(let i=1;i<18;i++)tick();
 assert.equal(tick,null);assert.equal(count.textContent,'18 / 18');
 assert.equal(picture.textContent.length-shortEndpoint.length,10);
});
test('ASCII Studio contents marks the linked section when the hash changes',()=>{
 const makeLink=hash=>({hash,setAttribute(key,value){this[key]=value;},removeAttribute(key){delete this[key];}});
 const links=['#first-file','#train','#homework'].map(makeLink);
 const location={hash:'#train'};
 let change;
 vm.runInNewContext(fs.readFileSync(path.join(root,'weeks/week-10/ascii.js'),'utf8'),{
  document:{getElementById:id=>id==='ascii-data'?{textContent:'{}'}:null,
   querySelectorAll:()=>[],querySelector:()=>({querySelectorAll:()=>links}),addEventListener(){}},
  location,window:{addEventListener(type,listener){if(type==='hashchange')change=listener;}}
 });
 assert.deepEqual(links.map(link=>link['aria-current']),[undefined,'location',undefined]);
 location.hash='#homework';change();
 assert.deepEqual(links.map(link=>link['aria-current']),[undefined,undefined,'location']);
});
test('Week 9 execution trace skips the body at definition and returns after each call',()=>{
 const {flowFrames}=require('../../weeks/week-09/functions.js');
 assert.deepEqual(flowFrames.slice(0,3).map(frame=>frame.row),[0,1,5]);
 assert.deepEqual(flowFrames.map(frame=>frame.linear).filter(row=>row!==null),[0,1,2,3,4,5,6,7,8,9]);
 for(const caller of [6,7,8]) {
  const steps=flowFrames.filter(frame=>frame.caller===caller);
  assert.deepEqual(steps.map(frame=>frame.row),[caller,2,3,4,caller]);
  assert.deepEqual(steps.map(frame=>frame.phase),['call','inside','inside','inside','return']);
 }
 assert.deepEqual(flowFrames.slice(-2).map(frame=>frame.phase),['continue','done']);
});
const menu=[{name:'Onigiri',price:150,minutes:3},{name:'Sandwich',price:320,minutes:5},{name:'Curry',price:550,minutes:12},{name:'Udon',price:450,minutes:10}];
test('budget, coin and game boundaries are explicit',()=>{
 assert.deepEqual(models.affordable([{name:'Onigiri',price:150}],150),['Onigiri']);
 assert.deepEqual(models.affordable(menu,149),[]);
 assert.deepEqual(models.affordable(menu,150),['Onigiri']);
 assert.deepEqual(models.affordable(menu,500,5),['Onigiri','Sandwich']);
 assert.deepEqual(models.affordable([],1000),[]);
 assert.deepEqual(models.vending([100,50,100]),{paid:150,lines:['Paid: 100','Paid: 150','Change: 0']});
 assert.deepEqual(models.vending([100]),{paid:100,lines:['Paid: 100','Due: 50']});
 assert.equal(models.vending([100,100]).lines.at(-1),'Change: 50');
 assert.equal(models.hit(5,0),5);assert.equal(models.hit(5,1),6);assert.equal(models.tick(0),0);
 assert.equal(models.inside(10,10,10,10,30,30),true);assert.equal(models.inside(9,10,10,10,30,30),false);
 assert.equal(models.largeBoxes([{w:80,h:90},{w:60,h:70}],5000).length,1);
});
test('all eight new lecture and challenge pages preserve their release gates',()=>{
 const script=fs.readFileSync(path.join(root,'assets/course-decks.js'),'utf8');
 for(let week=7;week<=14;week++){
  const folder=path.join(root,'weeks/week-'+String(week).padStart(2,'0'));
  const source=fs.readFileSync(path.join(folder,'lecture.html'),'utf8');
  const release=source.match(/data-release="([^"]+)"/)[1];
  const main={innerHTML:''},toggle={hidden:false};
  const clock={now:()=>Date.parse('2026-11-06T00:00:00+09:00'),parse:Date.parse};
  const ctx={URLSearchParams,Date:clock,location:{search:''},document:{body:{dataset:{release,week}},querySelector:()=>main,getElementById:()=>toggle}};
  vm.runInNewContext(script,ctx);
  assert.match(main.innerHTML,/Available/);assert.equal(toggle.hidden,true);
  assert.ok(fs.readFileSync(path.join(folder,'challenge.html'),'utf8').includes('data-release="'+release+'"'));
  assert.ok(source.includes('slide-annotations.js'));assert.ok(source.includes('slide-swipe.js'));
 }
});
test('instruction links with section anchors open as pages without a download action',()=>{
 const site=fs.readFileSync(path.join(root,'assets/site.js'),'utf8');
 const start=site.indexOf('function fileType('),end=site.indexOf('function tutorialsHtml(',start);
 const context={escapeHtml:value=>String(value)};
 vm.runInNewContext(site.slice(start,end),context);
 assert.equal(context.fileType('weeks/week-08/challenge.html#homework',false),'HTML');
 assert.equal(context.fileType('weeks/week-08/quiz-01.ipynb?v=1#top',false),'IPYNB');
 const instructions=context.resourcesHtml('- [Homework](weeks/week-08/challenge.html#homework) {homework}');
 assert.match(instructions,/data-lecture-page/);
 assert.match(instructions,/href="weeks\/week-08\/challenge.html#homework"/);
 assert.doesNotMatch(instructions,/file-download|viewer\.html/);
 assert.match(context.resourcesHtml('- [Quiz](weeks/week-08/quiz-01.ipynb) {notebook}'),/file-download/);
});
test('agenda jumps to the week fragment after rendering, unless restoring a saved scroll',()=>{
 const site=fs.readFileSync(path.join(root,'assets/site.js'),'utf8');
 const calls=[],week={id:'week-10',open:false,addEventListener(){},
  scrollIntoView(options){calls.push(['anchor',options.block,options.behavior]);}};
 const agenda={querySelector:selector=>selector==='.week#week-10'?week:null,
  querySelectorAll:selector=>selector==='details.week'?[week]:[]};
 const location={search:'?open=10&p=',hash:'#week-10'};
 const ctx={location,URLSearchParams,previewAll:()=>true,document:{querySelector:()=>agenda,documentElement:{classList:{remove:name=>calls.push(['reveal',name])}}},
  requestAnimationFrame:action=>action(),window:{scrollTo:options=>calls.push(['saved',options.top,options.behavior])}};
 vm.runInNewContext(site.slice(site.indexOf('function setupAgendaToggles('),site.indexOf('function setupClassTabs(')),ctx);
 ctx.setupAgendaToggles();
 assert.equal(week.open,true);
 assert.deepEqual(calls,[['anchor','start','instant'],['reveal','agenda-landing']]);
 location.search='?open=10&p=&scroll=512';
 ctx.setupAgendaToggles();
 assert.deepEqual(calls.slice(-2),[['saved',512,'instant'],['reveal','agenda-landing']]);
});
test('local and public preview agendas open every week by default',()=>{
 const site=fs.readFileSync(path.join(root,'assets/site.js'),'utf8');
 const block=(start,end)=>site.slice(site.indexOf(start),site.indexOf(end,site.indexOf(start)));
 const script=block('function previewAll()','function preservePreviewParameter(')+block('function setupAgendaToggles(','function setupClassTabs(');
 for(const [hostname,search,expected] of [
  ['127.0.0.1','',[true,true]],['localhost','',[true,true]],['[::1]','',[true,true]],
  ['example.org','?p',[true,true]],['example.org','?p=&open=02',[false,true]],
  ['127.0.0.1','?open=',[false,false]],['example.org','',[true,false]],
 ]){
  const weeks=[{id:'week-01',open:true,addEventListener(){}},{id:'week-02',open:false,addEventListener(){}}];
  const agenda={querySelectorAll:selector=>selector==='details.week'?weeks:[]};
  const context={location:{hostname,search,hash:''},URLSearchParams,document:{querySelector:()=>agenda,documentElement:{classList:{remove(){}}}}};
  vm.runInNewContext(script+'setupAgendaToggles();',context);
  assert.deepEqual(weeks.map(week=>week.open),expected);
  assert.equal(context.isAvailable({publication_hold:'true',publish_at:'2050-01-01'}),hostname!=='example.org'||search.startsWith('?p'));
 }
});
test('Terminal Arcade always returns to Week 10 and preserves the preview flag',()=>{
 const source=fs.readFileSync(path.join(root,'weeks/week-10/challenge.html'),'utf8');
 const link=source.match(/<a id="lecture-return"[^>]*>/)[0];
 assert.match(link,/data-fixed-return/);
 assert.match(link,/href="\.\.\/\.\.\/agenda\.html\?open=10#week-10"/);
 const script=fs.readFileSync(path.join(root,'assets/course-page.js'),'utf8');
 const href='https://example.org/course/weeks/week-10/challenge.html';
 const saved='/course/agenda.html?open=04&scroll=500#week-04';
 for(const [fixed,preview] of [[true,true],[true,false],[false,true]]) {
  const back={href:new URL('../../agenda.html?open=10#week-10',href).href,
   hasAttribute:attribute=>attribute==='data-fixed-return'&&fixed};
  const search='?return='+encodeURIComponent(saved)+(preview?'&p=':'');
  const toggle={},main={};
  vm.runInNewContext(script,{URL,URLSearchParams,location:{href:href+search,search,origin:'https://example.org'},
   document:{body:{dataset:{}},documentElement:{dataset:{}},querySelector:()=>back,
    querySelectorAll:()=>[back],getElementById:id=>id==='course-page'?main:toggle}});
  const target=new URL(back.href);
  assert.equal(target.hash,fixed?'#week-10':'#week-04');
  assert.equal(target.searchParams.get('open'),fixed?'10':'04');
  assert.equal(target.searchParams.has('p'),preview);
  assert.equal(target.searchParams.has('scroll'),!fixed);
 }
});
test('direct file previews check the week release before loading content',async()=>{
 const site=fs.readFileSync(path.join(root,'assets/site.js'),'utf8');
 const rootNode={innerHTML:''}, fetched=[];
 const future=fs.readFileSync(path.join(root,'content/weeks/08-bicycle-theft.md'),'utf8');
 let metadata=future;
 class FixedDate extends Date {constructor(value){super(value===undefined?'2026-11-18T13:00:00+09:00':value);}}
 const context={URL,URLSearchParams,Date:FixedDate,Intl,weekFiles:['08-bicycle-theft.md'],escapeHtml:value=>String(value),
  location:{search:'?file=weeks%2Fweek-08%2Fbicycle-theft-guide.ipynb',href:'https://example.org/course/viewer.html',protocol:'https:',host:'example.org',hostname:'example.org'},
  document:{querySelector:()=>rootNode},
  fetch:async url=>{fetched.push(url);assert.equal(url,'content/weeks/08-bicycle-theft.md');return {ok:true,text:async()=>metadata};}
 };
 const block=(start,end)=>site.slice(site.indexOf(start),site.indexOf(end,site.indexOf(start)));
 vm.runInNewContext(block('function parseFrontMatter(','function parseBilingual(')+block('function previewAll()','function preservePreviewParameter(')+block('function releaseDateLabels(','function practiceMixHtml(')+block('async function fileReleaseStatus(','async function loadWeeks('),context);
 await context.setupFileViewer();
 assert.equal(fetched.length,1);
 assert.match(rootNode.innerHTML,/Available/);
 assert.doesNotMatch(rootNode.innerHTML,/viewer-download|ダウンロード|Reitaku University/);
 context.location.search='?p=';
 assert.equal(await context.fileReleaseStatus('weeks/week-08/bicycle-theft-guide.ipynb'),null);
 assert.equal(fetched.length,1);
 context.location.search='';
 metadata=future.replace('2026-11-19T12:00:00+09:00','2026-11-17T12:00:00+09:00');
 assert.equal(await context.fileReleaseStatus('weeks/week-08/bike.csv'),null);
 metadata=metadata.replace('preview: true','publication_hold: true');
 assert.equal((await context.fileReleaseStatus('weeks/week-08/lecture.pdf')).publication_hold,'true');
 context.location.search='?file=weeks%2Fweek-08%2Fbicycle-theft-guide.ipynb';
 context.fetch=async()=>{throw new Error('Network failure');};
 await context.setupFileViewer();
 assert.match(rootNode.innerHTML,/Please refresh/);
 assert.doesNotMatch(rootNode.innerHTML,/viewer-download/);
});
test('Python preview preserves source and links back to the camera section',async()=>{
 const site=fs.readFileSync(path.join(root,'assets/site.js'),'utf8');
 const rootNode={innerHTML:''}, source='# Sample\nif a < b:\n    print("<camera>")\n';
 const start=site.indexOf('async function setupFileViewer('),end=site.indexOf('async function loadWeeks(',start);
 const escape=site.slice(site.indexOf('const escapeHtml ='),site.indexOf('\n',site.indexOf('const escapeHtml =')));
 const context={URL,URLSearchParams,document:{querySelector:()=>rootNode},
  location:{search:'?file=weeks%2Fweek-10%2Fcamera.py&return=weeks%2Fweek-10%2Fchallenge.html%23camera&p=',href:'https://example.org/course/viewer.html',protocol:'https:',host:'example.org'},
  fileReleaseStatus:async file=>{assert.equal(file,'weeks/week-10/camera.py');return null;},
  fetch:async file=>{assert.equal(file,'weeks/week-10/camera.py');return {ok:true,text:async()=>source};}};
 vm.runInNewContext(escape+'\n'+site.slice(start,end),context);
 await context.setupFileViewer();
 assert.ok(rootNode.innerHTML.includes('<code># Sample\nif a &lt; b:\n    print(&quot;&lt;camera&gt;&quot;)\n</code>'));
 assert.match(rootNode.innerHTML,/href="https:\/\/example\.org\/course\/weeks\/week-10\/challenge\.html\?p=#camera"/);
});
test('CSV previews decode both UTF-8 and the official CP932 file',async()=>{
 const site=fs.readFileSync(path.join(root,'assets/site.js'),'utf8');
 const code=site.slice(site.indexOf('async function csvResponseText('),site.indexOf('async function fileReleaseStatus('));
 const context={TextDecoder};vm.runInNewContext(code,context);
 const utf8=new TextEncoder().encode('\ufeffPrefecture,都道府県\nChiba,千葉県\n');
 assert.equal(await context.csvResponseText({arrayBuffer:async()=>utf8.buffer}),'Prefecture,都道府県\nChiba,千葉県\n');
 const cp932=fs.readFileSync(path.join(root,'weeks/week-08/bike.csv'));
 const decoded=await context.csvResponseText({arrayBuffer:async()=>cp932.buffer.slice(cp932.byteOffset,cp932.byteOffset+cp932.byteLength)});
 assert.match(decoded,/市区町村（発生地）/);assert.match(decoded,/千葉県/);assert.ok(!decoded.includes('\ufffd'));
 assert.equal(decoded.trim().split('\n').length,10055);
});
test('legacy quiz previews route to the answer-free archive, including p previews',async()=>{
 const site=fs.readFileSync(path.join(root,'assets/site.js'),'utf8');
 const start=site.indexOf('async function setupFileViewer('),end=site.indexOf('async function loadWeeks(',start);
 let destination='';
 const context={URL,URLSearchParams,document:{querySelector:()=>({})},location:{search:'?file=weeks%2Fweek-08%2Fquiz-01.ipynb&p=',href:'https://example.org/course/viewer.html',replace:url=>destination=url}};
 vm.runInNewContext(site.slice(start,end),context);await context.setupFileViewer();
 const url=new URL(destination);assert.equal(url.pathname,'/course/weeks/week-09/quiz.html');assert.ok(url.searchParams.has('p'));
});
