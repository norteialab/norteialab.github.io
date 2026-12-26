#!/usr/bin/env python3
"""Gera as páginas estáticas dos concursos estaduais com dados do repositório."""

import json
from datetime import datetime
from html import escape
from pathlib import Path
from urllib.parse import urlencode


ROOT = Path(__file__).resolve().parents[1]
SITE = "https://norteialab.github.io"
DATA_ATUALIZACAO = datetime.now().strftime("%d/%m/%Y")
ESTADOS = ("AL", "PR", "BA", "ES", "MG", "RJ", "SP", "SC", "DF", "RS", "CE", "GO", "PA", "PB")
SIMULADOS_KIT = {
    "AL": "3 simulados Cebraspe de 120 itens cada (360 itens)",
    "PR": "3 simulados no padrão IBFC/AOCP de 60 questões cada (180 questões)",
    "BA": "3 simulados no padrão FCC/UNEB de 60 questões cada (180 questões)",
    "ES": "3 simulados IDECAN de 80 questões cada (240 questões)",
}
ENTREGA = "Entrega imediata e garantia de 7 dias via Kiwify"
CHECKOUT_TAF = "https://pay.kiwify.com.br/ytpZkHP"


def carregar(nome):
    return json.loads((ROOT / "dados" / nome).read_text(encoding="utf-8"))


def renderizar_cargo(chave, cargo):
    disciplinas = "\n".join(f"            <li>{escape(nome)}</li>" for nome in cargo["disciplinas"])
    campos = (
        ("vagas", "Vagas e banca"),
        ("escolaridade", "Escolaridade"),
        ("requisitos", "Idade e altura mínima"),
        ("remuneracao", "Remuneração"),
        ("estrutura_prova", "Estrutura da prova"),
        ("etapas", "Demais etapas"),
    )
    detalhes = "\n".join(
        f"            <dt>{rotulo}</dt>\n            <dd>{escape(cargo[campo])}</dd>"
        for campo, rotulo in campos if campo in cargo
    )
    return f"""        <article id="{chave}" class="panel-box">
          <h3>{escape(cargo['nome'])}</h3>
          <dl>
{detalhes}
          </dl>
          <h4>Disciplinas</h4>
          <ul>
{disciplinas}
          </ul>
          <h4>Enxoval do curso de formação</h4>
          <p>{escape(cargo['enxoval_nota_cargo'])} Confirme a lista na nota de matrícula do seu curso.</p>
        </article>"""


def indice_taf(descricao):
    # Remove instruções de preenchimento que só se aplicam ao simulador.
    return escape(descricao.split(" — digite", 1)[0].split(" (digite", 1)[0])


def botao_checkout(url, texto, uf, evento):
    return (
        f'<a class="action" href="{escape(url)}" rel="sponsored" data-event="{evento}" '
        f'data-uf="{uf}" data-destination="kiwify">{escape(texto)}</a>'
    )


def renderizar_oferta(titulo, itens, botao):
    lista = "\n".join(f"            <li>{escape(item)}</li>" for item in itens)
    return f"""          <article class="product panel-box">
            <h3>{escape(titulo)}</h3>
            <ul>
{lista}
            </ul>
            {botao}
          </article>"""


def renderizar_enxoval(catalogo, uf):
    itens = {item["id"]: item for categoria in catalogo["categorias"] for item in categoria["itens"]}
    config = catalogo["afiliados_config"]
    cards = []
    for chave, titulo in (("enx_oculos", "Óculos e touca de natação"), ("enx_engraxe", "Manutenção do coturno"),
                          ("enx_lencol", "Roupa de cama")):
        item = itens[chave]
        busca = item["busca"]
        amazon = item["url_amazon"] or "https://www.amazon.com.br/s?" + urlencode(
            {"k": busca, "tag": config["amazon_tag"]}
        )
        busca_shopee = "https://shopee.com.br/search?" + urlencode({"keyword": busca})
        shopee = item["url_shopee"] or "https://shope.ee/an_redir?" + urlencode(
            {"origin_link": busca_shopee, "affiliate_id": config["shopee_aff_id"], "sub_id": "norteialab"}
        )
        lojas = (
            ("Mercado Livre · vitrine", item["url_ml"], "mercado_livre"),
            ("Amazon" if item["url_amazon"] else "Amazon · busca", amazon, "amazon"),
            ("Shopee" if item["url_shopee"] else "Shopee · busca", shopee, "shopee"),
        )
        links = "\n".join(
            f'              <a class="merchant" href="{escape(url)}" rel="sponsored noopener noreferrer" '
            f'target="_blank" data-event="clique_afiliado" data-uf="{uf}" '
            f'data-destination="{loja}" data-item="{chave}">{nome}</a>'
            for nome, url, loja in lojas
        )
        dicas = "\n".join(f"                <li>{escape(dica)}</li>" for dica in item["o_que_observar"])
        cards.append(f"""          <article class="product panel-box">
            <h3>{titulo}</h3>
            <details>
              <summary>O que observar ao comprar?</summary>
              <ul>
{dicas}
              </ul>
            </details>
            <div class="merchants">
{links}
            </div>
          </article>""")
    return "\n".join(cards)


