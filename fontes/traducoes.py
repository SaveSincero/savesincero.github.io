"""Procura traduções no GitHub do canal e guarda em traducoes.json. Depois disso, rode gerar.py.
Vale todo repositório público com nome terminado em -traducao-ptbr e com pelo menos uma versão lançada.
Se o jogo já tem ficha no jogos.json, daqui saem só o número e o dia da versão. Se não tem, o site monta
um disquete simples com o nome, o texto e o banner do repositório, até a ficha completa ficar pronta."""
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

aqui = Path(__file__).parent
site = Path(sys.argv[1]) if len(sys.argv) > 1 else aqui.parent / "site"
API = "https://api.github.com/"
CONSOLES = {"ps1": "PS1", "ps2": "PS2", "ps3": "PS3", "psp": "PSP", "ps-vita": "PS Vita", "n64": "Nintendo 64", "snes": "Super Nintendo",
            "gamecube": "GameCube", "wii": "Wii", "gba": "Game Boy Advance", "nds": "Nintendo DS", "3ds": "Nintendo 3DS", "xbox": "Xbox",
            "dreamcast": "Dreamcast", "switch": "Switch", "pc": "PC"}

def baixar(url):
    cabecalho = {"User-Agent": "site-do-canal"}
    if url.startswith(API) and os.environ.get("GITHUB_TOKEN"):
        cabecalho["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    return urllib.request.urlopen(urllib.request.Request(url, headers=cabecalho), timeout=20).read()

def ler(caminho):
    return json.loads(baixar(API + caminho))

def ficha(r):
    lancadas = [v for v in ler(f"repos/{r['full_name']}/releases?per_page=100") if not v["draft"]]
    if not lancadas:
        return None
    lancadas.sort(key=lambda v: v["published_at"])
    f = {"link": r["html_url"], "data": lancadas[0]["published_at"][:10],
         "versao": lancadas[-1]["tag_name"], "versao_data": lancadas[-1]["published_at"][:10]}
    leiame = baixar(f"https://raw.githubusercontent.com/{r['full_name']}/{r['default_branch']}/README.md").decode("utf-8")
    titulo = re.search(r"^# (.+)$", leiame, re.M)
    f["nome"] = re.split(r"\s+[—–-]\s+", titulo[1])[0].strip() if titulo else r["name"].removesuffix(FIM).replace("-", " ").title()
    f["onde"] = " e ".join(CONSOLES[t] for t in r["topics"] if t in CONSOLES) or "Tradução em português"
    f["resumo"] = r["description"] or "Tradução para português do Brasil."
    f["arte"] = "imagens/fundo-jogos.jpg"
    if f["link"] not in COM_FICHA:
        for final in ("jpg", "png"):
            try:
                capa = f"imagens/gh-{r['name']}.{final}"
                (site / capa).write_bytes(baixar(f"https://raw.githubusercontent.com/{r['full_name']}/{r['default_branch']}/docs/imagens/banner.{final}"))
                f["arte"] = capa
                break
            except Exception:
                pass
    return f

FIM = "-traducao-ptbr"
COM_FICHA = {j["link"] for j in json.loads((aqui / "jogos.json").read_text(encoding="utf-8"))}
try:
    todas = [ficha(r) for r in ler("orgs/SaveSincero/repos?type=public&per_page=100") if r["name"].endswith(FIM)]
except Exception as erro:
    print("::warning::O GitHub não respondeu. O site continua com as traduções anteriores:", erro)
    raise SystemExit(0)
todas = sorted(filter(None, todas), key=lambda f: f["data"], reverse=True)
(aqui / "traducoes.json").write_text(json.dumps(todas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
usadas = {f["arte"] for f in todas}
for velha in (site / "imagens").glob("gh-*"):
    if f"imagens/{velha.name}" not in usadas:
        velha.unlink()
print("Traduções:", *(f"{f['nome']} {f['versao']} ({f['versao_data']})" for f in todas), sep="\n- ")
