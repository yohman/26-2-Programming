const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const folder = path.join(__dirname, '../../weeks/week-14');
const html = fs.readFileSync(path.join(folder,'exam.html'),'utf8');
const exam = require(path.join(folder,'exam.js'));
const paper = JSON.parse(html.match(/<script id="paper" type="application\/json">([\s\S]*?)<\/script>/)[1]);
const {grade} = require(path.join(folder,'practice-grader.js'));

const blank = () => paper.questions.map(q => exam.fields(q).map(()=>''));
const correct = () => [
  ['B'], ['10'], ['C'], ['1','4'], ['int','str','bool','list','float','dict'],
  ['def cars(n):\n    return "[]" * n'], ['n -= 2','0'], ['3','7'], ['D','0, 1'], ['.[][][]','..[]']
];

test('The practice paper has two questions and four points at each of five levels', () => {
  assert.equal(paper.edition, 'practice');
  assert.match(html, /data-release="2027-01-14T12:00:00\+09:00"/);
  assert.equal(paper.questions.length, 10);
  for (let level = 1; level <= 5; level++) {
    const pair = paper.questions.slice(level*2-2,level*2);
    assert.ok(pair.every(q => q.level === level && q.prompt.length === 2));
    assert.equal(pair[0].points + pair[1].points,4);
  }
  assert.deepEqual(blank().map(r=>r.length),correct().map(r=>r.length));
  assert.ok(html.indexOf('practice-grader.js') < html.indexOf('src="exam.js'));
  assert.throws(()=>grade({...paper,edition:'final'},correct(),'en'),/Practice only/);
});

test('Practice feedback scores individual parts, with reasons in either language', () => {
  for (const lang of ['ja','en']) {
    const all = grade(paper,correct(),lang);
    assert.equal(all.total,20);
    assert.equal(all.max,20);
    assert.equal(grade(paper,blank(),lang).total,0);
    for (const [i,row] of correct().entries()) {
      for (const j of row.keys()) {
        const attempt = correct();
        attempt[i][j] = paper.questions[i].kind === 'choice' && !j ? 'A' : 'wrong';
        const review = grade(paper,attempt,lang);
        const part = review.results[i].parts[j];
        assert.equal(review.total,20-part.points);
        assert.equal(part.earned,0);
        assert.ok(part.correct && part.given);
        assert.match(part.why,lang==='ja'?/[ぁ-ん]/:/[a-z]/i);
      }
    }
  }
});

test('Common equivalent forms work, edits change scores and typed Python is never run', () => {
  const rows = correct();
  rows[1] = ['１０'];
  rows[5] = ["def cars( n ):\n    return (n * '[]')  # train"];
  rows[6] = ['n = n - 2','０'];
  rows[8][1] = '０、１';
  assert.equal(grade(paper,rows,'ja').total,20);
  rows[5] = ['def cars(n):\n    print("[]" * n)'];
  assert.equal(grade(paper,rows,'en').total,19.5);
  assert.match(grade(paper,rows,'en').results[5].parts[0].why,/print/);
  rows[5] = ['def cars(n):\nreturn "[]" * n'];
  rows[4][1] = '';
  assert.equal(grade(paper,rows,'ja').total,19);
  rows[5] = ['throw new Error("student input")'];
  assert.equal(grade(paper,rows,'en').total,18.5);
});

test('Answers, blanks and indentation survive notebook export in both languages', () => {
  const rows = blank();
  rows[4][0] = 'int';
  rows[5][0] = 'def example(x):\n    return x\n~~~\n<script>1</script>';
  rows[9] = ['0\n1','説明'];
  assert.equal(exam.complete(rows[4]),false);
  assert.equal(exam.complete(['   ']),false);
  assert.equal(exam.complete(['0']),true);
  for (const lang of ['ja','en']) {
    const book = JSON.parse(JSON.stringify(exam.notebook(paper,rows,'入力例',lang)));
    assert.equal(book.cells.length,11);
    assert.equal(book.nbformat,4);
    assert.ok(book.cells.every(c=>c.cell_type==='markdown'));
    assert.match(book.cells[0].source,/入力例/);
    assert.match(book.cells[5].source,/    int/);
    assert.ok(book.cells[5].source.includes(lang==='ja'?'未解答':'(blank)'));
    assert.ok(book.cells[6].source.endsWith('    def example(x):\n        return x\n    ~~~\n    <script>1</script>'));
    assert.match(book.cells[10].source,/    0\n    1[\s\S]+    説明/);
  }
});

test('Single-choice items record the letter and code, with a separate loop trace', () => {
  const rows = blank();
  const choices = paper.questions.flatMap((q,i) => q.kind === 'choice' ? [i] : []);
  assert.deepEqual(choices,[0,2,8]);
  for (const i of choices) {
    assert.equal(new Set(paper.questions[i].options).size,4);
    rows[i][0]='A';
  }
  assert.equal(exam.complete(rows[0]),true);
  assert.equal(exam.complete(rows[8]),false);
  rows[8][1]='i values';
  assert.equal(exam.complete(rows[8]),true);
  for (const lang of ['ja','en']) {
    const book = exam.notebook(paper,rows,'',lang);
    for (const i of choices) {
      const q=paper.questions[i];
      const text=book.cells[i+1].source;
      const prefix = q.options[0].includes('\n') ? 'A.\n    ' : 'A. ';
      assert.ok(text.includes(prefix+q.options[0].replaceAll('\n','\n    ')));
      if (q.target) assert.ok(text.includes(q.target.replaceAll('\n','\n    ')));
    }
    assert.ok(book.cells[9].source.includes('i values'));
  }
});