def renderizar_noticias_curadas(uf, estado, portal, radar_items, curadas=None):
    itens = []
    curadas = curadas or {}
    for classe, noticias in (("radar", curadas.get("estados", {}).get(uf, [])),
                             ("oficial", curadas.get("nacional", []))):
        for n in noticias:
            titulo = escape(n["titulo"])
            if n.get("url"):
                titulo = f'<a href="{escape(n["url"])}" target="_blank" rel="noopener noreferrer">{titulo}</a>'
            itens.append(f'          <li><span class="vivo-tag-{classe}">{escape(n["tag"])}</span> {titulo}</li>')
    # 1. Sempre prioriza a fonte oficial do edital / banca / CBM
    ref_url = portal.get("referencia_url") or ""
    ref_label = portal.get("referencia_label") or f"Portal Oficial {estado['sigla']}"
    if ref_url and "jcconcursos" not in ref_url.lower():
        itens.append(
            f'          <li><span class="vivo-tag-oficial">Fonte Oficial</span> '
            f'<a href="{escape(ref_url)}" target="_blank" rel="noopener noreferrer">{escape(ref_label)}</a></li>'
        )
    # 2. Provas/editais oficiais cadastrados (evitando JC Concursos)
    for prova in portal.get("provas_anteriores", [])[:2]:
        purl = prova.get("url", "")
        if purl and "jcconcursos" not in purl.lower() and purl != ref_url:
            itens.append(
                f'          <li><span class="vivo-tag-oficial">Edital / Banca</span> '
                f'<a href="{escape(purl)}" target="_blank" rel="noopener noreferrer">{escape(prova["titulo"])} ({escape(prova["ano"])})</a></li>'
            )
    # 3. Itens curados do radar (excluindo JC Concursos)
    for r in radar_items:
        if isinstance(r, dict) and r.get("uf") == uf and "jcconcursos" not in (r.get("link", "") + r.get("titulo", "")).lower():
            itens.append(
                f'          <li><span class="vivo-tag-radar">{escape(r.get("categoria", "Radar"))}</span> '
                f'<a href="{escape(r["link"])}" target="_blank" rel="noopener noreferrer">{escape(r["titulo"])}</a></li>'
            )
            if len(itens) >= 5:
                break
    return "\n".join(itens)


