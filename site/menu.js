// BARRA DO TOPO: acende a parte em que a pessoa está e vai enchendo a linha
// conforme ela avança.
const todos = [...document.querySelectorAll('.topo nav a')];
const emAssuntos = document.querySelector('.assuntos');
const doTopo = l => l.getAttribute('href').includes('#'); // Assuntos é uma página, não uma parte do Início
const links = todos.filter(l => emAssuntos ? !doTopo(l) : doTopo(l));
const partes = emAssuntos ? [] : links.map(l => document.querySelector(l.getAttribute('href').replace(/^index\.html/, '')));
const naLista = document.querySelector('.todas, .jogo'); // páginas fora do Início contam como Traduções

let clicado = -1; // quem clicou no menu vê aquele item aceso até rolar por conta própria

function marcar() {
  const barra = document.querySelector('.topo').offsetHeight;
  const fim = Math.max(1, document.documentElement.scrollHeight - innerHeight);
  let atual = -1, quanto = 0;
  if (naLista) { atual = 0; quanto = fim > 1 ? Math.min(1, scrollY / fim) : 1; }
  else {
    // Onde cada parte começa. As últimas são curtas, então ganham um pedaço garantido da rolagem.
    const inicios = partes.map(p => p.getBoundingClientRect().top + scrollY - barra - 2);
    let limite = fim;
    for (let i = inicios.length - 1; i >= 0; i--) limite = inicios[i] = Math.min(inicios[i], limite - 110);
    atual = inicios.findLastIndex(y => scrollY >= y);
    if (clicado >= 0) atual = clicado;
    if (atual >= 0) {
      const ate = inicios[atual + 1] ?? fim;
      quanto = Math.min(1, Math.max(0, (scrollY - inicios[atual]) / (ate - inicios[atual])));
    }
  }
  links.forEach((l, i) => {
    if (i === atual) l.setAttribute('aria-current', naLista ? 'page' : 'location'); else l.removeAttribute('aria-current');
    l.style.setProperty('--cheio', i === atual ? Math.max(.08, quanto) : 0);
  });
}
links.forEach((l, i) => l.addEventListener('click', () => { clicado = i; marcar(); }));
for (const gesto of ['wheel', 'touchmove', 'keydown', 'pointerdown']) addEventListener(gesto, () => { clicado = -1; }, { passive: true });
addEventListener('scroll', marcar, { passive: true });
addEventListener('resize', marcar);
addEventListener('load', marcar);
marcar();

// BUSCA da página de traduções (só aparece quando há muitos jogos)
const busca = document.querySelector('.busca');
if (busca) {
  const simples = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const cartoes = [...document.querySelectorAll('.lista li')].map(li => [li, simples(li.querySelector('h3').textContent + ' ' + li.querySelector('.onde').textContent)]);
  busca.addEventListener('input', () => {
    const palavras = simples(busca.value).split(/\s+/).filter(Boolean);
    let achou = 0;
    for (const [li, texto] of cartoes) { li.hidden = !palavras.every(p => texto.includes(p)); achou += !li.hidden; }
    document.querySelector('.nada').hidden = achou > 0;
    marcar();
  });
}
