"""Gera as páginas estáticas de venda e de confirmação de alertas."""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://norteialab.com.br"
KITS = {
    "AL": ("Kit Reta Final CBM-AL 2027",
           "6 simulados no padrão Cebraspe de 120 itens cada (720 no total)",
           ("ceb_002", "ceb_048", "ceb_051")),
    "PR": ("Guia Pré-Edital CBM-PR 2027",
           "6 simulados no padrão IBFC de 70 questões cada (420 no total)",
           ("mc_001", "mc_009", "mc_023")),
    "BA": ("Guia Pré-Edital CBM-BA 2027",
           "6 simulados no padrão FCC de 80 questões cada (480 no total)",
           ("mc_002", "mc_054", "mc_041")),
    "ES": ("Guia Pré-Edital CBM-ES 2027",
           "6 simulados no padrão IDECAN de 120 questões cada (720 no total)",
           ("mc_003", "mc_060", "mc_044")),
    "PE": ("Kit Completo CBM-PE 2027",
           "6 simulados no padrão Instituto AOCP de 60 questões cada (360 no total)",
           ("mc_004", "mc_055", "mc_072")),
}
TAF_TITLE = "Protocolo de Treino TAF Nacional 12 Semanas"
TAF_ITEMS = (
    "Periodização de treino em 12 semanas",
    "Referências de editais anteriores para as modalidades masculina e feminina",
    "Treinos de barra, corrida, natação e abdominal",
    "Prevenção de lesões e planilha imprimível",
)
FAQ = (
    ("Como recebo o material?",
     "A entrega é imediata após a confirmação do pagamento. A Kiwify envia ao e-mail informado na compra o link para a área de membros, onde você acessa o PDF."),
    ("Qual é o prazo de acesso?",
     "Esta oferta não informa um prazo fixo para acesso à área de membros. Para confirmar o prazo antes da compra, escreva para contato.norteialab@gmail.com. Você pode guardar o PDF baixado para consultar depois."),
    ("Como funciona a garantia?",
     "A garantia é incondicional. Você pode solicitar o reembolso integral pela Kiwify em até 7 dias após a compra."),
    ("Quais são as formas de pagamento?",
     "O checkout da Kiwify aceita Pix, cartão de crédito e boleto."),
    ("O que faço se o e-mail de acesso não chegar?",
     "Após a confirmação do pagamento, verifique as pastas de spam e lixeira. Se não encontrar o e-mail, escreva para contato.norteialab@gmail.com e informe o e-mail usado na compra."),
    ("Em que formato vem o material?", "O material é digital e entregue em PDF."),
    ("O PDF será atualizado quando sair um novo edital?",
     "A compra dá acesso à edição anunciada nesta página. Consulte o edital oficial para conferir alterações no concurso."),
)

HEADER = """  <header class="site-header">
    <div class="wrap venda header-content">
      <a class="brand" href="../"><img src="../img/logo_norteialab.jpg" alt="" width="32" height="32"> NorteiaLab</a>
      <a class="header-link" href="../#kits">Ver materiais</a>
    </div>
  </header>"""
FOOTER = """  <footer class="site-footer">
    <nav class="wrap venda venda-legal" aria-label="Informações do site">
      <a href="../sobre.html">Sobre</a>
      <a href="../politica-de-privacidade.html">Privacidade</a>
      <a href="../termos-de-uso.html">Termos</a>
      <a href="mailto:contato.norteialab@gmail.com">Contato</a>
    </nav>
  </footer>"""


def json_html(data):
    return json.dumps(data, ensure_ascii=False, indent=2).replace("<", "\\u003c")


