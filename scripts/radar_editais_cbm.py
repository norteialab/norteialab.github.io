#!/usr/bin/env python3
"""Monitora notícias recentes sobre concursos dos corpos de bombeiros militares."""

import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html import escape
from pathlib import Path
from urllib.parse import unquote, urlencode, urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree

DADOS = Path(__file__).resolve().parents[1] / "dados"
VISTOS = DADOS / "radar_vistos.json"
RESUMO = DADOS / "radar_novidades.md"
BUSCAS = (
    "concurso bombeiros edital OR comissao OR banca",
    "CBM Cebraspe OR FGV OR IBFC OR Vunesp OR IDECAN OR AOCP OR FCC",
    "corpo de bombeiros militar concurso autorizado",
)
ORGAOS = r"\b(?:cbm[a-z]{0,4}|bombeir\w*)\b"
BANCAS = r"\b(?:cebraspe|fgv|ibfc|vunesp|idecan|aocp|fcc)\b"
CATEGORIAS = (
    ("Edital Publicado", r"\bedital\s+(?:ja\s+)?(?:publicado|divulgado|saiu|na praca)\b|"
     r"\b(?:publica\w*|divulga\w*|saiu|lanca)\s+(?:(?:o|novo)\s+){0,2}edital\b"),
    ("Banca Definida", r"\bbanca\s+(?:organizadora\s+)?(?:ja\s+)?(?:definida|contratada|escolhida|confirmada)\b|"
     r"\b(?:define|contrata|escolhe|confirma)\s+(?:a\s+)?banca\b|"
     rf"{BANCAS}\s+(?:e\s+a\s+banca|(?:e\s+)?contratad[oa])\b|"
     rf"\b(?:contrato com|confirma banca|define banca|contrata)\s+(?:o\s+|a\s+)?{BANCAS}"),
    ("Comissão", r"\bcomissao(?:\s+(?:organizadora|do soldado(?:\s+\d{4})?))?\s+"
     r"(?:e\s+)?(?:formada|constituida|designada|definida|instituida|oficializada)\b|"
     r"\b(?:forma|formada|constitui|designa|institui)\s+(?:a\s+)?comissao\b"),
    ("Autorizado", r"\b(?:autorizad[oa]s?|autoriza|autorizacao)\b"),
)
EXPECTATIVA = r"\b(?:pode|deve|aguarda|sem|preve|previst[oa]|ainda nao|nao)\b"


def normalizar(texto):
    return "".join(
        letra for letra in unicodedata.normalize("NFKD", texto.casefold())
        if not unicodedata.combining(letra)
    )


def identificar_ufs(titulo, estados):
    texto = normalizar(titulo)
    ufs = []
    for uf, estado in estados.items():
        sigla = rf"(?i:\bcbm[\s/-]*(?:e)?{uf}\b|\bbombeir[oa]s?(?:\s+militar(?:es)?)?[\s/-]+{uf}\b)"
        # Preserva o acento de Pará para distinguir o estado da preposição.
        mencao = re.search(r"\bpará\b", titulo, re.IGNORECASE) if uf == "PA" else re.search(
            rf"\b{re.escape(estado)}\b", texto
        )
        if re.search(rf"\b{uf}\b|{sigla}", titulo) or mencao:
            ufs.append(uf)
    return ", ".join(ufs) or "UF não identificada"


def categoria(texto):
    for nome, padrao in CATEGORIAS:
        for trecho in re.split(r"[;:!?]|\bmas\b", texto):
            for ocorrencia in re.finditer(padrao, trecho):
                anterior = trecho[:ocorrencia.start()].split()[-4:]
                posterior = trecho[ocorrencia.end():].split()[:2]
                if not re.search(EXPECTATIVA, " ".join(anterior + posterior)):
                    return nome
    return "Notícia"


SENSOR = "[SENSOR INTERNO — buscar fonte oficial antes de publicar]"
PORTAIS = {
    "Estratégia Concursos": "https://www.estrategiaconcursos.com.br/blog/feed/",
    "Gran Cursos": "https://blog.grancursosonline.com.br/feed/",
}
IMPRENSA = {"g1.globo.com", "agenciabrasil.ebc.com.br", "cnnbrasil.com.br",
            "folha.uol.com.br", "estadao.com.br", "metropoles.com"}
CONFIG = Path.home() / ".config/agy-telegram"
DESTINO = "gdrive_norteialab:NorteiaLab/relatorios/radar_diario.md"
BRASILIA = timezone(timedelta(hours=-3))


