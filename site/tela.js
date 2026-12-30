// Vídeos do jogo em português (Início e páginas dos jogos). Ao acabar um, o próximo aparece por cima.
const semMovimento = matchMedia('(prefers-reduced-motion: reduce)').matches;
const cenas = [...document.querySelectorAll('.tela video')];
let vez = 0, naTela = false;

function tocar() {
  if (naTela && !semMovimento) cenas[vez].play().catch(() => {});
  else cenas[vez].pause();
}
cenas.forEach((v, i) => {
  const proximo = (i + 1) % cenas.length;
  v.addEventListener('playing', () => { cenas[proximo].preload = 'auto'; }); // já deixa o próximo pronto
  v.addEventListener('ended', () => {
    vez = proximo;
    cenas[vez].currentTime = 0;
    cenas.forEach((t, n) => t.classList.toggle('no-ar', n === vez));
    tocar();
  });
});
if (semMovimento) cenas.forEach(v => { v.controls = true; }); // com animações desligadas, a pessoa dá o play
if (cenas.length) new IntersectionObserver(([e]) => { naTela = e.isIntersecting; tocar(); }, { threshold: .3 }).observe(document.querySelector('.tela'));

// Vídeos das faixas de cada jogo no Início: cada um roda enquanto está na tela
const faixas = new IntersectionObserver(vistos => vistos.forEach(({ target, isIntersecting }) => {
  if (isIntersecting && !semMovimento) target.play().catch(() => {});
  else target.pause();
}), { threshold: .3 });
document.querySelectorAll('.destaques video').forEach(v => faixas.observe(v));
