// Small interactive shell in the contact section.
const EMAIL = 'bar.pesso26@gmail.com';
const LINKEDIN = 'https://linkedin.com/in/bar-pesso';

const commands = {
  help: () => [
    'available commands:',
    '  <span class="hl">whoami</span>     short intro',
    '  <span class="hl">projects</span>   selected work',
    '  <span class="hl">stack</span>      tools I use daily',
    '  <span class="hl">contact</span>    how to reach me',
    '  <span class="hl">clear</span>      clear the screen',
  ].join('\n'),
  whoami: () => 'Bar Pesso. Software & AI developer @ Minrav IFM.\nBuilding agents, RAG systems and privacy-first AI.\nFinal-year B.Sc. Information Systems Engineering, BGU.',
  projects: () => [
    '<span class="hl">tender-analysis</span>   LLM engine for Hebrew tender documents',
    '<span class="hl">finance-platform</span>  legacy workflows to cloud-native',
    '<span class="hl">private-ai</span>        on-prem and air-gapped AI for sensitive data',
    '<span class="hl">lab-rag</span>           RAG knowledge system with local LLMs',
    '<span class="hl">bgracing-ci</span>       CI/CD + Python to C++ for an autonomous race car',
    '<span class="hl">soc-automation</span>    Sentinel playbooks and KQL analytics',
  ].join('\n'),
  ls: () => commands.projects(),
  stack: () => 'python · fastapi · c++ · typescript · next.js\nclaude api · langchain · n8n · ollama · chromadb\ndocker · ci/cd · gcp cloud run · azure · aws',
  contact: () => `email     <a href="mailto:${EMAIL}">${EMAIL}</a>\nlinkedin  <a href="${LINKEDIN}" target="_blank" rel="noopener">linkedin.com/in/bar-pesso</a>`,
  email: () => { window.location.href = `mailto:${EMAIL}`; return `opening mail client...`; },
  sudo: () => 'nice try.',
};

const escape = (s) => s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export function initTerminal(out, form) {
  if (!out || !form) return () => {};
  const input = form.querySelector('input');
  const history = [];
  let hIdx = 0;

  const print = (html, cls) => {
    const div = document.createElement('div');
    if (cls) div.className = cls;
    div.innerHTML = html;
    out.appendChild(div);
    out.scrollTop = out.scrollHeight;
  };

  // replace: clear the screen first (used by the sidebar, which switches views)
  const run = (raw, { replace = false } = {}) => {
    const cmd = raw.trim().toLowerCase();
    if (replace) out.innerHTML = '';
    out.dispatchEvent(new CustomEvent('term:run', { detail: cmd, bubbles: true }));
    print(escape(raw), 'cmd');
    if (!cmd) return;
    if (cmd === 'clear') { out.innerHTML = ''; return; }
    const fn = commands[cmd];
    print(fn ? fn() : `command not found: ${escape(cmd)}. try <span class="hl">help</span>`);
    if (replace) out.scrollTop = 0;
  };

  print('bar-pesso shell v1.0  ·  type <span class="hl">help</span> to start');
  print(commands.whoami());

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const v = input.value;
    if (v.trim()) { history.push(v); hIdx = history.length; }
    run(v);
    input.value = '';
  });
  input.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowUp' && hIdx > 0) { input.value = history[--hIdx]; e.preventDefault(); }
    if (e.key === 'ArrowDown') { hIdx = Math.min(hIdx + 1, history.length); input.value = history[hIdx] ?? ''; }
  });
  return run;
}
