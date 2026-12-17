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
  assert.match(agenda,/13:40–13:55 \| 15分で10問/);
  assert.match(agenda,/各レベル2問、全10問/);
  assert.match(lecture,/練習10問・AIなし・提出不要/);
  assert.match(agenda, /## In-Class Notebook[^#]+week-12\/practice.html/);
  assert.match(lecture, /href="practice.html"/);
});

test('Lecture moves from samples to project, exam, practice and project work',()=>{
  const sections=[...lecture.matchAll(/data-ink-id="w12-([^"]+)"/g)].map(m=>m[1]);
  assert.deepEqual(sections,['prompt','certifications','why','sample-1','sample-2','sample-4','project','apps','minimum','evolve','explain','rubric','dates','exam','practice','make','build','pair','submit']);
  assert.equal(JSON.parse(read('tools/course-flow-manifest.json')).find(w=>w.week===12).slides,sections.length);
  assert.equal((lecture.match(/data-reveal/g)||[]).length,3);
  assert.equal((lecture.match(/data-pick=/g)||[]).length,3);
  for(const id of ['app-life','app-chat','app-beats']) assert.ok(lecture.includes('id="'+id+'"'));
  assert.doesNotMatch(lecture+challenge,/tap-cat|隣に座れる|傘を持つ|class="umbrella"/);
  assert.match(agenda,/homework_due: 2027-01-07T13:10:00\+09:00/);
  assert.match(challenge,/id="prototype"/);
  for(const file of ['content/final-project.md','content/course-guide.md','weeks/week-11/lecture.html']){
    assert.doesNotMatch(read(file),/提出は完成版のみ|Submit only the finished project|提出するのは最終作品の完成版だけ/);
    assert.match(read(file), /13:10/);
  }
  assert.match(read('weeks/week-14/lecture.html'),/30 minutes, 10 questions/);
});

test('Agenda deadlines show the actual time in Tokyo for the prototype and final',()=>{
  const source = read('assets/site.js').match(/function homeworkDeadlineHtml\(w\) \{[\s\S]*?\n\}/)[0];
  const deadline = require('node:vm').runInNewContext('('+source+')',{escapeHtml:String});
  const prototype = deadline({homework_due:agenda.match(/homework_due: (.+)/)[1]});
  assert.match(prototype,/13:10 JST/);
  assert.match(prototype,/1:10\sPM JST/);
  const final = deadline({homework_due:'2027-01-13T23:59:00+09:00'});
  assert.match(final,/23:59 JST/);
  assert.match(final,/11:59\sPM JST/);
});

test('The live project walkthrough, prototype guide and student notebook use the same Python',()=>{
  const runs=JSON.parse(lecture.match(/id="form-traces">([\s\S]*?)<\/script>/)[1]);
  assert.deepEqual(runs.map(r=>r.forms),[['GHOST','BROCCOLI','LEGEND'],['GHOST','GHOST','BROCCOLI']]);
  const notebook=JSON.parse(read('weeks/week-12/practice.ipynb'));
  const examples=notebook.cells.filter(c=>c.cell_type==='code').slice(-3);
  assert.equal(examples[0].source.trim(),runs[0].code);
  for (const cell of examples) {
    const source=cell.source.trim().replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
    assert.ok(challenge.includes(source) || challenge.includes(source.replaceAll('&quot;','"')));
  }
});

test('The project is open-ended and every nonblank demo line can be explained',()=>{
  assert.match(challenge,/テーマも、作り方も自由/);
  assert.ok(challenge.indexOf('id="prototype"') < challenge.indexOf('Optional inspiration'));
  assert.doesNotMatch(challenge,/Pick a creature|キャラを決める、返事/);
  const demo=JSON.parse(lecture.match(/id="form-traces">([\s\S]*?)<\/script>/)[1])[0];
  const ids=demo.code.split('\n').flatMap((line,i)=>line.trim()?[i+1]:[]);
  for(const key of ['line','hint']){
    assert.deepEqual([...lecture.matchAll(new RegExp('data-'+key+'="([0-9]+)"','g'))].map(m=>Number(m[1])),ids);
  }
  assert.match(read('content/final-project.md'),/every part of your code/);
  assert.match(agenda,/どの行も/);
});
