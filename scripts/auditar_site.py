#!/usr/bin/env python3
"""Auditoria local. Somente --telegram com pendências acessa a rede."""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path
import urllib.request
from urllib.parse import unquote, urljoin, urlsplit
from datetime import date
from html.parser import HTMLParser

from publicar_hub import BASE, CONTADORES, DADOS, ROOT, concursos, guias, ler, urls


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ignorar = False
        self.destinos = set()
        self.links = []
        self.afiliados = False
        self.texto = []
        self.link = None
        self.inicios = []

    def handle_starttag(self, tag, attrs):
        dados = dict(attrs)
        if dados.get("id"):
            self.destinos.add(dados["id"])
        if tag in ("script", "style", "template"):
            self.ignorar = True
        if tag == "a":
            if dados.get("name"):
                self.destinos.add(dados["name"])
            self.link = dados.get("href") or ""
            self.links.append(self.link)
            if ("sponsored" in dados.get("rel", "").split()
                    and urlsplit(self.link).hostname != "pay.kiwify.com.br"):
                self.afiliados = True
            self.rotulo = []

    def handle_data(self, data):
        if not self.ignorar:
            self.texto.append(data)
        if self.link is not None:
            self.rotulo.append(data)

    def handle_endtag(self, tag):
        if tag in ("script", "style", "template"):
            self.ignorar = False
        if tag == "a" and self.link is not None:
            if "".join(self.rotulo).strip().casefold().startswith("início"):
                self.inicios.append(self.link)
            self.link = None


def ids(obj):
    if isinstance(obj, dict):
        if "id" in obj:
            yield obj["id"]
        for v in obj.values():
            yield from ids(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from ids(v)


def publicos():
    arquivos = subprocess.check_output(
        ["git", "ls-files", "-z"], cwd=ROOT, stderr=subprocess.DEVNULL)
    for nome in os.fsdecode(arquivos).split("\0"):
        path = ROOT / nome
        if path.suffix.lower() in (".html", ".xml") or path.name == "robots.txt":
            if b"norteialab.github.io" in path.read_bytes().lower():
                return False
    return True


def enxoval():
    catalogo = set(ids(ler(ROOT / "enxoval_afiliados.json")))
    obrigatorios = ler(DADOS / "enxoval_obrigatorio.json")
    return all(set(itens) <= catalogo for uf, cargos in obrigatorios.items()
               if not uf.startswith("_") for itens in cargos.values())


def pagina(nome):
    p = Pagina()
    p.feed((ROOT / "guias" / nome).read_text(encoding="utf-8"))
    p.close()
    texto = " ".join(" ".join(p.texto).split())
    return (set(p.inicios) == {"./"} and
            (not p.afiliados or re.search(r"comissão por compras|compras qualificadas", texto, re.I)))


def ancoras():
    arquivos = subprocess.check_output(["git", "ls-files", "-z", "*.html"], cwd=ROOT)
    paginas = {}
    for nome in os.fsdecode(arquivos).split("\0"):
        if nome:
            pagina = Pagina()
            pagina.feed((ROOT / nome).read_text(encoding="utf-8"))
            pagina.close()
            paginas["/" + nome] = pagina
    for origem, pagina in paginas.items():
        for link in pagina.links:
            if "#" not in link:
                continue
            url = urlsplit(urljoin(urljoin(BASE, origem), link))
            if not url.fragment or url.hostname != urlsplit(BASE).hostname:
                continue
            destino = unquote(url.path) + ("index.html" if url.path.endswith("/") else "")
            if destino not in paginas or unquote(url.fragment) not in paginas[destino].destinos:
                return False
    return True


def sitemap(nomes):
    links = urls((ROOT / "sitemap.xml").read_text(encoding="utf-8"))
    return sorted(u for u in links if u.startswith(BASE) and u.endswith(".html")) == sorted(
        BASE + nome for nome in nomes)


def prazos(hoje):
    avisos = []
    for uf, r in concursos().items():
        for cargo, info in [("", r), (" praça", r.get("praca", {})),
                            (" oficial", r.get("oficial", {}))]:
            for campo, tipo in [("inscricoes_ate", "inscrição"), ("prova_em", "prova")]:
                if info.get(campo) is None:
                    continue
                dia = date.fromisoformat(info[campo])
                dias = (dia - hoje).days
                if dias <= 7:
                    situacao = "vencida" if dias < 0 else f"em {dias} dia(s)"
                    avisos.append(f"{uf}{cargo} · {tipo} {dia:%d/%m/%Y} ({situacao})")
    return sorted(avisos)


def telegram(resumo):
    pasta = Path.home() / ".config/agy-telegram"
    linhas = (pasta / ".env").read_text().splitlines()
    valores = dict(linha.strip().removeprefix("export ").split("=", 1)
                   for linha in linhas if "=" in linha and not linha.lstrip().startswith("#"))
    token = valores["TELEGRAM_BOT_TOKEN"].strip().strip("\"'")
    chat = (pasta / "radar_chat_id").read_text().strip()
    corpo = json.dumps({"chat_id": chat, "text": resumo[:4000]}).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage",
                                 corpo, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as resposta:
        return json.load(resposta)["ok"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--telegram", action="store_true")
    args = parser.parse_args()
    falhas = []

    def verificar(rotulo, func, *params):
        try:
            if func(*params):
                return
        except (OSError, ValueError, LookupError, TypeError, AttributeError,
                SyntaxError, subprocess.SubprocessError):
            pass
        falhas.append(rotulo)

    arquivos = sorted(DADOS.glob("*.json")) + [ROOT / "enxoval_afiliados.json"]
    for i, path in enumerate(arquivos, 1):
        verificar(f"JSON nº {i}", lambda: ler(path) is not None)
    verificar("Domínio antigo ou erro na leitura do Git", publicos)
    verificar("Âncoras internas", ancoras)
    verificar("IDs do enxoval", enxoval)
    nomes = guias()
    total = len(nomes - {"index.html"})
    for i, nome in enumerate(sorted(nomes), 1):
        verificar(f"Guia nº {i} (Início ou aviso de afiliado)", pagina, nome)
    for path, pattern in CONTADORES.items():
        verificar(f"Contagem em {path.parent.name}",
                  lambda: pattern.findall(path.read_text(encoding="utf-8")) == [str(total)])
    verificar("Sitemap ou índice", lambda: "index.html" in nomes and sitemap(nomes))
    hoje = date.today()
    try:
        avisos = prazos(hoje)
    except (ValueError, LookupError, TypeError, OSError, AttributeError):
        falhas.append("Base de concursos ou datas inválidas")
        avisos = []
    resumo = "\n".join([f"NorteiaLab {hoje:%d/%m/%Y} · {len(arquivos)} JSONs · {total} guias",
                        f"{len(falhas)} falhas · Alertas de prazo: {len(avisos)}", *falhas, *avisos])
    print(resumo)
    if args.telegram and (falhas or avisos):
        try:
            if telegram(resumo):
                return int(bool(falhas))
        except Exception:
            # Exceções HTTP podem conter credenciais. Nunca registrar a resposta.
            pass
        print("Falha no envio ao Telegram")
        return 1
    return int(bool(falhas))


if __name__ == "__main__":
    raise SystemExit(main())
