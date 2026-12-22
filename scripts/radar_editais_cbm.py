#!/usr/bin/env python3
"""Monitora notícias recentes sobre concursos dos corpos de bombeiros militares."""

import hashlib
import json
import os
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html import escape
from pathlib import Path
from urllib.parse import urlencode, urlsplit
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


def consultar(busca):
    parametros = urlencode({"q": busca, "hl": "pt-BR", "gl": "BR", "ceid": "BR:pt-419"})
    with urlopen(f"https://news.google.com/rss/search?{parametros}", timeout=20) as resposta:
        canal = ElementTree.fromstring(resposta.read()).find("channel")
    if canal is None:
        raise ValueError("Feed RSS sem canal")
    return canal.findall("item")


def buscar_novidades(vistos, estados, agora):
    noticias = []
    feeds_ok = 0
    for busca in BUSCAS:
        try:
            itens = consultar(busca)
        except (OSError, ElementTree.ParseError, ValueError) as erro:
            print(f"Falha no RSS para {busca!r}: {erro}")
            continue
        feeds_ok += 1
        for item in itens:
            fonte = item.findtext("source", "").strip()
            titulo = " ".join(item.findtext("title", "").strip().removesuffix(f" - {fonte}").split())
            texto = normalizar(titulo)
            link = item.findtext("link", "").strip()
            if not re.search(ORGAOS, texto) or not re.search(
                r"\b(?:concursos?|editais|edital|banca|comissao|certame|cfo|cfp)\b", texto
            ):
                continue
            if re.search(r"\b(?:prepare-se com|compre o curso)\b", texto):
                continue
            try:
                url = urlsplit(link)
                if url.scheme != "https" or not url.hostname:
                    continue
                data = parsedate_to_datetime(item.findtext("pubDate", ""))
                if data.tzinfo is None:
                    data = data.replace(tzinfo=timezone.utc)
            except (ValueError, TypeError, OverflowError):
                continue
            if not agora - timedelta(days=14) <= data <= agora:
                continue

            identificador = item.findtext("guid") or link
            titulo_normalizado = " ".join(re.findall(r"\w+", texto))
            chaves = {
                hashlib.sha256(chave.encode("utf-8")).hexdigest()
                for chave in (f"id:{identificador}", f"titulo:{titulo_normalizado}")
            }
            if vistos.isdisjoint(chaves):
                noticias.append((data, identificar_ufs(titulo, estados), categoria(texto), titulo, fonte, link))
            vistos.update(chaves)

    if not feeds_ok:
        raise SystemExit("Nenhum feed pôde ser consultado.")
    return sorted(noticias, reverse=True)


def salvar(caminho, conteudo):
    temporario = caminho.with_suffix(".tmp")
    temporario.write_text(conteudo, encoding="utf-8")
    temporario.replace(caminho)


def salvar_resumo(noticias, agora):
    linhas = [
        "# Radar de editais CBM",
        "",
        f"Último lote de novidades em {agora:%d/%m/%Y às %H:%M UTC}.",
        "",
    ]
    for data, uf, classe, titulo, fonte, link in noticias:
        texto = re.sub(r"([\\`*_~\[\]])", r"\\\1", escape(titulo))
        linhas.append(f"- **{uf} · {classe}** — {texto} ({escape(fonte) or 'Google News'}, {data:%d/%m/%Y}). [Ler notícia](<{link}>)")
    if not noticias:
        linhas.append("Nenhuma novidade recente encontrada.")
    salvar(RESUMO, "\n".join(linhas) + "\n")


def avisar_telegram(noticias, token, chat_id):
    cabecalho = "🚒 Radar de editais CBM\n\n"
    mensagem = cabecalho
    lotes = []
    for data, uf, classe, titulo, fonte, link in noticias:
        linha = f"{uf} · {classe}\n{titulo}\n{data:%d/%m/%Y} · {fonte or 'Google News'}\n{link}\n\n"
        if len((mensagem + linha).encode("utf-16-le")) > 7600 and mensagem != cabecalho:
            lotes.append(mensagem)
            mensagem = cabecalho
        mensagem += linha
    lotes.append(mensagem)

    for lote in lotes:
        corpo = json.dumps({"chat_id": chat_id, "text": lote.strip(), "link_preview_options": {"is_disabled": True}})
        pedido = Request(
            f"https://api.telegram.org/bot{token}/sendMessage",
            data=corpo.encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(pedido, timeout=15) as resposta:
            if not json.load(resposta).get("ok"):
                raise ValueError("Telegram não confirmou o envio")


def main():
    agora = datetime.now(timezone.utc)
    estados = {
        registro["uf"]: normalizar(registro["estado"])
        for registro in json.loads((DADOS / "cbms_brasil.json").read_text(encoding="utf-8"))
    }
    vistos = set(json.loads(VISTOS.read_text(encoding="utf-8"))) if VISTOS.exists() else set()
    noticias = buscar_novidades(vistos, estados, agora)
    if noticias or not RESUMO.exists():
        salvar_resumo(noticias, agora)
    if noticias or not VISTOS.exists():
        salvar(VISTOS, json.dumps(sorted(vistos), indent=2) + "\n")
    print(f"{len(noticias)} novidade(s) no radar.")

    token, chat_id = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if noticias and token and chat_id:
        try:
            avisar_telegram(noticias, token, chat_id)
        except (OSError, ValueError):
            print("::warning::Falha ao enviar um ou mais alertas ao Telegram.")


if __name__ == "__main__":
    main()
