#!/usr/bin/env python3
"""Vigia de concursos sem IA. Cada página ganha sua própria linha de base."""
import argparse
import json
import re
import signal
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Semaphore
from urllib.error import HTTPError
from urllib.parse import urldefrag, urljoin, urlsplit
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup

DADOS = Path(__file__).resolve().parents[1] / "dados"
ESTADO = DADOS / "vigia_bancas_estado.json"
CONFIG = Path.home() / ".config/agy-telegram"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"
VAGAS = Semaphore(4)

# Complementos para UFs com apenas arquivos estáticos ou sem fonte cadastrada.
PORTAIS = {
    "AC": "https://cbmac.ac.gov.br",
    "AL": "https://www.bombeiros.al.gov.br/paginas/view/55/concursos",
    "AM": "https://www.cbm.am.gov.br/cbmam/paginas/concurso",
    "AP": "https://bombeiros.portal.ap.gov.br",
    "BA": "https://www.ba.gov.br/bombeiros/editais",
    "CE": "https://www.bombeiros.ce.gov.br",
    "DF": "https://www.cbm.df.gov.br/lai/concursos/",
    "ES": "https://cb.es.gov.br",
    "GO": "https://www.bombeiros.go.gov.br/concursos/",
    "MA": "https://cbm.ssp.ma.gov.br",
    "MG": "https://www.bombeiros.mg.gov.br/concursos",
    "MS": "https://www.bombeiros.ms.gov.br",
    "MT": "https://www.bombeiros.mt.gov.br/concursos-e-seletivos",
    "PA": "https://www.bombeiros.pa.gov.br",
    "PB": "https://bombeiros.pb.gov.br/concursos/concursos-publicos/",
    "PE": "https://www.bombeiros.pe.gov.br",
    "PI": "https://www.cbm.pi.gov.br",
    "PR": "https://www.bombeiros.pr.gov.br/Pagina/Concursos",
    "RJ": "https://www.cbmerj.rj.gov.br/cursos-e-concursos/",
    "RN": "https://www.cbm.rn.gov.br/documentos/Concursos/",
    "RO": "https://www.cbm.ro.gov.br",
    "RR": "https://cbm.rr.gov.br",
    "RS": "https://www.bombeiros.rs.gov.br",
    "SC": "https://www.cbm.sc.gov.br/index.php/cidadao/concursos",
    "SE": "https://cbm.se.gov.br/concursos/",
    "SP": "https://www.corpodebombeiros.sp.gov.br",
    "TO": "https://www.to.gov.br/bombeiros/concursos/61jbov8mig9y",
}
BANCAS = {
    "Cebraspe": "https://www.cebraspe.org.br/concursos/CBM_AL_26",
    "AOCP": "https://institutoaocp.org.br/concursos/status/em-andamento",
    "Vunesp": "https://www.vunesp.com.br/PMES2603",
    "FGV": "https://conhecimento.fgv.br/concursos",
    "IDECAN": "https://concurso.idecan.org.br/editais",
    "IBFC": "https://concursos.ibfc.org.br/index/1",
    "IDIB": "https://concurso.idib.org.br/",
    "FCC": "https://www.concursosfcc.com.br",
}
MILITAR = re.compile(r"\b(?:bombeiros?|cbm\w*|pmesp|pm sp|policia militar (?:do estado de )?(?:sao paulo|sp))\b")
DOCUMENTO = re.compile(r"\b(?:edital|editais|retific\w+|comunicados?|convocac\w+|gabaritos?|resultados?)\b")
CONTEXTO = re.compile(r"\b(?:concurso|cfo|cfp|cfsd|soldado|cadete|aspirante|oficiais|prova|candidatos?|taf)\b")


def normalizar(texto):
    texto = re.sub(r"\bn\.?\s*[º°]", "no ", texto, flags=re.I)
    ascii_text = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " ".join(re.findall("[a-z0-9]+", ascii_text.lower()))


def urls(valor):
    if isinstance(valor, dict):
        for item in valor.values():
            yield from urls(item)
    elif isinstance(valor, list):
        for item in valor:
            yield from urls(item)
    elif isinstance(valor, str) and valor.startswith(("https://", "http://")):
        yield urldefrag(valor).url


def fontes():
    paginas = {url: nome for nome, url in {**PORTAIS, **BANCAS}.items()}
    paginas["https://www.concursos.policiamilitar.sp.gov.br/"] = "SP"
    for arquivo in ("concursos.json", "documentos_cbm.json"):
        for uf, registro in json.loads((DADOS / arquivo).read_text()).items():
            for url in urls(registro):
                partes = urlsplit(url)
                # Arquivos de prova/diário são imutáveis. Usar o índice do concurso.
                if partes.hostname == "cdn.cebraspe.org.br":
                    concurso = re.match(r"/concursos/(CBM\w+_26\w*)/", partes.path, re.I)
                    if not concurso:
                        continue
                    url = "https://www.cebraspe.org.br/concursos/" + concurso[1]
                elif re.search(r"\.pdf$|/download/|/documents/", partes.path, re.I):
                    if partes.hostname not in {"concursos.policiamilitar.sp.gov.br", "nucepe.uespi.br", "www.sds.pe.gov.br"}:
                        continue
                    url = "https://" + partes.hostname
                paginas.setdefault(url.rstrip("/"), uf)
    return paginas


