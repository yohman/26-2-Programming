const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const base = path.join(__dirname,'../..');
const read = f => fs.readFileSync(path.join(base,f),'utf8');
const lecture = read('weeks/week-12/lecture.html');
const practice = read('weeks/week-12/practice.html');
const challenge = read('weeks/week-12/challenge.html');
const agenda = read('content/weeks/12-review.md');
const questions = html => JSON.parse(html.match(/id="practice-data">([\s\S]+?)<\/script>/)[1]);

test('Week 12 uses one practice paper in the activity and lecture, separate from Week 14',()=>{
  for (const html of [practice, lecture, challenge]) {
    assert.ok(html.includes('data-release="2026-12-17T12:00:00+09:00"'));
    assert.doesNotMatch(html,/python-final|answer-key|\/admin\/|week-14\/exam/);
  }
  assert.deepEqual(questions(lecture), questions(practice));
  assert.deepEqual(questions(practice).map(q=>q.answer),['13','77','>\n>>','TURN','8','END','3','9','5\n7','25']);
  assert.deepEqual(questions(practice).map(q=>q.level),[1,1,2,2,3,3,4,4,5,5]);
  for(const item of questions(practice)){
    assert.ok(item.why.every(Boolean));
    if(item.options) assert.equal(item.options.filter(x=>x===item.answer).length,1);
  }
  for(const html of [practice,lecture]){
    assert.match(html,/data-test><div class="test-bar"><div class="timer" data-seconds="900"><time>15:00<\/time>/);
    assert.ok(html.includes('src="quiz.js?'));
  }
  const flow=agenda.split('## Lecture Flow')[1].split('## In-Class Notebook')[0];
  const lists=flow.trim().split(/^(?:EN|JP):\s*/m).filter(Boolean);
  assert.equal(lists.length,2);
  for(const list of lists)assert.match(list.trim(),/^1\. .+\n2\. .+\n3\. .+$/);
  assert.doesNotMatch(flow,/\d{2}:\d{2}/);
  assert.match(agenda,/各レベル2問、全10問/);
  assert.match(lecture,/練習10問・AIなし・提出不要/);
  assert.match(agenda, /## In-Class Notebook[^#]+week-12\/practice.html/);
  assert.match(lecture, /href="practice.html"/);
});

test('Lecture moves from samples to project, exam, practice and project work',()=>{
  const sections=[...lecture.matchAll(/data-ink-id="w12-([^"]+)"/g)].map(m=>m[1]);
  assert.deepEqual(sections,['showcase','prompt','certifications','why','sample-1','sample-2','sample-4','project','minimum','rubric','dates','exam','practice','make','apps','evolve','explain','build','pair','submit']);
  assert.match(lecture,/href="\.\.\/\.\.\/gallery\.html\?week=11"/);
  assert.match(agenda,/## Student Work[^#]*gallery\.html\?week=11/);
  assert.deepEqual(agenda.split('\n').filter(line=>line.endsWith('{lecture}')).map(line=>line.match(/\]\(([^)]+)\)/)[1]),['weeks/week-12/lecture.html']);
  assert.match(challenge,/href="starter-files\.zip" download/);
  assert.match(challenge,/lecture\.html\?slide=15/);
  assert.equal(JSON.parse(read('tools/course-flow-manifest.json')).find(w=>w.week===12).slides,sections.length);
  assert.equal((lecture.match(/data-reveal/g)||[]).length,3);
  assert.equal((lecture.match(/data-pick=/g)||[]).length,4);
  for(const id of ['app-chat','app-bike','app-wave','app-weather']) assert.ok(lecture.includes('id="'+id+'"'));
  assert.doesNotMatch(lecture+challenge,/tap-cat|隣に座れる|傘を持つ|class="umbrella"/);
  assert.match(agenda,/homework_due: 2027-01-06T23:59:00\+09:00/);
  assert.match(challenge,/id="prototype"/);
  for(const file of ['content/final-project.md','content/course-guide.md','weeks/week-11/lecture.html']){
    assert.doesNotMatch(read(file),/提出は完成版のみ|Submit only the finished project|提出するのは最終作品の完成版だけ/);
    assert.match(read(file), /(?:1月6日|1\/6).*?23:59/);
    assert.match(read(file), /Jan(?:uary)? 6.*?23:59/);
    assert.doesNotMatch(read(file), /(?:1月7日|1\/7|Jan(?:uary)? 7).{0,15}13:10/);
  }
  assert.match(read('weeks/week-14/lecture.html'),/30 minutes, 10 questions/);
});

test('Agenda deadlines show the actual time in Tokyo for the prototype and final',()=>{
  const source = read('assets/site.js').match(/function homeworkDeadlineHtml\(w\) \{[\s\S]*?\n\}/)[0];
  const deadline = require('node:vm').runInNewContext('('+source+')',{escapeHtml:String});
  const prototype = deadline({homework_due:agenda.match(/homework_due: (.+)/)[1]});
  assert.match(prototype,/2027年1月6日.*23:59 JST/);
  assert.match(prototype,/Jan 6, 2027.*11:59\sPM JST/);
  const final = deadline({homework_due:'2027-01-13T23:59:00+09:00'});
  assert.match(final,/23:59 JST/);
  assert.match(final,/11:59\sPM JST/);
});

