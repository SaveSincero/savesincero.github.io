"""Monta as páginas do site a partir das fichas (jogos.json) e dos modelos.
Jogo novo: copie uma ficha no jogos.json, troque os dados (a "data" é o dia do lançamento) e rode este arquivo.
Cada ficha vira uma página própria. O Início mostra os 3 mais novos e traducoes.html mostra todos."""
import json
import sys
from html import escape as e
from pathlib import Path
import assuntos

aqui = Path(__file__).parent
site = Path(sys.argv[2]) if len(sys.argv) > 2 else aqui.parent / "site"
fichas = Path(sys.argv[1]) if len(sys.argv) > 1 else aqui / "jogos.json"
jogos = sorted(json.loads(fichas.read_text(encoding="utf-8")), key=lambda j: j["data"], reverse=True)
prontos = {j["link"]: j for j in jogos}

# O que o traducoes.py achou no GitHub: a versão mais nova de cada jogo, e jogos que ainda não têm ficha
achadas = aqui / "traducoes.json"
for t in json.loads(achadas.read_text(encoding="utf-8")) if achadas.is_file() else []:
    if t["link"] in prontos:
        prontos[t["link"]].update(versao=t["versao"], versao_data=t["versao_data"])
    else:
        jogos.append({**t, "logo": "", "fotos": [[t["arte"], "Banner"]], "sem_ficha": True})
jogos.sort(key=lambda j: j["data"], reverse=True)

textos = assuntos.ler_todos(aqui / "assuntos", site)

def conferir(imagem):
    if not (site / imagem).is_file():
        raise SystemExit(f"Falta a imagem: site/{imagem}")
    return e(imagem)

def cartao(j):
    endereco = j["link"] if j.get("sem_ficha") else j["pagina"] + ".html"  # sem ficha, vai direto ao GitHub
    logo = f'<img class="logo-jogo" src="{conferir(j["logo"])}" alt="">' if j["logo"] else ""
    return f'''          <li>
            <a href="{e(endereco)}">
              <div class="mini" aria-hidden="true">
                <span class="trilho"></span><span class="metal"></span>
                <span class="arte"><img src="{conferir(j["arte"])}" alt="">{logo}</span>
              </div>
              <h3>{e(j["nome"])}</h3>
              <p class="onde">{e(j["onde"])}</p>
              <p>{e(j["resumo"])}</p>
              <span class="ir">Ver a tradução</span>
            </a>
          </li>'''

# No Início cada jogo ocupa uma faixa, com o disquete e o gameplay traduzido (ou uma foto, se não houver vídeo)
def destaque(j):
    foto, texto = j["fotos"][0]
    imagem = f'<img class="foto" src="{conferir(j.get("foto_inicio", foto))}" loading="lazy" alt="{e(j["nome"])} em português: {e(texto.lower())}">'
    if t := j.get("gameplay"):
        imagem = f'<video class="foto" src="{conferir(t["video"])}" poster="{conferir(t["capa"])}" width="1280" height="720" muted loop playsinline preload="none" aria-label="{e(j["nome"])} em português"></video>'
    return cartao(j).replace("            </a>", f"              {imagem}\n            </a>")

def video(v):
    return f'''          <a href="{e(v["link"])}">
            <div><img src="{conferir(v["imagem"])}" width="1280" height="720" loading="lazy" alt=""></div>
            <h3>{e(v["titulo"])}</h3>
          </a>'''

def ler(nome):
    return (aqui / nome).read_text(encoding="utf-8")

NO_INICIO = 3      # quantos jogos aparecem no Início
BUSCA_A_PARTIR = 9 # a busca só aparece quando a lista fica grande

ENDERECO = "https://savesincero.github.io/"
feitas = []

def montar(modelo, saida, titulo, descricao, imagem, **trocas):
    pagina = ler(modelo)
    trocas = {
        "CABECA": ler("cabeca.html"), "TOPO": ler("topo.html"), "RODAPE": ler("rodape.html"),
        "INICIO": "" if saida == "index.html" else "index.html", "CREDITO": "",
        # O item Assuntos só entra no menu quando existe algum
        "MENU_ASSUNTOS": '<a href="assuntos.html">Assuntos</a>' if textos else "",
        "TITULO": e(titulo), "DESCRICAO": e(descricao), "IMAGEM": ENDERECO + conferir(imagem),
        "ENDERECO": ENDERECO + ("" if saida == "index.html" else saida), **trocas}
    for nome, valor in trocas.items():
        pagina = pagina.replace("{{" + nome + "}}", valor)
    if "{{" in pagina:
        raise SystemExit(f"Sobrou um campo sem preencher em {modelo}")
    (site / saida).write_text(pagina, encoding="utf-8", newline="\n")
    if saida != "404.html":
        feitas.append(ENDERECO + ("" if saida == "index.html" else saida))

def itens(lista):
    return "".join(f"<li>{e(i)}</li>" for i in lista)

# Os passos aceitam <b> e <a>, por isso não passam pelo e()
def versao(v, sozinha):
    titulo = "" if sozinha else f'<h3>{e(v["nome"])}</h3>'
    dica = f'<p class="aviso">{e(v["dica"])}</p>' if v.get("dica") else ""
    return f'''          <div>{titulo}
            <p><b>Você precisa de:</b> {e(v["precisa"])}</p>
            <p><b>Arquivo certo:</b> o que {e(v["arquivo"])}.</p>
            <ol>{"".join(f"<li><span>{p}</span></li>" for p in v["passos"])}</ol>{dica}
          </div>'''

