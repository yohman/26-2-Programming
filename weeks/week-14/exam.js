/* Also used offline. Student input stays in the tab until the student saves a notebook. */
const PythonExam = (() => {
  const number = index => String(index + 1).padStart(2, '0');
  const pick = (value, lang) => typeof value === 'string' ? value : value[lang === 'ja' ? 0 : 1];
  const letters = 'ABCD';
  function fields(q) {
    if (q.items) return q.items;
    if (q.kind === 'explain') return [['出力', 'Output'], ['説明', 'Explanation']];
    const labels = [['解答', 'Answer']];
    if (q.followUp) labels.push(q.followUp);
    return labels;
  }
  const complete = row => row.every(value => value.trim() !== '');

  // Keep all student writing in literal Markdown blocks. Opening the export runs no code.
  function notebook(paper, answers, name, lang) {
    const t = (ja, en) => lang === 'ja' ? ja : en;
    const literal = text => '\n\n' + text.split('\n').map(line => '    ' + line).join('\n');
    const md = source => ({cell_type: 'markdown', metadata: {}, source});
    const version = paper.edition === 'practice' ? t('練習版', 'Practice') : t('本試験', 'Final');
    const cells = [md('# ' + t('Python 基礎試験', 'Python basics') + ' · ' + version +
      literal(name || t('練習用', 'Practice')))];
    paper.questions.forEach((q, i) => {
      let text = '## Level ' + q.level + ' · ' + number(i) + '  ' + pick(q.topic, lang) + ' (' + q.points + t('点', ' pt') + ')\n\n' + pick(q.prompt, lang);
      if (q.code) text += '\n\n~~~python\n' + q.code + '\n~~~';
      if (q.target) text += '\n\n**' + (q.kind === 'code' ? t('戻り値の例','Example return value') : t('出力例', 'Target output')) + '**' + literal(q.target);
      fields(q).forEach((label, j) => {
        let value = answers[i][j];
        if (q.kind === 'choice' && j === 0 && value) {
          const option = q.options[letters.indexOf(value)];
          value += (option.includes('\n') ? '.\n' : '. ') + option;
        }
        text += '\n\n**' + pick(label, lang) + '**' + literal(value.trim() ? value : t('（未解答）', '(blank)'));
      });
      cells.push(md(text));
    });
    return {nbformat: 4, nbformat_minor: 4, metadata: {edition: paper.edition, language_info: {name: 'python'}}, cells};
  }

  function mount() {
    const $ = id => document.getElementById(id);
    const paper = JSON.parse($('paper').textContent);
    const trial = paper.edition === 'practice';
    const preview = new URLSearchParams(location.search).has('p');
    const local = ['127.0.0.1', 'localhost', '[::1]'].includes(location.hostname);
    const questions = paper.questions;
    const key = 'python14-' + paper.edition + '-v3';
    const select = value => pick(value, document.documentElement.lang);
    const t = (ja, en) => select([ja, en]);
    function element(tag, parent, cls, content) {
      const node = document.createElement(tag);
      if (cls) node.className = cls;
      if (content !== undefined) node.textContent = content;
      parent.append(node);
      return node;
    }
    if (!trial) $('agenda').remove();
    else if (preview) $('agenda').href = '../../agenda.html?p=#week-14';
    const locked = trial && !preview && !local && Date.now() < Date.parse(document.body.dataset.release);
    let draft = {};
    let storageOK = true;
    try {
      if (trial && localStorage.getItem('programming-language') === 'en') document.documentElement.lang = 'en';
      draft = JSON.parse(sessionStorage.getItem(key)) || {};
    } catch { storageOK = false; }
    const answers = questions.map((q, i) => fields(q).map((_, j) => {
      const val = draft.answers?.[i]?.[j];
      if (q.kind === 'choice' && j === 0 && !/^[ABCD]$/.test(val)) return '';
      return typeof val === 'string' ? val : '';
    }));
    const review = trial && typeof PracticeGrader !== 'undefined'
      ? PracticeGrader.setup({paper,answers,element,number}) : null;
    const student = $('student');
    student.value = draft.name || '';
    student.required = !trial;
    function saveDraft(event) {
      if (event?.target !== student) review?.reset();
      $('notice').textContent = '';
      student.setCustomValidity('');
      try {
        sessionStorage.setItem(key, JSON.stringify({name:student.value, answers}));
        storageOK = true;
      } catch { storageOK = false; }
      update();
    }
    student.addEventListener('input', saveDraft);

    function code(parent, value) {
      const node = element('code', parent);
      for (const token of value.split(/("[^"\n]*"|\b(?:if|for|in|while|def|return|print|range|len|sort|append|True|False|\d+(?:\.\d+)?)\b)/g)) {
        if (!token) continue;
        if (/^"/.test(token)) element('span', node, 'str', token);
        else if (/^\d+(\.\d+)?$/.test(token)) element('span', node, 'num', token);
        else if (/^(if|for|in|while|def|return|print|range|len|sort|append|True|False)$/.test(token)) element('span', node, 'kw', token);
        else node.append(token);
      }
    }
    function choices(section, q, i) {
      const group = element('fieldset', section, 'choices');
      element('legend', group, 'sr', select(q.prompt));
      const multiline = q.options.some(option => option.includes('\n'));
      const grid = element('div', group, multiline ? 'options snippets' : 'options');
      q.options.forEach((option, k) => {
        const label = element('label', grid);
        const input = element('input', label);
        input.type = 'radio';
        input.name = section.id;
        input.value = letters[k];
        input.checked = answers[i][0] === input.value;
        element('span', label, 'letter', input.value);
        if (q.target) code(label, option);
        else element('code', label, '', option);
        input.addEventListener('change', () => {
          answers[i][0] = input.value;
          saveDraft();
        });
      });
    }
    function question(q, i) {
      const id = 'q' + number(i);
      const firstAtLevel = questions[i-1]?.level !== q.level;
      const link = element('a', $('index'));
      if (firstAtLevel) link.classList.add('level-start');
      link.href = '#' + id;
      element('span', link, 'index-number', number(i));
      element('span', link, '', select(q.topic));
      const section = element('section', $('questions'), 'question');
      section.id = id;
      const level = element('p',section,'group', 'Level ' + q.level);
      if (!firstAtLevel) level.classList.add('continued');
      const heading = element('h2', section);
      element('span', heading, 'number', number(i));
      heading.append(select(q.topic));
      element('small', heading, '', q.points + t('点', q.points === 1 ? ' pt' : ' pts'));
      const prompt = element('p', section, 'prompt', select(q.prompt));
      prompt.id = id + '-prompt';
      if (q.code) code(element('pre', section), q.code);
      if (q.target) {
        const target = element('div',section,'target');
        element('span',target,'',q.kind === 'code' ? t('戻り値の例','Example return value') : t('出力例','Target output'));
        element('code',target,'',q.target);
      }
      fields(q).forEach((label,j) => {
        if (q.kind === 'choice' && j === 0) {
          choices(section, q, i);
          return;
        }
        const line = element('div', section, q.items ? 'pair' : 'answer');
        const title = element('label', line, fields(q).length === 1 ? 'sr' : '');
        if (q.items && typeof label === 'string') code(title,label);
        else title.textContent = select(label);
        const multi = ['code','lines','explain'].includes(q.kind);
        const input = element(q.kind === 'types' ? 'select' : multi ? 'textarea' : 'input',line);
        title.htmlFor = input.id = id + '-' + j;
        input.setAttribute('aria-describedby', prompt.id);
        if (q.kind === 'types') {
          input.add(new Option(t('型を選ぶ','Type'), ''));
          for (const type of ['int','float','str','bool','list','dict']) input.add(new Option(type, type));
        } else {
          input.spellcheck = false;
          input.autocapitalize = 'off';
          input.setAttribute('autocorrect', 'off');
          if (multi) input.rows = q.kind === 'code' ? 4 : 2;
          input.placeholder = j && q.followUp ? t('解答','Answer') : q.items ? t('解答','Answer') :
            ['code','line'].includes(q.kind) ? t('Python コード','Python code') :
            j ? t('自分の言葉で','In your own words') : t('出力','Output');
        }
        input.value = answers[i][j];
        input.addEventListener('input', () => {
          answers[i][j] = input.value;
          saveDraft();
        });
      });
    }
    function update() {
      const missing = [];
      answers.forEach((row,i) => {
        const done = complete(row);
        $('index').children[i].classList.toggle('done', done);
        if (!done) missing.push(i);
      });
      const n = questions.length - missing.length;
      $('count').textContent = n + ' / ' + questions.length + t(' 問入力済み',' answered');
      const meter = document.querySelector('progress');
      meter.value = n;
      meter.setAttribute('aria-label',$('count').textContent);
      $('missing').replaceChildren();
      if (missing.length) {
        $('missing').append(t('未解答あり  ', 'Still open  '));
        missing.forEach(i => {element('a',$('missing'),'',number(i)).href = '#q' + number(i);});
      } else $('missing').textContent = t('全問入力済みです。','All questions have an answer.');
      $('storage').textContent = storageOK
        ? t('下書きはこのタブにのみ保存されます。閉じる前にファイルを保存してください。','Drafts stay in this tab. Save the file before closing it.')
        : t('下書き保存が使えません。ページを閉じたり更新したりする前にファイルを保存してください。','Draft storage unavailable. Save the file before refreshing or closing.');
    }
    function render() {
      document.querySelectorAll('[data-ja]').forEach(node => node.textContent = t(node.dataset.ja,node.dataset.en));
      $('language').textContent = t('EN','日本語');
      if (locked) {
        $('locked').hidden = false;
        $('locked').textContent = t('練習版は2027年1月14日 12:00 に公開します。','Practice opens January 14, 2027 at noon JST.');
        return;
      }
      $('exam').hidden = false;
      $('edition').textContent = (trial ? t('練習版','Practice') : t('本試験','Final exam')) + t('  ·  全10問  /  20点','  ·  10 questions  /  20 pts');
      document.title = document.querySelector('h1').textContent + ' · ' + $('edition').textContent;
      $('index').setAttribute('aria-label',t('問題一覧','Questions'));
      $('questions').replaceChildren();
      $('index').replaceChildren();
      questions.forEach(question);
      review?.render();
      $('name-label').textContent = trial ? t('氏名（練習では任意）','Name (optional for practice)') : t('氏名','Full name');
      $('handoff').textContent = trial
        ? t('練習版の提出は不要です。必要なら解答を保存できます。','Save a copy if you like. No submission is needed for practice.')
        : t('解答ファイルを保存し、授業中にUNIPAへ提出してください。保存だけでは提出になりません。','Save your answers, then upload the file to UNIPA during class. Saving does not submit it.');
      $('notice').textContent = '';
      update();
    }
    $('language').onclick = () => {
      document.documentElement.lang = t('en','ja');
      try { if (trial) localStorage.setItem('programming-language', document.documentElement.lang); } catch {}
      render();
    };
    // Enter in a short answer must not download an unfinished paper.
    const form = document.querySelector('form');
    form.addEventListener('keydown', event => {
      if (!event.isComposing && event.key === 'Enter' && event.target.matches('input')) event.preventDefault();
    });
    form.addEventListener('submit', event => {
      event.preventDefault();
      const name = student.value.trim();
      if (!trial && !name) {
        student.setCustomValidity(t('氏名を入力してください。','Enter your name.'));
        student.reportValidity();
        return;
      }
      const file = notebook(paper, answers, name, document.documentElement.lang);
      const download = document.createElement('a');
      const safe = name.replace(/[^\p{L}\p{N}_-]+/gu, '_');
      download.download = (safe ? safe + '_' : '') + 'python_' + paper.edition + '.ipynb';
      download.href = URL.createObjectURL(new Blob([JSON.stringify(file, null, 2)], {type:'application/octet-stream'}));
      document.body.append(download);
      download.click();
      download.remove();
      setTimeout(() => URL.revokeObjectURL(download.href), 30000);
      $('notice').textContent = download.download + ' · ' +
        (trial ? t('ダウンロード先を確認してください。','Check your downloads.') : t('このファイルをUNIPAへ提出してください。','Upload this file to UNIPA.'));
    });
    render();
  }
  return {mount, notebook, fields, complete};
})();
if (typeof document !== 'undefined') PythonExam.mount();
if (typeof module !== 'undefined') module.exports = PythonExam;
