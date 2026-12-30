const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
const palco = document.querySelector('.palco');
const disquete = document.querySelector('.disquete');
const luz = document.querySelector('.luz');
const espera = ms => new Promise(r => setTimeout(r, ms));

// Espessura do disquete: camadas empilhadas
for (let z = 0; z <= 16; z += 2) {
  const camada = document.createElement('i');
  camada.style.transform = `translateZ(${z}px)`;
  if (z === 16) camada.className = 'frente';
  disquete.prepend(camada);
}

// A frase sempre volta ao português: inglês, português, japonês, português. Depois repete.
// Para mudar os tempos (em milésimos de segundo) ou as frases, edite aqui.
const frases = [
  { linhas: ['Play in', 'English'], tempo: 1800 },
  { linhas: ['Jogue em', 'português'], tempo: 4000 },
  { linhas: ['日本語で', 'プレイ'], tempo: 1800, classe: 'jp' },
  { linhas: ['Jogue em', 'português'], tempo: 4000 }
];
const linhas = [...document.querySelectorAll('h1 span')];
let aberturaVisivel = true;
new IntersectionObserver(([e]) => { aberturaVisivel = e.isIntersecting; }).observe(document.querySelector('h1'));

async function traduzir() {
  linhas.forEach((l, n) => { l.textContent = frases[0].linhas[n]; });
  await espera(frases[0].tempo);
  for (let i = 1; ; i = (i + 1) % frases.length) {
    while (!aberturaVisivel) await espera(300);
    const { linhas: novas, tempo, classe = '' } = frases[i];
    disquete.classList.add('salvando');
    // Apaga a frase antiga e escreve a nova, letra por letra
    const antigas = linhas.map(l => l.textContent);
    for (let n = Math.max(...antigas.map(t => t.length)) - 1; n >= 0; n--) {
      linhas.forEach((l, x) => { l.textContent = antigas[x].slice(0, n); });
      await espera(22);
    }
    linhas.forEach(l => { l.className = classe; });
    for (let n = 1; n <= Math.max(...novas.map(t => t.length)); n++) {
      linhas.forEach((l, x) => { l.textContent = novas[x].slice(0, n); });
      await espera(classe ? 90 : 45);
    }
    disquete.classList.remove('salvando');
    await espera(tempo);
  }
}

// O disquete acompanha o mouse e, ao rolar a página, entra no leitor
if (!calmo) {
  traduzir();
  let alvo = [6, -26], agora = [6, -26], ligado = false;
  const girar = () => {
    agora = agora.map((v, i) => v + (alvo[i] - v) * .12);
    disquete.style.transform = `rotateX(${agora[0]}deg) rotateY(${agora[1]}deg)`;
    ligado = agora.some((v, i) => Math.abs(alvo[i] - v) > .05);
    if (ligado) requestAnimationFrame(girar);
  };
  const mirar = (x, y) => { alvo = [x, y]; if (!ligado) { ligado = true; requestAnimationFrame(girar); } };
  document.querySelector('.abertura').addEventListener('pointermove', e => {
    if (e.pointerType === 'mouse' && scrollY < 40) mirar((.5 - e.clientY / innerHeight) * 30, (e.clientX / innerWidth - .75) * 60);
  });
  const rolar = () => {
    const y = Math.min(scrollY, innerHeight);
    palco.style.transform = `translateY(${y * .75}px)`;
    if (y > 40) mirar(0, 0); // endireita para caber na fenda
    luz.classList.toggle('acesa', y > innerHeight * .45);
  };
  addEventListener('scroll', rolar, { passive: true });
  rolar();
}
