"""Transforma os textos de fontes/assuntos em páginas. Quem chama é o gerar.py.
Cada arquivo .txt é um assunto. O jeito de escrever está em fontes/assuntos/_modelo.txt.
Arquivo que começa com _ é rascunho e não aparece. Um arquivo com erro é pulado e não derruba o site."""
import re
import unicodedata
from datetime import date
from html import escape

MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()

def seguro(texto):  # as chaves são usadas pelos modelos, então viram código
    return escape(texto).replace("{", "&#123;").replace("}", "&#125;")

def enfeites(texto):
    texto = seguro(texto)
    texto = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", texto)
    return re.sub(r"\[([^\]]+)\]\((https://[^\s)]+)\)", r'<a href="\2">\1</a>', texto)

def corpo(texto):
    partes = []
    for bloco in re.split(r"\n\s*\n", texto.strip()):
        linhas = [l.strip() for l in bloco.splitlines() if l.strip()]
        while linhas:
            if linhas[0].startswith("## "):
                partes.append(f"<h2>{enfeites(linhas.pop(0)[3:])}</h2>")
            elif linhas[0].startswith("- "):
                itens = []
                while linhas and linhas[0].startswith("- "):
                    itens.append(f"<li>{enfeites(linhas.pop(0)[2:])}</li>")
                partes.append("<ul>" + "".join(itens) + "</ul>")
            else:
                paragrafo = []
                while linhas and not linhas[0].startswith(("- ", "## ")):
                    paragrafo.append(enfeites(linhas.pop(0)))
                partes.append("<p>" + "<br>".join(paragrafo) + "</p>")
    return "\n      ".join(partes)

def simples(texto):
    return unicodedata.normalize("NFD", texto).encode("ascii", "ignore").decode().lower().strip()

def ler_um(arquivo, site):
    nome = re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)-(.+)", arquivo.stem)
    if not nome:
        raise ValueError("o nome precisa ser como 2027-01-15-meu-assunto.txt")
    dia = date(*map(int, nome.groups()[:3]))
    endereco = re.sub(r"[^a-z0-9]+", "-", simples(nome[4])).strip("-")
    if not endereco:
        raise ValueError("falta o nome do assunto depois da data")
    topo, _, texto = arquivo.read_text(encoding="utf-8-sig").replace("\r\n", "\n").strip().partition("\n\n")
    campos = {simples(k): v.strip() for k, _, v in (l.partition(":") for l in topo.splitlines())}
    if not campos.get("titulo") or not texto.strip():
        raise ValueError("faltou o Título, ou a linha em branco antes do texto")
    imagem, video = campos.get("imagem", ""), campos.get("video", "")
    if imagem and not re.fullmatch(r"[\w.-]+", imagem) or imagem and not (site / "imagens" / imagem).is_file():
        raise ValueError(f"não achei a imagem {imagem} em site/imagens")
    if video and not video.startswith("https://"):
        raise ValueError("o link do vídeo precisa começar com https://")
    return {"dia": dia, "data": f"{dia.day} de {MESES[dia.month - 1]} de {dia.year}", "pagina": f"assunto-{endereco}.html",
            "titulo": campos["titulo"], "resumo": campos.get("resumo", ""), "imagem": f"imagens/{imagem}" if imagem else "",
            "video": video, "corpo": corpo(texto)}

def ler_todos(pasta, site):
    lista = {}
    for arquivo in sorted(pasta.glob("*.txt")):
        if arquivo.name.startswith("_"):
            continue
        try:
            a = ler_um(arquivo, site)
            if a["pagina"] in lista:
                raise ValueError("já existe outro assunto com esse nome")
            lista[a["pagina"]] = a
        except (ValueError, UnicodeError) as erro:
            print(f"::warning::Assunto pulado: {arquivo.name}: {erro}")
    return sorted(lista.values(), key=lambda a: a["dia"], reverse=True)

def cartao(a):
    imagem = f'<div><img src="{a["imagem"]}" loading="lazy" alt=""></div>' if a["imagem"] else ""
    return f'''        <a href="{a["pagina"]}">{imagem}
          <h2>{seguro(a["titulo"])}</h2>
          <p class="onde">{a["data"]}</p>
          <p>{seguro(a["resumo"])}</p>
        </a>'''