# Vídeos de um jogo traduzido, que passam um depois do outro (o tela.js faz a troca)
def tela(trechos):
    return "\n".join(
        f'''          <video src="{conferir(t["video"])}" poster="{conferir(t["capa"])}" width="1280" height="720" muted playsinline preload="none" aria-label="{e(j["nome"])} em português"{' class="no-ar"' if n == 0 else ""}></video>'''
        for n, (j, t) in enumerate(trechos))

def creditos(trechos):
    linhas = dict.fromkeys(f'<p>Vídeo de {e(j["nome"])}: {t["credito"]}.</p>' for j, t in trechos if t["credito"])
    return "".join(linhas)

def versao_atual(j):
    if not j.get("versao"):
        return ""
    ano, mes, dia = map(int, j["versao_data"].split("-"))
    return f'<p class="aviso">Versão {e(j["versao"].lstrip("v"))}, de {dia} de {assuntos.MESES[mes - 1]} de {ano}.</p>'

def pagina_do_jogo(j):
    # Primeiro o gameplay, depois a cena legendada
    trechos = [(j, j[k]) for k in ("gameplay", "mostra") if j.get(k)]
    mostra = f'''
    <!-- O jogo rodando em português -->
    <div class="tela">
{tela(trechos)}
    </div>''' if trechos else ""
    logo = f'<img class="logo-jogo" src="{conferir(j["logo"])}" alt="">' if j["logo"] else ""
    fotos = "\n".join(
        f'      <figure><img src="{conferir(f)}" loading="lazy" alt="{e(j["nome"])} em português: {e(t.lower())}"><figcaption>{e(t)}</figcaption></figure>'
        for f, t in j["fotos"])
    v = j.get("video")
    bloco = f'''
    <section class="videos">
      <div class="miolo">
        <h2>A história do jogo</h2>
        <div class="grade um">
{video(v)}
        </div>
      </div>
    </section>''' if v else ""
    montar("modelo-jogo.html", j["pagina"] + ".html",
        f'{j["nome"]} em português | Save Sincero',
        f'Tradução de {j["nome"]} para português do Brasil. {j["onde"]}. {j["resumo"]}',
        v["imagem"] if v else j["arte"],
        NOME=e(j["nome"]), ONDE=e(j["onde"]), RESUMO=e(j["resumo"]), LINK=e(j["link"]),
        ARTE=f'<img src="{conferir(j["arte"])}" alt="">{logo}', FOTOS=fotos,
        EM_PORTUGUES=itens(j["em_portugues"]), EM_INGLES=itens(j["em_ingles"]),
        VERSOES="\n".join(versao(x, len(j["versoes"]) == 1) for x in j["versoes"]), VIDEO=bloco,
        MOSTRA=mostra, CREDITO=creditos(trechos), VERSAO=versao_atual(j))

novos = jogos[:NO_INICIO]

# MOSTRA: o gameplay de cada jogo, na ordem em que as traduções saíram
trechos = [(j, j["gameplay"]) for j in reversed(jogos) if j.get("gameplay")][-NO_INICIO:]

videos = json.loads((aqui / "videos.json").read_text(encoding="utf-8"))
busca = '      <input class="busca" type="search" placeholder="Procurar jogo ou console" aria-label="Procurar jogo ou console">'
CAPA = "imagens/compartilhar.jpg"

montar("modelo-inicio.html", "index.html", "Save Sincero | Jogos traduzidos para português",
    "Traduções de jogos para português do Brasil, feitas pelo canal Save Sincero. Baixe, veja como instalar e conheça a história de cada jogo.", CAPA,
    JOGOS="\n".join(map(destaque, novos)), VIDEOS="\n".join(map(video, videos)),
    MOSTRA=tela(trechos), CREDITO=creditos(trechos))
montar("modelo-traducoes.html", "traducoes.html", "Todas as traduções | Save Sincero",
    "Lista de jogos traduzidos para português do Brasil pelo canal Save Sincero.", CAPA,
    JOGOS="\n".join(map(cartao, jogos)), BUSCA=busca if len(jogos) >= BUSCA_A_PARTIR else "")
for j in jogos:
    if not j.get("sem_ficha"):
        pagina_do_jogo(j)

# ASSUNTOS: some com as páginas de textos que foram apagados e monta as que existem
for velha in [*site.glob("assunto-*.html"), site / "assuntos.html"]:
    velha.unlink(missing_ok=True)
if textos:
    montar("modelo-assuntos.html", "assuntos.html", "Assuntos | Save Sincero", "Textos do canal Save Sincero sobre jogos e traduções.", CAPA,
        ASSUNTOS="\n".join(map(assuntos.cartao, textos)))
for a in textos:
    montar("modelo-assunto.html", a["pagina"], a["titulo"].replace("{", "(").replace("}", ")") + " | Save Sincero",
        a["resumo"].replace("{", "(").replace("}", ")"), a["imagem"] or CAPA,
        DATA=a["data"], NOME=assuntos.seguro(a["titulo"]), CORPO=a["corpo"],
        FOTO=f'      <img src="{a["imagem"]}" alt="">' if a["imagem"] else "",
        VIDEO=f'      <p><a class="baixar" href="{e(a["video"])}">Ver o vídeo</a></p>' if a["video"] else "")

montar("modelo-404.html", "404.html", "Página não encontrada | Save Sincero", "Essa página não existe.", CAPA)

# Mapa do site, para o Google achar as páginas
(site / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc></url>\n" for u in feitas) + "</urlset>\n", encoding="utf-8", newline="\n")
(site / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {ENDERECO}sitemap.xml\n", encoding="utf-8", newline="\n")
print(f"Pronto: {len(jogos)} jogos, {len(feitas)} páginas.")