def renderizar(url):
    from playwright.sync_api import sync_playwright

    with VAGAS, sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, timeout=5000)
        try:
            page = browser.new_page(user_agent=UA, locale="pt-BR")
            page.route("**/*", lambda r: r.abort() if r.request.resource_type in
                       {"image", "media", "font", "stylesheet"} else r.continue_())
            resposta = page.goto(url, wait_until="domcontentloaded", timeout=8500)
            if not resposta or not resposta.ok:
                raise ValueError(f"HTTP {resposta.status if resposta else '?'}")
            page.wait_for_selector("a[href]", state="attached", timeout=4000)
            page.wait_for_timeout(1500)
            return page.url, BeautifulSoup(page.content(), "html.parser")
        finally:
            browser.close()


def carregar(url):
    try:
        with urlopen(Request(url, headers={"User-Agent": UA}), timeout=5) as r:
            html = r.read(3_000_000)
            if html.startswith(b"%PDF"):
                raise ValueError("PDF")
            soup = BeautifulSoup(html, "html.parser", from_encoding=r.headers.get_content_charset())
            if soup.select_one("a[href]") or (soup.body and soup.body.get_text(strip=True)
                                              and not soup.select_one("#root, #app, app-root")):
                return r.url, soup
    except HTTPError as e:
        if e.code != 403:
            raise
    return renderizar(url)


def consultar(item):
    url, nome = item
    try:
        base, soup = carregar(url)
        links = soup.select("a[href]")
        if not links or re.search("request rejected|access denied|just a moment", str(soup.title), re.I):
            raise ValueError("sem links ou acesso bloqueado")
        geral = (nome in BANCAS and nome not in ("Cebraspe", "Vunesp")) or urlsplit(url).hostname in {
            "nucepe.uespi.br", "www.sds.pe.gov.br"}
        docs, detalhes = {}, {}
        for a in links:
            href = a["href"].strip()
            if not href or href.startswith("#"):
                continue
            destino = urljoin(base, href)
            if urlsplit(destino).scheme not in ("http", "https"):
                continue
            titulo = " ".join((a.get_text(" ", strip=True) or a.get("title") or
                               a.get("aria-label") or "").split())
            chave = normalizar(titulo)
            militar = MILITAR.search(chave)
            documento = DOCUMENTO.search(chave)
            if geral and not militar:
                continue
            if geral and militar and not urlsplit(destino).path.lower().endswith(".pdf") and urlsplit(destino).hostname == urlsplit(base).hostname:
                detalhes[destino] = nome + " militar"
            if not documento and not (militar and CONTEXTO.search(chave) and re.search(r"\b20\d{2}\b", chave)):
                continue
            if not re.search(r"\d", chave) and (len(chave) < 12 or chave in {"editais e documentos", "editais e comunicados"}):
                continue
            if re.search(r"\b(solenidade|licitacao|pregao|leilao|colegio|credenciamento)\b", chave):
                continue
            if not geral and len(nome) == 2 and not urlsplit(url).path.strip("/") and not (
                    CONTEXTO.search(chave) or militar or "edital" in chave):
                continue
            docs.setdefault(chave, [titulo, destino])
        return docs, detalhes, None
    except Exception as e:
        erro = str(e).splitlines()[0][:110] if str(e) else type(e).__name__
        return {}, {}, erro


def enviar(pendentes):
    valores = {}
    for linha in (CONFIG / ".env").read_text().splitlines():
        chave, _, valor = linha.strip().removeprefix("export ").partition("=")
        valores[chave.strip()] = valor.strip().strip("'\"")
    token = valores["TELEGRAM_BOT_TOKEN"]
    chat = (CONFIG / "radar_chat_id").read_text().strip()
    texto = "🚒 Concursos militares"
    lote = []
    for chave, (nome, titulo, link) in sorted(pendentes.items()):
        linha = f"\n\n{nome} · {titulo[:220]}\n{link[:1000]}"
        if len(texto + linha) > 3600:
            break
        texto += linha
        lote.append(chave)
    corpo = {"chat_id": chat, "text": texto, "disable_web_page_preview": True}
    req = Request(f"https://api.telegram.org/bot{token}/sendMessage",
                  data=json.dumps(corpo).encode(), headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=6) as r:
        if not json.load(r).get("ok"):
            raise ValueError("Telegram")
    for chave in lote:
        del pendentes[chave]


def salvar(estado):
    tmp = ESTADO.with_suffix(".tmp")
    tmp.write_text(json.dumps(estado, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    tmp.replace(ESTADO)


def executar(telegram):
    inicial = not ESTADO.exists()
    estado = json.loads(ESTADO.read_text()) if not inicial else {}
    paginas = estado.setdefault("paginas", {})
    fila = estado.setdefault("pendentes", {})
    erros = estado["erros"] = {}
    alvos = fontes()
    vistos = {k for docs in paginas.values() for k in docs}
    novos = {}
    with ThreadPoolExecutor(max_workers=16) as pool:
        for nivel in range(2):
            seguintes = {}
            for (url, nome), (docs, detalhes, erro) in zip(alvos.items(), pool.map(consultar, alvos.items())):
                if erro:
                    erros[url] = erro
                    print(nome, url, erro)
                    continue
                seguintes.update(detalhes)
                if url in paginas:
                    for chave, dados in docs.items():
                        if chave not in vistos:
                            novos.setdefault(chave, [nome, *dados])
                paginas.setdefault(url, {}).update(docs)
            alvos = seguintes
    if telegram:
        fila.update(novos)
    salvar(estado)
    print("Bootstrap" if inicial else "Vigia", len(paginas), "páginas com histórico,",
          len(erros), "falhas,", len(novos), "novidades", flush=True)
    while telegram and fila:
        try:
            enviar(fila)
        except Exception as e:
            print("Telegram pendente:", type(e).__name__)
            return 1
        salvar(estado)
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--telegram", action="store_true")
    signal.alarm(87)
    raise SystemExit(executar(parser.parse_args().telegram))
