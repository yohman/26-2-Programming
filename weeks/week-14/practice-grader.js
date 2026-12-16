/* Practice only. Mark short, specified answers without executing student input. */
const PracticeGrader = (() => {
  const letters = 'ABCD';
  const clean = s => s.normalize('NFKC').trim();
  const carExample = 'def cars(n):\n    return "[]" * n';
  function cars(raw) {
    const lines = raw.replace(/\r/g,'').split('\n')
      .map(s => s.replace(/#.*$/,'').trimEnd()).filter(Boolean);
    const header = /^def\s+cars\s*\(\s*n\s*,?\s*\)\s*:$/.test(lines[0] || '');
    const body = lines[1] || '';
    const statement = body.match(/^[ \t]+return\b(.*)$/);
    // Only the repetition expression specified in the prompt, in either order.
    function strip(expr) {
      let s = expr.trim();
      while (s[0] === '(' && s.endsWith(')')) {
        let depth = 0;
        for (let i=0; i<s.length-1; i++) {
          if (s[i] === '(') depth++;
          if (s[i] === ')' && --depth <= 0) return s;
        }
        if (depth !== 1) return s;
        s = s.slice(1,-1).trim();
      }
      return s;
    }
    const parts = strip(statement?.[1] || '').split('*').map(strip);
    const unit = s => s === '"[]"' || s === "'[]'";
    const result = lines.length === 2 && parts.length === 2 &&
      ((unit(parts[0]) && parts[1] === 'n') || (unit(parts[1]) && parts[0] === 'n'));
    return {header, result, body};
  }

  function grade(paper, answers, lang) {
    if (paper.edition !== 'practice') throw new Error('Practice only');
    const t = (ja,en) => lang === 'ja' ? ja : en;
    const select = value => typeof value === 'string' ? value : t(...value);
    const results = paper.questions.map((q,i) => {
      const row = answers[i];
      const parts = [];
      function check(j,expected,why,ok=clean(row[j]) === expected,points=q.points/row.length) {
        const value = row[j].trim();
        const choice = q.kind === 'choice' && j===0;
        const format = s => choice && s ? s + '. ' + q.options[letters.indexOf(s)] : s;
        const label = q.items?.[j] || (j===1 ? q.followUp : '');
        parts.push({points, earned:ok && value ? points : 0, label:select(label), given:format(value),
          correct:format(expected), why});
      }
      switch (i+1) {
        case 1:
          check(0,'B',t('cat は変数名です。* 2 で中身の文字列を2回繰り返すので、ネコが隙間なく2匹並びます。','cat is a variable. Multiplying its value by 2 repeats the drawing without inserting a space.'));
          break;
        case 2:
          check(0,'10',t('かけ算が先です。3回 × 2点で6点。最初の4点を足すと10点です。','Multiplication comes first. Three hits earn 6 points, which are added to the original 4.'));
          break;
        case 3:
          check(0,'C',t('60と80を出力するには、60以上を選ぶ >= を使います。> では60が抜け、== では80が抜けます。<= は40と60を選んでしまいます。','Use >= to include 60 and 80. With > you miss 60, with == you miss 80, and with <= you get 40 and 60.'));
          break;
        case 4:
          check(0,'1',t('最初の行で o の前にドットが1個。最初の i は1です。','The first frame has one dot before o, so i starts at 1.'));
          check(1,'4',t('最後に必要な i は3。range は終点を含まないので、3の次の4で止めます。','The last frame needs i = 3. range excludes its stop value, so use 4 to include 3.'));
          break;
        case 5: {
          const types = [
            ['int','3 は小数点のない整数です。','3 is an integer with no decimal point.'],
            ['str','引用符で囲んだ「柏」は文字列です。','The quotes around 柏 make it a string.'],
            ['bool','False は真偽値です。引用符がないので文字列ではありません。','False is a Boolean. A quoted "False" would be a string.'],
            ['list','角括弧の中に順番に値を並べるとリストになります。','Square brackets hold an ordered list of values.'],
            ['float','0.5 は小数点を含む浮動小数点数です。','The decimal point in 0.5 makes it a float.'],
            ['dict','波括弧の中で "score" と 4 をキーと値の組にした辞書です。','The braces contain a key ("score") and its value (4), forming a dictionary.']
          ];
          types.forEach(([type,ja,en],j)=>check(j,type,t(ja,en)));
          break;
        }
        case 6: {
          const {header,result,body} = cars(row[0]);
          let why = '';
          if (!header) why += t('1行目は def、関数名 cars、引数 (n)、最後にコロンが必要です。','Start with def, the name cars, the parameter (n) and a colon. ');
          if (!result) {
            if (body && !/^\s/.test(body)) why += t('2行目を字下げします。','Indent the second line. ');
            if (/\bprint\b/.test(body)) why += t('print は表示するだけです。','print only displays a value. ');
            why += t('2行目は return で "[]" を n 回繰り返した文字列を返します。3に固定すると別の引数に対応できません。','Return "[]" repeated n times on line two. Using a fixed 3 would fail for other arguments.');
          }
          check(0,carExample,why,header && result);
          if (header !== result) parts[0].earned = 0.5;
          break;
        }
        case 7: {
          const line = row[0].trim().replace(/#.*$/,'').trim();
          const update = /^n\s*(?:-=\s*\+?2|\+=\s*-\s*2|=\s*n\s*-\s*2)$/.test(line);
          check(0,'n -= 2',t('6 → 4 → 2 と毎回2ずつ減ります。表示の後に n を更新しないと同じ値が続きます。','Each printed value is two smaller. Subtract 2 after printing to move from 6 to 4 to 2.'),update);
          check(1,'0',t('2を表示した後も、もう一度2を引きます。n が0になったところで n > 0 が成り立たなくなります。','The last printed value is 2. Subtract 2 once more and n becomes 0, so the next test fails.'));
          break;
        }
        case 8:
          check(0,'3',t('6以上の件数だけを追加すると [7, 8, 6]。len は合計ではなく要素の個数を返します。','The filter keeps 7, 8 and 6. len counts the three entries, including the day with exactly 6.'));
          check(1,'7',t('append は見つけた順に追加します。最初に条件を満たすのは7で、添字は0です。','append keeps the original order. The first count that passes is 7, so it occupies index 0.'));
          break;
        case 9: {
          const outputs = {A:'8, 4',B:'9, 4',C:'4, 3'}[row[0]];
          const detail = outputs ? t('選んだコードの出力は ' + outputs + ' です。','Your loop prints ' + outputs + '. ') : '';
          check(0,'D',detail + t('最初の [0] で上の行 [6, 9, 4] を選びます。次の [i] で先頭から2つの得点を読みます。','The first [0] selects the top row [6, 9, 4]. The next index [i] reads its first two scores.'));
          check(1,'0, 1',t('range(2) が作る添字は0と1です。6と9はその位置に入っている値です。','range(2) produces indices 0 and 1. The values at those positions are 6 and 9.'),
            /^(?:0\s*(?:,|、|→|->|と|\s)\s*1|\[\s*0\s*,\s*1\s*\]|\(\s*0\s*,\s*1\s*\))$/.test(clean(row[1])));
          break;
        }
        case 10:
          check(0,'.[][][]',t('sort() で [1, 3] が先頭に来ます。ドットを1個、その後ろに車両を3つ並べます。','Sorting puts [1, 3] first. The first number makes one dot and the second makes three cars.'), row[0].trim()==='.[][][]');
          check(1,'..[]',t('次の行は [2, 1]。row[0] はドットの数、row[1] は車両の数なので、ドット2個と車両1つです。','The second row is [2, 1]. row[0] gives two dots and row[1] gives one car.'), row[1].trim()==='..[]');
          break;
        default: throw new Error('Missing practice rubric');
      }
      return {parts,earned:parts.reduce((sum,part)=>sum+part.earned,0),points:q.points};
    });
    return {results,total:results.reduce((sum,r)=>sum+r.earned,0),max:results.reduce((sum,r)=>sum+r.points,0)};
  }

  function setup({paper,answers,element,number}) {
    const finish = document.getElementById('finish');
    const button = element('button',finish,'grade');
    button.type = 'button';
    button.id = 'grade';
    const result = element('div',finish,'report');
    result.hidden = true;
    result.id = 'results';
    button.setAttribute('aria-controls',result.id);
    finish.querySelector('label').before(button,result);
    const t = (ja,en) => document.documentElement.lang === 'ja' ? ja : en;
    const title = q => typeof q.topic === 'string' ? q.topic : t(...q.topic);
    let graded = false;
    function render() {
      button.textContent = graded ? t('もう一度採点する','Grade again') : t('採点する','Grade my answers');
      result.hidden = !graded;
      result.replaceChildren();
      if (!graded) return;
      const {results,total,max} = grade(paper,answers,document.documentElement.lang);
      const heading = element('h3',result,'score');
      heading.tabIndex = -1;
      element('span',heading,'',t('練習の結果','Practice score'));
      element('strong',heading,'',total + ' / ' + max);
      const levels = element('div',result,'subscores');
      const totals = new Map();
      results.forEach((r,i)=>{
        const level = paper.questions[i].level;
        totals.set(level,(totals.get(level)||0)+r.earned);
      });
      for(const [level,earned] of totals) {
        const item=element('span',levels);
        element('small',item,'','Level '+level);
        element('b',item,'',earned+' / 4');
      }
      if (total === max) {
        element('p',result,'',t('全問正解です。','All answers are correct.'));
        return;
      }
      element('p',result,'',t('見直したい問題を選んで、直したらもう一度採点しましょう。未解答は0点です。','Select a question to revise it, then grade again. Blank answers earn zero.'));
      results.forEach((r,i)=>{
        if (r.earned === r.points) return;
        const q = paper.questions[i];
        const entry = element('article',result,'review-item');
        const line = element('h4',entry);
        const back = element('a',line,'',number(i)+'  '+title(q));
        back.href='#q'+number(i);
        element('span',line,'',r.earned+' / '+r.points);
        for (const part of r.parts) {
          if (part.earned === part.points) continue;
          const block=element('div',entry,'correction');
          if (part.label) element('p',block,'field-label',part.label);
          const pair = element('dl',block);
          for (const [label,value] of [[t('あなたの解答','Your answer'),part.given || t('未解答','Blank')],[t('解答例','Expected'),part.correct]]) {
            element('dt',pair,'',label);
            element('dd',pair,'',value);
          }
          element('p',block,'',part.why);
        }
      });
    }
    button.addEventListener('click',()=>{
      graded = true;
      render();
      result.querySelector('h3').focus({preventScroll:true});
      result.scrollIntoView({block:'start'});
    });
    return {render,reset(){
      if (!graded) return;
      graded=false;
      render();
    }};
  }
  return {grade,setup};
})();
if (typeof module !== 'undefined') module.exports = PracticeGrader;
