/* Render terminal text and basic ANSI colors and cursor movement. */
const TerminalOutput = (() => {
  const colors = ['#abb6c3','#ff828c','#79d9a6','#ffd47b','#8bbcff','#e3a7f6','#7de0df','#f2f6ff'];

  function create(screen, onFrame) {
    let rows = [[]], row = 0, col = 0, color = '', pending = '', frame = 0;
    function line() { return rows[row] ||= []; }
    function escape(sequence) {
      const action = sequence.at(-1), params = sequence.slice(2,-1).split(';').map(Number);
      const distance = params[0] || 1;
      if (action === 'J' && params[0] === 2) rows = [[]];
      if (action === 'J' && params[0] === 0) {
        line().length = Math.min(col, line().length);
        rows.length = row + 1;
      }
      if (action === 'K') { if (params[0] === 2) rows[row] = []; else line().length = Math.min(col, line().length); }
      if (action === 'H' || action === 'f') { row = Math.min(259, distance - 1); col = Math.min(399, (params[1] || 1) - 1); }
      if (action === 'A') row = Math.max(0, row - distance);
      if (action === 'B') row = Math.min(259, row + distance);
      if (action === 'C') col = Math.min(399, col + distance);
      if (action === 'D') col = Math.max(0, col - distance);
      if (action === 'm') for (const value of params) {
        if (value === 0 || value === 39) color = '';
        if (value >= 30 && value <= 37) color = colors[value - 30];
        if (value >= 90 && value <= 97) color = colors[value - 90];
      }
    }
    function refresh() {
      frame = 0;
      const fragment = document.createDocumentFragment();
      for (let i = 0; i < rows.length; i++) {
        const cells = rows[i] || [];
        let text = '', ink = '';
        function flush() {
          if (!text) return;
          if (ink) {
            const run = document.createElement('span');run.style.color = ink;run.textContent = text;fragment.append(run);
          } else fragment.append(text);
          text = '';
        }
        for (const cell of cells) {
          const next = cell?.color || '';
          if (next !== ink) { flush(); ink = next; }
          text += cell?.char || ' ';
        }
        flush();
        if (i < rows.length-1) fragment.append('\n');
      }
      screen.replaceChildren(fragment);
      screen.scrollTop = screen.scrollHeight;
      onFrame?.();
    }
    return chunk => {
      const input = pending + chunk;
      pending = '';
      for (let i = 0; i < input.length;) {
        const char = String.fromCodePoint(input.codePointAt(i));
        if (char === '\x1b') {
          const match = /^\x1b\[[0-?]*[ -/]*[@-~]/.exec(input.slice(i));
          if (match) { escape(match[0]); i += match[0].length; continue; }
          if (/^\x1b(?:\[[0-?]*[ -/]*)?$/.test(input.slice(i))) { pending = input.slice(i); break; }
        } else if (char === '\r') col = 0;
        else if (char === '\n') {
          row++;col=0;
          if (row >= 260) { rows.shift(); row--; }
          line();
        } else if (char === '\b') col = Math.max(0,col-1);
        else if (char === '\t') col = Math.min(399,col+8-col%8);
        else if (char >= ' ' && char !== '\x7f' && col < 400) line()[col++] = {char,color};
        i += char.length;
      }
      if (!frame) frame = requestAnimationFrame(refresh);
    };
  }
  return { create };
})();
