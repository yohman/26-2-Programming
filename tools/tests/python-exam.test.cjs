const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const folder = path.join(__dirname, '../../weeks/week-14');
const html = fs.readFileSync(path.join(folder,'exam.html'),'utf8');
const exam = require(path.join(folder,'exam.js'));
const paper = JSON.parse(html.match(/<script id="paper" type="application\/json">([\s\S]*?)<\/script>/)[1]);

test('Week 14 publishes a practice paper with four five-point sections', () => {
  assert.equal(paper.edition, 'practice');
  assert.match(html, /data-release="2027-01-14T12:00:00\+09:00"/);
  assert.equal(paper.questions.length, 10);
  for (const [start,end] of [[0,3],[3,6],[6,8],[8,10]]) {
    assert.equal(paper.questions.slice(start,end).reduce((sum,q)=>sum+q.points,0),5);
  }
  for (const q of paper.questions) {
    assert.equal(q.prompt.length, 2);
    assert.ok(!('answer' in q));
  }
  assert.equal(exam.fields(paper.questions[2]).length, 6);
});
test('Answers, blanks and indentation survive the notebook export in both languages', () => {
  const rows = paper.questions.map(q => exam.fields(q).map(()=>''));
  rows[2][0] = 'int';
  rows[8][0] = 'def example(x):\n    return x\n~~~\n<script>1</script>';
  rows[9] = ['0\n1','説明'];
  assert.equal(exam.complete(rows[2]),false);
  assert.equal(exam.complete(['   ']),false);
  assert.equal(exam.complete(['0']),true);
  for (const lang of ['ja','en']) {
    const book = JSON.parse(JSON.stringify(exam.notebook(paper,rows,'入力例',lang)));
    assert.equal(book.cells.length,11);
    assert.equal(book.nbformat,4);
    assert.ok(book.cells.every(c=>c.cell_type==='markdown'));
    assert.match(book.cells[0].source,/入力例/);
    assert.match(book.cells[3].source,/    int/);
    assert.ok(book.cells[3].source.includes(lang==='ja'?'未解答':'(blank)'));
    assert.ok(book.cells[9].source.endsWith('    def example(x):\n        return x\n    ~~~\n    <script>1</script>'));
    assert.match(book.cells[10].source,/    0\n    1[\s\S]+    説明/);
  }
});

test('Single-choice items record the letter and code, with a separate answer for the loop trace', () => {
  const rows = paper.questions.map(q => exam.fields(q).map(() => ''));
  const choices = paper.questions.flatMap((q,i) => q.kind === 'choice' ? [i] : []);
  assert.deepEqual(choices,[0,3,6]);
  for (const i of choices) {
    assert.equal(new Set(paper.questions[i].options).size,4);
    rows[i][0]='A';
  }
  assert.equal(exam.complete(rows[0]),true);
  assert.equal(exam.complete(rows[6]),false);
  rows[6][1]='i values';
  assert.equal(exam.complete(rows[6]),true);
  for (const lang of ['ja','en']) {
    const book = exam.notebook(paper,rows,'',lang);
    for (const i of choices) {
      const q=paper.questions[i];
      const text=book.cells[i+1].source;
      const prefix = q.options[0].includes('\n') ? 'A.\n    ' : 'A. ';
      assert.ok(text.includes(prefix+q.options[0].replaceAll('\n','\n    ')));
      if (q.target) assert.ok(text.includes(q.target.replaceAll('\n','\n    ')));
    }
    assert.ok(book.cells[7].source.includes('i values'));
  }
});