def consultar(nome, url):
    pedido = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; NorteiaLab/1.0)"})
    with urlopen(pedido, timeout=90 if nome == "Querido Diário" else 30) as resposta:
        if nome == "Querido Diário":
            itens = []
            for ato in json.load(resposta)["gazettes"]:
                if not isinstance(ato, dict):
                    continue
                partes = ato.get("excerpts") or []
                # Um diário contém vários atos. Exigir os dois termos no mesmo trecho.
                for parte in partes:
                    trecho = " ".join(re.sub("<[^>]*>", "", str(parte)).split())
                    texto = normalizar(trecho)
                    if "corpo de bombeiros militar" in texto and re.search(r"\b(?:edital|concurso)\b", texto):
                        break
                else:
                    continue
                titulo = f"{ato.get('territory_name', '')} {ato.get('state_code', '')} — {trecho}"
                link = ato.get("url") or ato.get("txt_url")
                itens.append((titulo, link, ato.get("date"), nome, link, link))
            return itens
        canal = ElementTree.fromstring(resposta.read()).find("channel")
    if canal is None:
        raise ValueError("RSS sem canal")
    itens = []
    for item in canal.findall("item"):
        fonte = item.findtext("source", "").strip() or nome
        origem = item.find("source")
        titulo = " ".join(item.findtext("title", "").removesuffix(f" - {fonte}").split())
        link = item.findtext("link", "").strip()
        itens.append((titulo, link, item.findtext("pubDate"), fonte,
                      origem.get("url", "") if origem is not None else "", item.findtext("guid") or link))
    return itens


def fontes(agora):
    for busca in BUSCAS:
        parametros = urlencode({"q": busca + " when:7d", "hl": "pt-BR", "gl": "BR", "ceid": "BR:pt-419"})
        yield "Google News", f"https://news.google.com/rss/search?{parametros}"
    hoje = agora.astimezone(BRASILIA).date()
    parametros = urlencode({
        "querystring": '"Corpo de Bombeiros Militar" +(edital | concurso)',
        "published_since": hoje - timedelta(days=7), "published_until": hoje,
        "size": 100, "excerpt_size": 240, "number_of_excerpts": 5, "sort_by": "descending_date",
    })
    yield "Querido Diário", f"https://queridodiario.ok.org.br/api/gazettes?{parametros}"
    yield from PORTAIS.items()


def recente(valor, diario, agora):
    if not isinstance(valor, str):
        return None
    try:
        data = datetime.fromisoformat(valor) if diario else parsedate_to_datetime(valor)
        if data.tzinfo is None:
            if not diario:
                return None
            data = data.replace(tzinfo=BRASILIA)
        data = data.astimezone(timezone.utc)
        if agora - timedelta(days=7) <= data <= agora:
            return data
    except (ValueError, TypeError, OverflowError, IndexError):
        pass
    return None


def ano_antigo(titulo, link, ano):
    anos = {int(a) for a in re.findall(r"(?<!\d)(?:19|20)\d{2}(?!\d)", titulo + " " + unquote(link))}
    return bool(anos) and max(anos) < ano


def confiavel(host):
    return host and (host.endswith((".gov.br", ".mil.br", ".leg.br", ".jus.br"))
                     or any(host == d or host.endswith("." + d) for d in IMPRENSA))


def buscar_novidades(vistos, estados, agora):
    noticias = []
    recentes = []
    lote = set()
    sucesso = 0
    with ThreadPoolExecutor(max_workers=6) as pool:
        consultas = [(nome, pool.submit(consultar, nome, url)) for nome, url in fontes(agora)]
        for nome, tarefa in consultas:
            try:
                itens = tarefa.result()
            except (OSError, HTTPException, ElementTree.ParseError, ValueError, KeyError, TypeError) as erro:
                print(f"{nome} indisponível ({type(erro).__name__})")
                continue
            sucesso += 1
            antes = len(noticias)
            diario = nome == "Querido Diário"
            for titulo, link, valor, fonte, origem, identificador in itens:
                data = recente(valor, diario, agora)
                if not data or not isinstance(link, str) or re.search(r"[\s<>]", link):
                    continue
                try:
                    url = urlsplit(link)
                    host = urlsplit(origem).hostname if url.hostname == "news.google.com" else url.hostname
                    if url.scheme != "https" or not url.hostname:
                        continue
                except ValueError:
                    continue
                if ano_antigo(titulo, link, agora.astimezone(BRASILIA).year):
                    continue
                texto = normalizar(titulo)
                if not re.search(ORGAOS, texto) or not re.search(
                    r"\b(?:concursos?|editais|edital|banca|comissao|certame|cfo|cfp)\b", texto
                ):
                    continue
                if re.search(r"\b(?:prepare-se com|compre o curso|bombeiro civil|bombeiros civis)\b", texto):
                    continue
                interno = nome in PORTAIS or not (diario or confiavel(host))
                if re.search(r"concurso|estrategia|gran cursos|qconcursos", normalizar(fonte)):
                    interno = True
                chave = " ".join(re.findall(r"\w+", texto))
                chaves = {hashlib.sha256(s.encode()).hexdigest()
                          for s in (f"id:{identificador}", f"titulo:{chave}")}
                if lote.isdisjoint(chaves):
                    noticia = (data, identificar_ufs(titulo, estados), categoria(texto),
                               titulo[:300], fonte, "" if interno else link)
                    recentes.append(noticia)
                    if vistos.isdisjoint(chaves):
                        noticias.append(noticia)
                lote.update(chaves)
                vistos.update(chaves)
            print(f"{nome}: {len(itens)} itens, {len(noticias) - antes} novidades")
    if not sucesso:
        raise SystemExit("Nenhuma fonte disponível.")
    return sorted(recentes, reverse=True), sorted(noticias, reverse=True)


