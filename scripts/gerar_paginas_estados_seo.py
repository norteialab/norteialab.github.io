#!/usr/bin/env python3
"""Gera as páginas estáticas dos concursos estaduais com dados do repositório."""

import json
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SITE = "https://norteialab.github.io"
ESTADOS = ("AL", "PR", "BA", "ES", "MG", "RJ", "SP", "SC", "DF")


def carregar(nome):
    return json.loads((ROOT / "dados" / nome).read_text(encoding="utf-8"))


def renderizar_cargo(cargo):
    disciplinas = "\n".join(f"            <li>{escape(nome)}</li>" for nome in cargo["disciplinas"])
    return f"""        <article class="panel-box">
          <h3>{escape(cargo['nome'])}</h3>
          <dl>
            <dt>Escolaridade</dt>
            <dd>{escape(cargo['escolaridade'])}</dd>
            <dt>Remuneração</dt>
            <dd>{escape(cargo['remuneracao'])}</dd>
            <dt>Estrutura da prova</dt>
            <dd>{escape(cargo['estrutura_prova'])}</dd>
          </dl>
          <h4>Disciplinas</h4>
          <ul>
{disciplinas}
          </ul>
          <h4>Enxoval do curso de formação</h4>
          <p>{escape(cargo['enxoval_nota_cargo'])}</p>
        </article>"""


def indice_taf(descricao):
    # Remove instruções de preenchimento que só se aplicam ao simulador.
    return escape(descricao.split(" — digite", 1)[0].split(" (digite", 1)[0])


def renderizar_pagina(uf, estado, portal, kit):
    sigla = escape(estado["sigla"])
    nome = escape(estado["estado"])
    titulo = f"Concurso {sigla} 2027: Edital, TAF, Simulados e Enxoval | NorteiaLab"
    descricao = (
        f"Prepare-se para o concurso {sigla} em {nome}. Consulte provas e disciplinas de "
        "Praça e Oficial, índices do TAF, enxoval e simulados do NorteiaLab."
    )
    canonical = f"{SITE}/cbm-{uf.lower()}/"
    cargos = "\n".join(renderizar_cargo(portal["cargos"][cargo]) for cargo in ("praca", "oficial"))
    taf = portal["taf"]
    testes = "\n".join(
        f"""          <tr>
            <th scope="row">{escape(teste['nome'])}</th>
            <td>{indice_taf(teste['desc_m'])}</td>
            <td>{indice_taf(teste['desc_f'])}</td>
          </tr>"""
        for teste in taf["testes"]
    )
    editais = "\n".join(
        f'        <li><a href="{escape(prova["url"])}">{escape(prova["titulo"])}</a>'
        f' ({escape(prova["ano"])})</li>'
        for prova in portal["provas_anteriores"]
    )
    botao_kit = ""
    if kit and kit.get("url_kit"):
        botao_kit = (
            f'        <a class="action" href="{escape(kit["url_kit"])}" rel="sponsored">'
            f'Kit PDF · {escape(kit["titulo_kit"])} · {escape(kit["preco_kit"])}</a>\n'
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
    .estado-alertas form {{ display: flex; flex-wrap: wrap; gap: .5rem; }}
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
    @media (min-width: 48rem) {{
      .estado-cargos {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    }}
  </style>
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-L41RQBC4YR"></script>
  <script src="../analytics.js" defer></script>
  <meta name="google-adsense-account" content="ca-pub-6024278761320561">
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6024278761320561" crossorigin="anonymous"></script>
</head>
<body>
  <header class="site-header">
    <div class="wrap header-content">
      <a class="brand" href="../">Norteia<span>Lab</span></a>
      <a class="header-link" href="../">Radar nacional</a>
    </div>
  </header>
  <main>
    <section class="hero sub-hero estado-hero" aria-labelledby="concurso">
      <div class="wrap hero-content">
        <p class="edition">{nome} · {escape(estado['status_curto'])}</p>
        <h1 id="concurso">Concurso {sigla} 2027 — Edital, Simulados, TAF e Enxoval</h1>
        <p class="hero-detail">{escape(estado['resumo'])}</p>
        <div class="hero-actions">
          <a class="action primary" href="../cbm/?uf={uf}" data-event="navegacao" data-uf="{uf}" data-destination="portal">Abrir o Portal Interativo Completo</a>
        </div>
      </div>
    </section>
    <div class="wrap" style="padding-block: 1.55rem 3.5rem">
      <section class="estado-secao panel-box estado-alertas" aria-labelledby="alertas-titulo">
        <h2 id="alertas-titulo">Receba Alertas Grátis do {sigla}</h2>
        <p id="alertas-descricao" class="muted">Receba por e-mail novidades sobre banca, edital, retificações e simulados.</p>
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
        <p><a href="{escape(portal['referencia_url'])}">{escape(portal['referencia_label'])}</a></p>
        <ul>
{editais}
        </ul>
      </section>
      <section class="estado-secao" aria-labelledby="cargos">
        <h2 id="cargos">Praça e Oficial</h2>
        <p>Os dados abaixo seguem as referências do portal estadual. Confira o edital do cargo para a edição em que pretende concorrer.</p>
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
      <section class="estado-secao" aria-labelledby="materiais">
        <h2 id="materiais">Materiais de preparação</h2>
        <div class="hero-actions">
{botao_kit}        <a class="action" href="https://pay.kiwify.com.br/ytpZkHP" rel="sponsored">Protocolo TAF</a>
        </div>
      </section>
    </div>
  </main>
  <footer class="site-footer">
    <nav class="wrap estado-rodape" aria-label="Informações legais">
      <a href="../sobre.html">Sobre</a>
      <a href="../politica-de-privacidade.html">Privacidade</a>
      <a href="../termos-de-uso.html">Termos</a>
      <a href="mailto:contato.norteialab@gmail.com">Contato</a>
    </nav>
  </footer>
  <script src="../avisos-edital.js"></script>
  <script>
    configurarAvisosEdital('estadoOptinForm', 'estadoOptinMsg');
  </script>
</body>
</html>
"""


def main():
    portais = carregar("portais_estaduais.json")
    estados = {estado["uf"]: estado for estado in carregar("cbms_brasil.json")}
    kits = carregar("kiwify_links.json")
    paginas = {
        ROOT / f"cbm-{uf.lower()}" / "index.html": renderizar_pagina(
            uf, estados[uf], portais[uf], kits.get(uf)
        )
        for uf in ESTADOS
    }
    for arquivo, conteudo in paginas.items():
        arquivo.parent.mkdir(exist_ok=True)
        arquivo.write_text(conteudo, encoding="utf-8")
        print(arquivo.relative_to(ROOT))


if __name__ == "__main__":
    main()