def renderizar_pagina(uf, estado, portal, kit, catalogo, radar_items=(), curadas=None, *, incluir_radar=False):
    links_radar = ""
    if incluir_radar:
        links_radar = """
      <a href="../#busca">Radar 27 Estados</a>
      <a href="../bio/">Links do NorteiaLab</a>"""
    sigla = escape(estado["sigla"])
    nome = escape(estado["estado"])
    titulo = f"Concurso {sigla}: Edital, TAF, Simulados e Enxoval | NorteiaLab"
    descricao = (
        f"Prepare-se para o concurso {sigla} em {nome}. Consulte provas e disciplinas de "
        "Praça e Oficial, índices do TAF, enxoval e simulados do NorteiaLab."
    )
    canonical = f"{SITE}/cbm-{uf.lower()}/"
    cargos = "\n".join(renderizar_cargo(cargo, portal["cargos"][cargo]) for cargo in ("praca", "oficial"))
    enxoval = renderizar_enxoval(catalogo, uf)
    nota_enxoval = escape(portal.get("enxoval", ""))
    if nota_enxoval:
        nota_enxoval += " "
    taf = portal["taf"]
    testes = "\n".join(
        f"""          <tr>
            <th scope="row">{escape(teste['nome'])}</th>
            <td>{indice_taf(teste['desc_m'])}</td>
            <td>{indice_taf(teste['desc_f'])}</td>
          </tr>"""
        for teste in taf["testes"]
    )
    referencia = escape(portal["referencia_label"])
    if portal.get("referencia_url"):
        referencia = f'<a href="{escape(portal["referencia_url"])}">{referencia}</a>'
    editais = "\n".join(
        '        <li>' + (f'<a href="{escape(prova["url"])}">{escape(prova["titulo"])}</a>'
                         if prova.get("url") else escape(prova["titulo"])) +
        f' ({escape(prova["ano"])})</li>'
        for prova in portal["provas_anteriores"]
    )
    descricao_alertas = "Receba por e-mail novidades sobre banca, edital, retificações e simulados."
    produto, preco, destino, uf_oferta = "Protocolo TAF", "R$ 19,90", "../protocolo-taf/", "BR"
    if uf in SIMULADOS_KIT:
        produto, preco, destino, uf_oferta = (
            f"Kit CBM-{uf}", kit["preco_kit"], f"../kit-cbm-{uf.lower()}/", uf
        )
        botao_estadual = (
            f'<a class="action" href="../kit-cbm-{uf.lower()}/" data-event="clique_card_kit" '
            f'data-uf="{uf}" data-destination="pagina_venda">'
            f'Ver kit CBM-{uf} · {escape(kit["preco_kit"])}</a>'
        )
        oferta_estadual = renderizar_oferta(
            kit["titulo_kit"],
            (
                SIMULADOS_KIT[uf],
                "Gabarito comentado",
                "Edital verticalizado e mapas mentais ilustrados",
                "Temas e modelos de redação",
                ENTREGA,
            ),
            "\n            ".join((
                botao_estadual,
                botao_checkout(kit["url_kit"], f'Comprar kit · {kit["preco_kit"]}', uf, "clique_checkout_kiwify"),
                botao_checkout(kit["url_redacao"], f'Comprar redação · {kit["preco_redacao"]}', uf, "clique_checkout_kiwify"),
            )),
        )
    else:
        descricao_alertas += f" Avisaremos também quando o Kit PDF do CBM-{uf} for lançado."
        botao_estadual = (
            '<a class="action" href="#estadoOptinForm">Avise-me quando sair o kit do meu estado</a>'
        )
        oferta_estadual = f"""          <article class="product panel-box">
            <h3>Alerta gratuito do CBM-{uf}</h3>
            <p>Cadastre seu e-mail para receber o aviso de lançamento do Kit PDF do CBM-{uf}.</p>
            {botao_estadual}
          </article>"""
    botao_taf = botao_checkout(CHECKOUT_TAF, "Comprar protocolo TAF · R$ 19,90", "BR", "clique_kiwify_taf")
    oferta_taf = renderizar_oferta(
        "Protocolo TAF Nacional",
        (
            "Periodização de treino em 12 semanas",
            "Índices masculinos e femininos por CBM",
            "Treinos de barra, corrida, natação e abdominal",
            "Prevenção de lesões e planilha imprimível",
            ENTREGA,
        ),
        botao_taf,
    )
    link_oferta = (
        f'<a class="oferta-link" href="{destino}" data-event="clique_card_kit" '
        f'data-uf="{uf_oferta}" data-destination="pagina_venda">'
    )

    selo = portal.get("status_curto", estado["status_curto"])
    status = estado["status_curto"]
    data_prova = estado.get("data_prova") or estado.get("prova_data")
    complemento = "" if status.strip().casefold() == selo.strip().casefold() else status
    contagem = ""
    if complemento or data_prova:
        contagem = (
            f'\n          <span class="vivo-contagem" id="vivoContagem" '
            f'data-prova="{escape(data_prova or "")}">{escape(complemento)}</span>'
        )

    return f"""<!doctype html>
<!-- Gerado por scripts/gerar_paginas_estados_seo.py -->
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{titulo}</title>
  <meta name="description" content="{descricao}">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="pt_BR">
  <meta property="og:site_name" content="NorteiaLab">
  <meta property="og:title" content="{titulo}">
  <meta property="og:description" content="{descricao}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{SITE}/img/hero_militar_tatico.jpg">
  <link rel="icon" type="image/jpeg" href="../img/logo_norteialab.jpg">
  <link rel="stylesheet" href="../estilo.css">
  <link rel="stylesheet" href="../monetizacao.css">
  <style>
    .estado-hero h1 {{ max-width: 27ch; }}
    .estado-hero .hero-detail {{ max-width: 60ch; }}
    .estado-hero .action.primary {{ background: var(--amber); border-color: var(--amber); color: var(--bg); }}
    .estado-hero .action.primary:hover {{ background: #ffc363; }}
    .estado-secao + .estado-secao {{ margin-top: 2.25rem; }}
    .estado-secao > :is(p, ul, .estado-cargos, table) {{ margin-block: .8rem; }}
    .estado-cargos {{ display: grid; gap: .8rem; }}
    .estado-cargos dt {{ color: var(--muted); font-size: .9rem; }}
    .estado-cargos dd {{ margin: 0 0 .55rem; }}
    .estado-cargos h4 {{ margin-bottom: .35rem; }}
    .estado-cargos ul {{ margin-top: 0; padding-inline-start: 1.25rem; }}
    .estado-taf {{ width: 100%; table-layout: fixed; border-collapse: collapse; font-size: .9rem; }}
    .estado-taf :is(th, td) {{
      padding: clamp(.35rem, 1.5vw, .8rem);
      border: 1px solid var(--line);
      text-align: left;
      vertical-align: top;
      overflow-wrap: anywhere;
    }}
    .estado-taf thead, .estado-taf tbody tr:nth-child(even) {{ background: var(--panel); }}
    .estado-taf th:first-child {{ width: 30%; }}
    .estado-alertas form {{ display: flex; flex-wrap: wrap; gap: .5rem; scroll-margin-top: 1rem; }}
    .estado-ofertas .kits-grid {{ margin-top: .8rem; }}
    .estado-ofertas ul {{ margin-block: 0 .25rem; padding-inline-start: 1.25rem; font-size: .9rem; }}
    .estado-ofertas li + li {{ margin-top: .2rem; }}
    .estado-alertas input[type=email] {{
      flex: 1 1 16rem;
      min-width: 0;
      min-height: 44px;
      padding: .5rem .75rem;
      font: inherit;
      color: var(--text);
      background: var(--bg);
      border: 1px solid #545e51;
      border-radius: 2px;
    }}
    .estado-alertas [role=status] {{ font-size: .875rem; font-weight: 700; }}
    .estado-alertas [role=status]:empty {{ margin: 0; }}
    .estado-rodape {{ display: flex; flex-wrap: wrap; gap: .5rem 1.25rem; }}
    .vivo-meta {{ display: flex; flex-wrap: wrap; align-items: center; gap: .5rem .85rem; margin-bottom: .65rem; font-size: .85rem; }}
    .vivo-selo {{ display: inline-block; padding: .2rem .65rem; border-radius: 999px; background: #991b1b; color: #fff; font-weight: 800; letter-spacing: .04em; text-transform: uppercase; font-size: .75rem; }}
    .vivo-contagem:empty {{ display: none; }}
    .vivo-contagem {{ display: inline-block; padding: .2rem .65rem; border-radius: 999px; background: rgba(251,191,36,.16); border: 1px solid #fbbf24; color: #fde68a; font-weight: 700; }}
    .vivo-atualizado {{ color: var(--muted); font-size: .82rem; }}
    .vivo-frase {{ margin: .5rem 0 .9rem; font-style: italic; color: #e2e8f0; border-left: 3px solid #fbbf24; padding-left: .75rem; max-width: 58ch; }}
    .humor-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .75rem; margin-top: .85rem; }}
    @media (min-width: 40rem) {{ .humor-grid {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }} }}
    .humor-btn {{ display: flex; flex-direction: column; align-items: center; gap: .45rem; padding: .75rem .5rem; background: var(--panel); border: 2px solid var(--line); border-radius: 10px; color: var(--text); cursor: pointer; font: inherit; font-weight: 700; transition: border-color .15s, transform .15s; }}
    .humor-btn img {{ width: 76px; height: 76px; border-radius: 50%; object-fit: cover; border: 2px solid rgba(251,191,36,.35); }}
    .humor-btn[aria-pressed="true"] {{ border-color: #fbbf24; background: rgba(251,191,36,.1); transform: translateY(-2px); }}
    .humor-missao {{ margin-top: .9rem; padding: 1rem; border-radius: 8px; background: var(--bg); border: 1px solid var(--line); }}
    .humor-missao h3 {{ margin: 0 0 .35rem; color: #fde68a; }}
    .humor-missao p {{ margin: 0 0 .75rem; }}
    .vivo-noticias {{ list-style: none; padding: 0; margin: .75rem 0 0; display: grid; gap: .55rem; }}
    .vivo-noticias li {{ padding: .6rem .75rem; background: var(--panel); border: 1px solid var(--line); border-radius: 6px; font-size: .92rem; }}
    .vivo-tag-oficial, .vivo-tag-radar {{ display: inline-block; font-size: .72rem; font-weight: 800; padding: .12rem .45rem; border-radius: 4px; margin-right: .45rem; text-transform: uppercase; }}
    .vivo-tag-oficial {{ background: #166534; color: #dcfce7; }}
    .vivo-tag-radar {{ background: #92400e; color: #fef3c7; }}
    .bisu-card {{ border-left: 4px solid #fbbf24; }}
    .bisu-head {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: .5rem; margin-bottom: .5rem; }}
    .bisu-cat {{ display: inline-block; font-size: .78rem; font-weight: 800; padding: .15rem .55rem; border-radius: 999px; background: rgba(251,191,36,.15); color: #fde68a; }}
    .oferta-mobile-dupla {{ display: grid; grid-template-columns: 1fr 1fr; gap: .45rem; width: 100%; }}
    .oferta-mobile-dupla .oferta-link {{ justify-content: center; text-align: center; font-size: .82rem; padding: .55rem .4rem; white-space: nowrap; }}
    .oferta-mobile-dupla .oferta-link.taf-sec {{ background: #1e293b; border: 1px solid #fbbf24; color: #fde68a; }}
    @media (min-width: 48rem) {{
      .estado-cargos {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    }}
  </style>
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-L41RQBC4YR"></script>
  <script src="../analytics.js" defer></script>
  <meta name="google-adsense-account" content="ca-pub-6024278761320561">
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6024278761320561" crossorigin="anonymous"></script>
</head>
<body class="estado-com-oferta">
  <header class="site-header">
    <div class="wrap header-content">
      <a class="brand" href="../">Norteia<span>Lab</span></a>
      <a class="header-link" href="../">Radar nacional</a>
    </div>
  </header>
  <main>
    <section class="hero sub-hero estado-hero" aria-labelledby="concurso">
      <div class="wrap hero-content">
        <div class="vivo-meta">
          <span class="vivo-selo">{escape(selo)}</span>{contagem}
          <span class="vivo-atualizado">Atualizado em {DATA_ATUALIZACAO}</span>
        </div>
        <h1 id="concurso">Concurso {sigla} — Edital, Simulados, TAF e Enxoval</h1>
        <p class="hero-detail">{escape(portal.get('resumo', estado['resumo']))}</p>
        <p class="vivo-frase" id="vivoFraseDia">“Constância vence talento quando o talento não treina todo dia.”</p>
        <div class="hero-actions">
          <a class="action primary" href="../cbm/?uf={uf}" data-event="navegacao" data-uf="{uf}" data-destination="portal">Abrir o Portal Interativo Completo</a>
          <a class="action" href="../cbm/?uf={uf}&amp;view=simulado" data-event="clique_simulado_gratis" data-uf="{uf}" data-destination="simulado">Fazer simulado grátis</a>
        </div>
      </div>
    </section>
    <div class="wrap estado-conteudo oferta-area" style="padding-block: 1.55rem 3.5rem">
      <aside class="oferta-lateral" aria-label="Material de preparação">
        {link_oferta}{produto} <span>{escape(preco)}</span></a>
      </aside>
      <section class="estado-secao panel-box" aria-labelledby="humor-titulo">
        <h2 id="humor-titulo">Como você está se sentindo hoje?</h2>
        <p class="muted">Escolha o seu momento e receba uma missão prática sob medida para manter a constância no {sigla}:</p>
        <div class="humor-grid" role="group" aria-label="Escolha seu estado de ânimo">
          <button type="button" class="humor-btn" data-humor="focado" aria-pressed="true">
            <img src="../img/mascotes/mascote_focado.jpg" alt="Mascote NorteiaLab focado" width="76" height="76" loading="lazy">
            <span>Focado</span>
          </button>
          <button type="button" class="humor-btn" data-humor="cansado" aria-pressed="false">
            <img src="../img/mascotes/mascote_cansado.jpg" alt="Mascote NorteiaLab cansado" width="76" height="76" loading="lazy">
            <span>Cansado</span>
          </button>
          <button type="button" class="humor-btn" data-humor="ansioso" aria-pressed="false">
            <img src="../img/mascotes/mascote_ansioso.jpg" alt="Mascote NorteiaLab ansioso" width="76" height="76" loading="lazy">
            <span>Ansioso</span>
          </button>
          <button type="button" class="humor-btn" data-humor="desanimado" aria-pressed="false">
            <img src="../img/mascotes/mascote_desanimado.jpg" alt="Mascote NorteiaLab desanimado" width="76" height="76" loading="lazy">
            <span>Desanimado</span>
          </button>
        </div>
        <div class="humor-missao" id="humorMissao" data-uf="{uf}"></div>
      </section>
      <section class="estado-secao panel-box" aria-labelledby="noticias-titulo">
        <h2 id="noticias-titulo">Últimas notícias curadas e fontes oficiais ({sigla})</h2>
        <p class="muted">Links oficiais de edital, banca e monitoramento diário do radar NorteiaLab:</p>
        <ul class="vivo-noticias">
{renderizar_noticias_curadas(uf, estado, portal, radar_items, curadas)}
        </ul>
      </section>
      <section class="estado-secao panel-box bisu-card" aria-labelledby="bisu-titulo">
        <div class="bisu-head">
          <h2 id="bisu-titulo" style="margin:0;">Bisu do Dia</h2>
          <span class="bisu-cat" id="bisuCat">Português</span>
        </div>
        <p id="bisuTexto" style="margin:.4rem 0 .85rem;">Crase antes de verbo, palavra masculina ou pronome de tratamento (exceto Senhora/Senhorita/Dona) é PROIBIDA.</p>
        <button type="button" class="action" id="btnOutroBisu">Ver outro bisu</button>
      </section>
      <section class="estado-secao panel-box estado-alertas" aria-labelledby="alertas-titulo">
        <h2 id="alertas-titulo">Receba Alertas Grátis do {sigla}</h2>
        <p id="alertas-descricao" class="muted">{descricao_alertas}</p>
        <form id="estadoOptinForm" action="https://formsubmit.co/ajax/contato.norteialab@gmail.com" method="POST" aria-describedby="alertas-descricao">
          <input type="hidden" name="_subject" value="Novo Lead NorteiaLab — Avisos de Edital">
          <input type="hidden" name="_captcha" value="false">
          <input type="hidden" name="uf_cargo" value="{sigla}">
          <input type="hidden" name="origem" value="Pagina SEO {sigla}">
          <input name="email" type="email" autocomplete="email" required aria-label="Seu e-mail" placeholder="Seu e-mail">
          <button type="submit" class="action primary">Quero avisos grátis</button>
        </form>
        <p id="estadoOptinMsg" role="status"></p>
      </section>
      <section class="estado-secao" aria-labelledby="editais">
        <h2 id="editais">Editais e provas de referência</h2>
        <p>{referencia}</p>
        <ul>
{editais}
        </ul>
      </section>
      <section class="estado-secao" aria-labelledby="cargos">
        <h2 id="cargos">Praça e Oficial</h2>
        <p>Escolaridade, provas e disciplinas seguem as edições indicadas nas referências. Confira o edital do cargo antes de se inscrever.</p>
        <nav class="hero-actions" aria-label="Navegar por cargo">
          <a class="action" href="#praca">Praça</a>
          <a class="action" href="#oficial">Oficial</a>
        </nav>
        <div class="estado-cargos">
{cargos}
        </div>
      </section>
      <section class="estado-secao" aria-labelledby="taf">
        <h2 id="taf">Teste de Aptidão Física (TAF)</h2>
        <p>{escape(taf['resumo'])}</p>
        <table class="estado-taf" aria-labelledby="taf">
          <thead>
            <tr>
              <th scope="col">Prova</th>
              <th scope="col">Masculino</th>
              <th scope="col">Feminino</th>
            </tr>
          </thead>
          <tbody>
{testes}
          </tbody>
        </table>
      </section>
      <section class="estado-secao" aria-labelledby="enxoval">
        <h2 id="enxoval">Enxoval do curso de formação</h2>
        <p>{nota_enxoval}Confira a nota de matrícula antes de comprar para confirmar os modelos e as quantidades. Esta seção inclui links de afiliados.</p>
        <div class="product-grid">
{enxoval}
        </div>
        <p><a class="action" href="../cbm/?uf={uf}&amp;view=enxoval">Abrir checklist completo de enxoval</a></p>
      </section>
      <section class="estado-secao estado-ofertas" aria-labelledby="materiais">
        <h2 id="materiais">Materiais de preparação</h2>
        <div class="product-grid kits-grid">
{oferta_estadual}
{oferta_taf}
        </div>
      </section>
      <nav class="hero-actions" aria-label="Comprar materiais ou receber o alerta estadual">
        {botao_estadual}
        {botao_taf}
      </nav>
      <div class="ad-slot" data-ad-slot="estado-{uf.lower()}-fim">
        <ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-6024278761320561" data-ad-slot="1544688244" data-ad-format="auto" data-full-width-responsive="true"></ins>
        <script>(adsbygoogle = window.adsbygoogle || []).push({{}});</script>
      </div>
    </div>
  </main>
  <footer class="site-footer">
    <nav class="wrap estado-rodape" aria-label="Informações legais">{links_radar}
      <a href="../sobre.html">Sobre</a>
      <a href="../politica-de-privacidade.html">Privacidade</a>
      <a href="../termos-de-uso.html">Termos</a>
      <a href="mailto:contato.norteialab@gmail.com">Contato</a>
    </nav>
  </footer>
  <aside class="oferta-mobile" aria-label="Materiais de preparação">
    <div class="oferta-mobile-dupla">
      {f'<a class="oferta-link" href="../kit-cbm-{uf.lower()}/" data-event="clique_card_kit" data-uf="{uf}" data-destination="pagina_venda">Kit {uf} <span>R$ 47</span></a>' if uf in SIMULADOS_KIT else f'<a class="oferta-link" href="../cbm/?uf={uf}&amp;view=simulado" data-event="clique_simulado_gratis" data-uf="{uf}" data-destination="simulado">Simulados <span>Grátis</span></a>'}
      <a class="oferta-link taf-sec" href="../protocolo-taf/" data-event="clique_card_kit" data-uf="BR" data-destination="pagina_venda">TAF <span>R$ 19,90</span></a>
    </div>
  </aside>
  <script src="../avisos-edital.js"></script>
  <script src="../template-vivo.js" defer></script>
  <script>
    configurarAvisosEdital('estadoOptinForm', 'estadoOptinMsg');
  </script>
</body>
</html>
"""


