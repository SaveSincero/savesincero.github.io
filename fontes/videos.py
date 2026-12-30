"""Busca os últimos 4 vídeos longos do canal (Shorts não entram) na lista pública do YouTube e guarda em videos.json.
Se o YouTube não responder, a lista anterior continua valendo. Depois disso, rode gerar.py."""
import json
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

aqui = Path(__file__).parent
site = Path(sys.argv[1]) if len(sys.argv) > 1 else aqui.parent / "site"
# Primeiro a lista só de vídeos longos; se ela falhar, a lista geral do canal, tirando os Shorts
LISTAS = ["https://www.youtube.com/feeds/videos.xml?playlist_id=UULFJD6AdRtjGEhbm-Xb4YEMCg",
          "https://www.youtube.com/feeds/videos.xml?channel_id=UCJD6AdRtjGEhbm-Xb4YEMCg"]
ABA_VIDEOS = "https://www.youtube.com/@SaveSincero/videos"
QUANTOS = 4
N = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}

def baixar(url):
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "pt-BR"})
    return urllib.request.urlopen(pedido, timeout=20).read()

def pela_lista():
    """Lista pública do canal, que vem com o título de cada vídeo."""
    for endereco in LISTAS:
        try:
            entradas = [v for v in ET.fromstring(baixar(endereco)).findall("a:entry", N)
                        if "/shorts/" not in v.find("a:link", N).get("href")]
            entradas.sort(key=lambda v: v.find("a:published", N).text, reverse=True)
            if entradas:
                return [(v.find("yt:videoId", N).text, v.find("a:title", N).text) for v in entradas[:QUANTOS]]
        except Exception as erro:
            print("A lista do YouTube não respondeu:", erro)
    return []

def pela_pagina():
    """Plano B: a aba Vídeos do canal, que só tem vídeo longo, do mais novo para o mais antigo."""
    try:
        pagina = baixar(ABA_VIDEOS).decode("utf-8")
        codigos = list(dict.fromkeys(re.findall(r'"contentId":"([\w-]{11})","contentType":"LOCKUP_CONTENT_TYPE_VIDEO"', pagina)))
        achados = []
        for codigo in codigos[:QUANTOS]:
            ficha = json.loads(baixar(f"https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v={codigo}"))
            if ficha["author_url"].lower().endswith("/@savesincero"):
                achados.append((codigo, ficha["title"]))
        return achados
    except Exception as erro:
        print("A página do canal não respondeu:", erro)
        return []

achados = []
for tentativa in range(3):
    achados = pela_lista() or pela_pagina()
    if achados:
        break
    time.sleep(5)
if not achados:
    print("::warning::O YouTube não respondeu. O site continua com os vídeos anteriores.")
    raise SystemExit(0)

novos = []
for codigo, titulo in achados:
    capa = site / "imagens" / f"yt-{codigo}.jpg"
    for tamanho in ("maxresdefault", "hqdefault"):
        if capa.is_file():
            break
        try:
            capa.write_bytes(baixar(f"https://i.ytimg.com/vi/{codigo}/{tamanho}.jpg"))
        except Exception:
            pass
    if not capa.is_file():
        print("::warning::Faltou a capa de um vídeo. O site continua com os vídeos anteriores.")
        raise SystemExit(0)
    titulo = " ".join(p for p in titulo.split() if not p.startswith("#"))
    novos.append({"titulo": titulo, "link": f"https://www.youtube.com/watch?v={codigo}", "imagem": f"imagens/yt-{codigo}.jpg"})

if novos:
    (aqui / "videos.json").write_text(json.dumps(novos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    usadas = {v["imagem"].split("/")[1] for v in novos}
    for velha in (site / "imagens").glob("yt-*.jpg"):
        if velha.name not in usadas:
            velha.unlink()
    print("Vídeos:", *(v["titulo"] for v in novos), sep="\n- ")