test('The live project walkthrough, prototype guide and student notebook use the same Python',()=>{
  const runs=JSON.parse(lecture.match(/id="rule-traces">([\s\S]*?)<\/script>/)[1]);
  assert.deepEqual(runs.map(r=>r.reach),[1,2]);
  assert.deepEqual(runs.map(r=>r.after.split(' ').filter(s=>s==='\\o/').length),[3,5]);
  const notebook=JSON.parse(read('weeks/week-12/practice.ipynb'));
  const examples=notebook.cells.filter(c=>c.cell_type==='code').slice(-4);
  assert.ok(examples[2].source.includes(runs[0].code));
  const scripts=['chat','bike','wave','weather'];
  for (const [index,cell] of examples.entries()) {
    const filename=scripts[index]+'.py';
    assert.equal(cell.source,read('weeks/week-12/'+filename).trimEnd());
    for(const html of [lecture,challenge]) assert.ok(html.includes('href="'+filename+'" download="'+filename+'"'));
    assert.ok(cell.outputs[0].text);

    const source=cell.source.trim().replaceAll('&','&amp;').replaceAll("'",'&#x27;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
    for(const html of [lecture,challenge]) assert.ok(html.includes(source));
    assert.ok(cell.metadata.example_input.length);
    if(index!==2) {
      const file='charts/'+scripts[index]+'-1.png';
      assert.equal(cell.outputs[1].data['image/png'],fs.readFileSync(path.join(base,'weeks/week-12',file)).toString('base64'));
      for(const html of [lecture,challenge]) assert.ok(html.includes('src="'+file+'"'));
      assert.ok(lecture.includes('data-source="plot"'));
      assert.ok(challenge.includes('id="matplotlib"'));
      for(const command of ['python3 -m pip','py -m pip','%pip']) assert.ok(challenge.includes(command+' install matplotlib'));
    }
    if(index===2) {
      const board=JSON.parse(lecture.match(/id="wave-board">([\s\S]*?)<\/script>/)[1]);
      assert.equal(board.frames.length,40);
      assert.equal(board.lights.length,8);
      const ending=board.frames.at(-1).map(line=>line.trimEnd()).join('\n');
      assert.ok(cell.outputs[0].text.includes(ending));
      assert.ok(cell.outputs[0].text.includes('ENCORE!  3 moves'));
      assert.equal(board.states.length,128);
      let index=0;
      for(const seat of board.solution) index=board.states[index].moves[seat-1];
      assert.equal(board.states[index].moves.length,0);
      assert.equal(board.states[index].text,Array(7).fill('\\o/').join(' '));
    }
  }
});

test('All saved weather and bike views are present on slide 15 and in the guide',()=>{
  for(const html of [lecture,challenge]){
    assert.equal((html.match(/data-city=/g)||[]).length,3);
    assert.equal((html.match(/data-plan=/g)||[]).length,2);
    assert.ok(html.includes('data-map="bike_map.html"'));
    for(const [key,count] of [['weather',6],['bike',3],['chat',3]]){
      for(let i=1;i<=count;i++){
        const file='charts/'+key+'-'+i+'.png';
        assert.ok(html.includes('src="'+file+'"') && fs.existsSync(path.join(base,'weeks/week-12',file)));
      }
    }
  }
  assert.equal((read('weeks/week-12/bike_map.html').match(/L\.circleMarker\(/g)||[]).length,10);
});

test('The project is open-ended and every nonblank demo line can be explained',()=>{
  assert.match(challenge,/テーマも、作り方も自由/);
  assert.ok(challenge.indexOf('id="prototype"') < challenge.indexOf('Optional inspiration'));
  assert.doesNotMatch(challenge,/Pick a creature|キャラを決める、返事/);
  const demo=JSON.parse(lecture.match(/id="rule-traces">([\s\S]*?)<\/script>/)[1])[0];
  const ids=demo.code.split('\n').flatMap((line,i)=>line.trim()?[i+1]:[]);
  for(const key of ['line','hint']){
    assert.deepEqual([...lecture.matchAll(new RegExp('data-'+key+'="([0-9]+)"','g'))].map(m=>Number(m[1])),ids);
  }
  assert.match(read('content/final-project.md'),/every part of your code/);
  assert.match(agenda,/どの行も/);
});

test('Prototype instructions agree across the agenda, challenge and closing slide',()=>{
  const prototype=challenge.split('id="prototype"')[1].split('</section>')[0];
  const close=lecture.split('data-ink-id="w12-submit"')[1].split('</section>')[0];
  const homework=agenda.split('## Take-Home Assignment')[1].split('## Resources')[0];
  for(const part of [prototype,close,homework]){
    for(const item of ['.py','.ipynb','ZIP','Markdown','実行方法','工夫','改善','どの行も','ペア']){
      assert.ok(part.includes(item),item);
    }
  }
  for(const part of [prototype,close]){
    assert.match(part,/1月6日（水）23:59/);
    assert.match(part,/JAN 6 · WED · 23:59 JST/);
  }
  assert.match(lecture,/01 \/ 06.*?23:59.*?試作版/);
  assert.doesNotMatch(lecture+challenge,/授業開始（13:10）|JAN 7 · 13:10/);
  assert.ok(prototype.includes('weather.py'));
});