def salvar(caminho, conteudo):
    temporario = caminho.with_suffix(".tmp")
    temporario.write_text(conteudo, encoding="utf-8")
    temporario.replace(caminho)


def limpar(texto):
    texto = re.sub(r"(?i)\b(?:https?://|www\.)\S+|\b[\w.-]+\.(?:br|com|net|org)\b\S*", "", texto)
    return " ".join(texto.split())


def markdown(texto):
    return re.sub(r"([\\`*_~\[\]])", r"\\\1", escape(limpar(texto)))


def salvar_resumo(noticias, agora):
    linhas = ["# Radar de editais CBM", "", f"Consulta em {agora:%d/%m/%Y às %H:%M UTC}."]
    for interno, secao in enumerate(("Fontes Oficiais / Imprensa", "Alertas de Concorrentes para Pauta")):
        linhas.extend(["", f"## {secao}", ""])
        grupo = [n for n in noticias if bool(n[-1]) != interno]
        for data, uf, classe, titulo, fonte, link in grupo:
            aviso = SENSOR + " " if interno else ""
            nome_fonte = "Fonte em verificação" if interno else "Google News"
            leitura = f" [Ler notícia](<{link}>)" if link else ""
            linhas.append(f"- {aviso}**{uf} · {classe}** — {markdown(titulo)} "
                          f"({markdown(fonte) or nome_fonte}, {data:%d/%m/%Y}).{leitura}")
        if not grupo:
            linhas.append("Nenhum item nesta consulta.")
    salvar(RESUMO, "\n".join(linhas) + "\n")


def copiar_drive():
    try:
        remotes = subprocess.check_output(["rclone", "listremotes"], text=True,
                                          stderr=subprocess.DEVNULL, timeout=10)
        if "gdrive_norteialab:" in remotes.splitlines():
            subprocess.run(["rclone", "copyto", str(RESUMO), DESTINO], check=True,
                           capture_output=True, timeout=45)
            print("Resumo copiado para o Drive.")
    except (OSError, subprocess.SubprocessError):
        pass


def avisar_telegram(noticias):
    env = CONFIG / ".env"
    if not noticias or not env.is_file():
        return
    try:
        valores = {}
        for linha in env.read_text().splitlines():
            chave, _, valor = linha.strip().removeprefix("export ").partition("=")
            valores[chave.strip()] = valor.strip().strip("'\"")
        token = valores["TELEGRAM_BOT_TOKEN"]
        chat = (CONFIG / "radar_chat_id").read_text().strip()
        linhas = [f"🚒 Radar CBM · {len(noticias)} novidade(s)"]
        destaques = [n for n in noticias if n[2] in ("Edital Publicado", "Banca Definida")]
        for _, uf, classe, titulo, _, link in sorted(noticias, key=lambda n: n not in destaques)[:5]:
            aviso = "" if link else SENSOR + " "
            linhas.append(f"{aviso}{uf} · {classe} — {limpar(titulo)[:110]}")
        if destaques:
            linhas.append("Confirme o edital ou a banca na fonte oficial e atualize o status da UF no Hub.")
        corpo = json.dumps({"chat_id": chat, "text": "\n".join(linhas),
                            "link_preview_options": {"is_disabled": True}})
        pedido = Request(f"https://api.telegram.org/bot{token}/sendMessage",
                         data=corpo.encode(), headers={"Content-Type": "application/json"})
        with urlopen(pedido, timeout=15) as resposta:
            if not json.load(resposta).get("ok"):
                raise ValueError
        print("Telegram confirmou o envio.")
    except (OSError, HTTPException, KeyError, ValueError):
        print("Falha no envio pelo Telegram.")


def main():
    agora = datetime.now(timezone.utc)
    estados = {r["uf"]: normalizar(r["estado"])
               for r in json.loads((DADOS / "cbms_brasil.json").read_text(encoding="utf-8"))}
    vistos = set(json.loads(VISTOS.read_text(encoding="utf-8"))) if VISTOS.exists() else set()
    recentes, noticias = buscar_novidades(vistos, estados, agora)
    salvar_resumo(recentes, agora)
    print(f"{len(recentes)} notícias nos últimos sete dias.")
    salvar(VISTOS, json.dumps(sorted(vistos), indent=2) + "\n")
    print(f"{len(noticias)} novidade(s) no radar.")
    avisar_telegram(noticias)
    copiar_drive()


if __name__ == "__main__":
    main()
