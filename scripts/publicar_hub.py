#!/usr/bin/env python3
"""Publica os campos gerais das UFs. Datas específicas ficam em praca/oficial."""
import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
DADOS = ROOT / "dados"
UFS = set("AC AL AM AP BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO".split())
BASE = "https://norteialab.com.br/guias/"
CONTADORES = {
    ROOT / "guias/index.html": re.compile(r"(?<=· )\d+(?= guias\b)"),
    ROOT / "bio/index.html": re.compile(r"\d+(?= Guias Gratuitos)"),
}


def ler(path):
    return json.loads(path.read_text(encoding="utf-8"))


def concursos():
    dados = ler(DADOS / "concursos.json")
    if set(dados) != UFS or any(r["uf"] != uf for uf, r in dados.items()):
        raise ValueError("Base de UFs inconsistente")
    return dados


def guias():
    return {p.name for p in (ROOT / "guias").glob("*.html") if p.is_file()}


def urls(xml):
    return [(el.text or "").strip() for el in ET.fromstring(xml).iterfind(".//{*}loc")]


def noticia(evento):
    item = {"tag": evento["tag"], "titulo": evento["resumo"]}
    if evento.get("url"):
        item["url"] = evento["url"]
    return item


def planejar():
    base = concursos()
    portal = DADOS / "cbms_brasil.json"
    noticias = DADOS / "noticias_curadas.json"
    cbms, feed = ler(portal), ler(noticias)
    if len(cbms) != len(UFS) or {c["uf"] for c in cbms} != UFS:
        raise ValueError("UF ausente ou duplicada no portal")
    for c in cbms:
        r = base[c["uf"]]
        c.update(status_curto=r["status_geral"], grupo=r["grupo"],
                 banca=r["banca"], vagas=r["vagas"], data_prova=r["prova_em"])
    for uf, r in base.items():
        eventos = [r["ultimo_evento"], *r.get("outros_eventos", [])]
        itens = [noticia(e) for e in eventos if e]
        if itens:
            feed["estados"][uf] = itens
        else:
            feed["estados"].pop(uf, None)

    for path, data in [(portal, cbms), (noticias, feed)]:
        if data != ler(path):
            yield path, json.dumps(data, ensure_ascii=False, indent=2) + "\n"

    nomes = guias()
    if "index.html" not in nomes:
        raise ValueError("Índice de guias ausente")
    for path, pattern in CONTADORES.items():
        html = path.read_text(encoding="utf-8")
        novo, total = pattern.subn(str(len(nomes) - 1), html)
        if total != 1:
            raise ValueError(f"Contador ausente ou ambíguo em {path.parent.name}")
        if novo != html:
            yield path, novo

    path = ROOT / "sitemap.xml"
    xml = path.read_text(encoding="utf-8")
    faltam = sorted({BASE + nome for nome in nomes} - set(urls(xml)))
    if faltam:
        bloco = "".join(f"  <url><loc>{escape(url)}</loc></url>\n" for url in faltam)
        novo = xml.replace("</urlset>", bloco + "</urlset>")
        if set(faltam) - set(urls(novo)):
            raise ValueError("Formato de sitemap inesperado")
        yield path, novo


def main():
    parser = argparse.ArgumentParser()
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--apply", action="store_true")
    modo.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    mudancas = list(planejar())
    for path, conteudo in mudancas:
        print(path.relative_to(ROOT))
        if args.apply:
            path.write_text(conteudo, encoding="utf-8")
    print("Aplicação" if args.apply else "Simulação", len(mudancas), "arquivo(s)")


if __name__ == "__main__":
    main()
