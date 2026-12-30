"""Busca os últimos 4 vídeos longos do canal (Shorts não entram) na lista pública do YouTube e guarda em videos.json.
Se o YouTube não responder, a lista anterior continua valendo. Depois disso, rode gerar.py."""
import json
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
QUANTOS = 4
N = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}

def baixar(url):
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(pedido, timeout=20).read()

for tentativa in range(4):
    try:
        entradas = ET.fromstring(baixar(LISTAS[tentativa % 2])).findall("a:entry", N)
        break
    except Exception as erro:
        print("O YouTube não respondeu:", erro)
        time.sleep(5)
else:
    raise SystemExit(0)  # fica com a lista anterior

entradas = [v for v in entradas if "/shorts/" not in v.find("a:link", N).get("href")]
entradas.sort(key=lambda v: v.find("a:published", N).text, reverse=True)
novos = []
for v in entradas[:QUANTOS]:
    codigo = v.find("yt:videoId", N).text
    capa = site / "imagens" / f"yt-{codigo}.jpg"
    for tamanho in ("maxresdefault", "hqdefault"):
        if capa.is_file():
            break
        try:
            capa.write_bytes(baixar(f"https://i.ytimg.com/vi/{codigo}/{tamanho}.jpg"))
        except Exception:
            pass
    titulo = " ".join(p for p in v.find("a:title", N).text.split() if not p.startswith("#"))
    novos.append({"titulo": titulo, "link": v.find("a:link", N).get("href"), "imagem": f"imagens/yt-{codigo}.jpg"})

if novos:
    (aqui / "videos.json").write_text(json.dumps(novos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    usadas = {v["imagem"].split("/")[1] for v in novos}
    for velha in (site / "imagens").glob("yt-*.jpg"):
        if velha.name not in usadas:
            velha.unlink()
    print("Vídeos:", *(v["titulo"] for v in novos), sep="\n- ")