def pagina(title, head, body):
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} | NorteiaLab</title>
  <link rel="icon" href="../img/logo_norteialab.jpg" type="image/jpeg">
  <link rel="stylesheet" href="../estilo.css">
  <link rel="stylesheet" href="../venda.css">
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-L41RQBC4YR"></script>
  <script defer src="../analytics.js"></script>
{head}
</head>
<body>
{HEADER}
{body}
{FOOTER}
</body>
</html>
"""


def lista(items):
    return "<ul>\n" + "\n".join(f"        <li>{escape(item)}</li>" for item in items) + "\n      </ul>"


def gabarito(label, text, *, link_contato=False):
    resposta = escape(text)
    if link_contato:
        email = "contato.norteialab@gmail.com"
        resposta = resposta.replace(email, f'<a href="mailto:{email}">{email}</a>')
    return f"<details><summary>{escape(label)}</summary><p>{resposta}</p></details>"


def amostra_questoes(questoes, ids, certo_errado):
    blocos = []
    for numero, id_questao in enumerate(ids, start=1):
        questao = questoes[id_questao]
        comentario = questao["comentario"]
        if certo_errado:
            opcoes = "<p>Marque Certo ou Errado.</p>"
        else:
            resposta = chr(ord("A") + questao["correta"])
            alternativas = "".join(f"<li>{escape(item)}</li>" for item in questao["alternativas"])
            opcoes = f'<ol type="A">{alternativas}</ol>'
            comentario = f"Alternativa {resposta}. {comentario}"
        blocos.append(f"""      <article class="venda-questao" data-questao="{id_questao}">
        <h3>{numero}. {escape(questao['disciplina'])}</h3>
        <p>{escape(questao['enunciado'])}</p>
        {opcoes}
        {gabarito("Ver gabarito comentado", comentario)}
      </article>""")
    return "<p>Questões do Banco Nacional NorteiaLab.</p>\n" + "\n".join(blocos)


def amostra_taf():
    # Recorte das seções 2 e 3 de produtos/taf/protocolo_taf_cbms_12_semanas.html.
    # A fonte do produto fica fora do Git. Preserve este recorte para gerar a página em um checkout limpo.
    return """<p>Consulte um médico antes de iniciar treinos físicos intensos; os índices são referências de editais anteriores.</p>
      <article class="venda-questao">
        <h3>Semana 1 — Base</h3>
        <ul>
          <li><strong>Barra fixa:</strong> adaptação articular + barra negativa (3 × 5) / isometria 50%.</li>
          <li><strong>Corrida:</strong> trote leve de 20 min + educativos.</li>
          <li><strong>Natação:</strong> técnica de respiração, 4 × 25 m.</li>
          <li><strong>Abdominal:</strong> remador 3 × 15 + prancha 3 × 30 s.</li>
        </ul>
        <p>Estrutura da semana no protocolo: força às segundas, quartas e sextas. Cardio às terças, quintas e sábados. Descanso no domingo.</p>
      </article>
      <table>
        <caption>Índices de editais anteriores do CBM-PE</caption>
        <thead><tr><th scope="col">Prova</th><th scope="col">Masculino</th><th scope="col">Feminino</th></tr></thead>
        <tbody>
          <tr><th scope="row">Barra fixa</th><td>Mín. 5 repetições (pronada)</td><td>Mín. 15 s em isometria (queixo acima)</td></tr>
          <tr><th scope="row">Corrida 2.400 m</th><td>Máx. 12 min</td><td>Máx. 14 min</td></tr>
          <tr><th scope="row">Abdominal remador</th><td>Mín. 35 repetições em 1 min</td><td>Mín. 28 repetições em 1 min</td></tr>
          <tr><th scope="row">Natação 50 m</th><td>Máx. 50 s</td><td>Máx. 60 s</td></tr>
          <tr><th scope="row">Salto em distância</th><td>Mín. 3,60 m</td><td>Mín. 2,80 m</td></tr>
        </tbody>
      </table>
      <p>Confira os índices e as regras de execução no edital oficial do seu cargo.</p>"""


def head_venda(slug, title, description, price, checkout):
    url = f"{SITE}/{slug}/"
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Product", "name": title, "url": url, "description": description,
             "brand": {"@type": "Brand", "name": "NorteiaLab"},
             "offers": {"@type": "Offer", "priceCurrency": "BRL", "price": price, "url": checkout}},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in FAQ
            ]},
        ],
    }
    return f"""  <meta name="description" content="{escape(description)}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="NorteiaLab">
  <meta property="og:locale" content="pt_BR">
  <meta property="og:title" content="{escape(title)} | NorteiaLab">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/img/hero_militar_tatico.jpg">
  <script type="application/ld+json">
{json_html(schema)}
  </script>"""


def venda(slug, title, uf, checkout, price, price_label, description, items, sample):
    if uf == "BR":
        publico = "Candidatos aos CBMs que buscam organizar a preparação para o Teste de Aptidão Física."
        outro = "Quem procura aulas individuais ou material para a prova objetiva."
    else:
        publico = f"Candidatos ao CBM-{uf} que querem revisar o conteúdo e praticar com simulados e redação."
        outro = "Quem procura aulas em vídeo, correção individual de redação ou um plano de treino para o TAF."
    perfil = ' data-cargo="praca"' if uf != "BR" else ''
    cta = (f'<a class="action venda-cta" href="{checkout}"{perfil} rel="sponsored" data-event="clique_checkout_kiwify" '
           f'data-uf="{uf}" data-destination="kiwify">Comprar na Kiwify</a>')
    faq = "\n".join("      " + gabarito(q, a, link_contato=True) for q, a in FAQ)
    body = f"""  <div class="venda-cabecalho">
    <div class="wrap venda venda-abertura">
      <div>
        <h1>{escape(title)}</h1>
        <p class="venda-resumo">{escape(description)}</p>
        <a class="action" href="#amostra">Ver amostra gratuita</a>
      </div>
      <aside class="venda-oferta" aria-label="Preço e compra">
        <p class="venda-preco">{price_label}</p>
        <p>PDF digital com entrega imediata após a confirmação do pagamento.</p>
        {cta}
      </aside>
    </div>
  </div>
  <main class="wrap venda venda-conteudo">
    <section>
      <h2>O que está dentro</h2>
      {lista(items)}
    </section>
    <section id="amostra">
      <h2>Amostra Gratuita Visível</h2>
      {sample}
    </section>
    <section class="venda-duas-colunas">
      <div>
        <h2>Para quem é</h2>
        <p>{publico}</p>
      </div>
      <div>
        <h2>Para quem não é</h2>
        <p>{outro}</p>
      </div>
    </section>
    <section class="venda-duas-colunas">
      <div>
        <h2>Como você recebe</h2>
        <p>Entrega imediata via Kiwify. Assim que o pagamento for confirmado, a Kiwify envia o link de acesso ao e-mail informado na compra.</p>
      </div>
      <div>
        <h2>Garantia incondicional de 7 dias</h2>
        <p>Você pode pedir o reembolso integral pela Kiwify em até 7 dias após a compra.</p>
      </div>
    </section>
    <!-- TODO_COMBO_KIWIFY: criar produto combo na Kiwify antes de exibir -->
    <section id="faq-compra" aria-labelledby="faq-compra-titulo">
      <h2 id="faq-compra-titulo">Perguntas frequentes sobre a compra</h2>
{faq}
    </section>
  </main>"""
    return pagina(title, head_venda(slug, title, description, price, checkout), body)


def obrigado():
    catalogo = {
        uf: {"title": title, "path": f"../kit-cbm-{uf.lower()}/", "summary": simulados, "price": "R$ 47"}
        for uf, (title, simulados, _) in KITS.items()
    }
    ufs = sorted(estado["uf"] for estado in json.loads((ROOT / "dados/cbms_brasil.json").read_text()))
    return pagina("Cadastro de alertas confirmado", '  <meta name="robots" content="noindex,follow">', f"""  <div class="venda-cabecalho">
    <div class="wrap venda">
      <h1 class="venda-confirmacao">Cadastro confirmado</h1>
      <p class="venda-resumo" id="confirmacao">Você receberá os próximos avisos por e-mail.</p>
      <a class="action venda-cta" id="simulado" href="../#find" data-event="clique_simulado_gratis" data-uf="BR" data-destination="simulado">Escolher estado para o simulado grátis</a>
    </div>
  </div>
  <main class="wrap venda">
    <article class="venda-oferta">
      <h2 id="produto">{TAF_TITLE}</h2>
      <p id="resumo">{TAF_ITEMS[0]}</p>
      <p><strong id="preco">R$ 19,90</strong></p>
      <a class="action" id="material" href="../protocolo-taf/" data-event="clique_card_kit" data-uf="BR" data-destination="pagina_venda">Ver material e amostra gratuita</a>
    </article>
  </main>
  <script>
    const estados = {json.dumps(ufs)};
    const kits = {json_html(catalogo)};
    const params = new URLSearchParams(location.search);
    const cargo = params.get('cargo') === 'oficial' ? 'oficial' : 'praca';
    const uf = (params.get('uf') || '').trim().toUpperCase();
    if (estados.includes(uf)) {{
      document.getElementById('confirmacao').textContent = `Você receberá por e-mail os próximos avisos do CBM-${{uf}}.`;
      const simulado = document.getElementById('simulado');
      simulado.href = `../cbm/?uf=${{uf}}&cargo=${{cargo}}&view=simulado`;
      simulado.textContent = `Fazer simulado grátis do CBM-${{uf}}`;
      simulado.dataset.uf = uf;

      const kit = cargo === 'praca' && kits[uf];
      const material = document.getElementById('material');
      material.dataset.uf = uf;
      if (kit) {{
        document.getElementById('produto').textContent = kit.title;
        document.getElementById('resumo').textContent = kit.summary;
        document.getElementById('preco').textContent = kit.price;
        material.href = kit.path;
      }} else {{
        const nome = cargo === 'oficial' ? 'Oficial (CFO)' : 'Praça';
        document.getElementById('produto').textContent = `Kit CBM-${{uf}} · ${{nome}}`;
        document.getElementById('resumo').textContent = '6 simulados com gabarito comentado em PDF';
        document.getElementById('preco').textContent = 'R$ 47';
        material.href = `../cbm/?uf=${{uf}}&cargo=${{cargo}}&view=kit`;
        material.textContent = 'Ver kit e amostra gratuita';
      }}
    }}
  </script>""")


def main():
    banco = json.loads((ROOT / "dados/banco_questoes_nacional.json").read_text())
    checkouts = json.loads((ROOT / "dados/kiwify_links.json").read_text())
    paginas = {
        f"kit-cbm-{uf.lower()}": venda(
            f"kit-cbm-{uf.lower()}", title, uf, checkouts[uf]["url_kit"], "47.00", checkouts[uf]["preco_kit"],
            f"Prepare-se para o CBM-{uf} (Praça) com {simulados}, gabarito comentado e guia de redação.",
            (simulados, "Gabarito comentado",
             "9 mapas mentais coloridos", "Guia de estrutura da redação"),
            amostra_questoes(
                {q["id"]: q for q in banco["cebraspe_120" if uf == "AL" else "multipla_escolha"]},
                ids, uf == "AL",
            ),
        )
        for uf, (title, simulados, ids) in KITS.items()
    }
    paginas["protocolo-taf"] = venda(
        "protocolo-taf", TAF_TITLE, "BR", "https://pay.kiwify.com.br/ytpZkHP", "19.90", "R$ 19,90",
        "Planeje 12 semanas de treino para o TAF dos Bombeiros Militares com referências de editais anteriores para as modalidades masculina e feminina.",
        TAF_ITEMS, amostra_taf(),
    )
    paginas["obrigado"] = obrigado()
    for slug, html in paginas.items():
        destino = ROOT / slug / "index.html"
        destino.parent.mkdir(exist_ok=True)
        destino.write_text(html, encoding="utf-8")
        print(destino.relative_to(ROOT))


if __name__ == "__main__":
    main()