def main():
    portais = carregar("portais_estaduais.json")
    com_radar = carregar("portais_lote4.json")
    com_radar.update(carregar("portais_lote5.json"))
    portais.update(com_radar)
    estados = {estado["uf"]: estado for estado in carregar("cbms_brasil.json")}
    kits = carregar("kiwify_links.json")
    catalogo = json.loads((ROOT / "enxoval_afiliados.json").read_text(encoding="utf-8"))
    radar_path = ROOT / "dados" / "radar_vistos.json"
    radar_raw = json.loads(radar_path.read_text(encoding="utf-8")) if radar_path.exists() else {}
    radar_items = radar_raw.get("itens", []) if isinstance(radar_raw, dict) else (radar_raw if isinstance(radar_raw, list) else [])
    curadas_path = ROOT / "dados" / "noticias_curadas.json"
    curadas = json.loads(curadas_path.read_text(encoding="utf-8")) if curadas_path.exists() else {}
    paginas = {
        ROOT / f"cbm-{uf.lower()}" / "index.html": renderizar_pagina(
            uf, estados[uf], portais[uf], kits.get(uf), catalogo, radar_items, curadas, incluir_radar=uf in com_radar
        )
        for uf in (*ESTADOS, *com_radar)
    }
    for arquivo, conteudo in paginas.items():
        arquivo.parent.mkdir(exist_ok=True)
        arquivo.write_text(conteudo, encoding="utf-8")
        print(arquivo.relative_to(ROOT))


if __name__ == "__main__":
    main()
