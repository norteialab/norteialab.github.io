import regional from "./regional.js";
const $ = (id) => document.getElementById(id);
function el(tag, cls = "", text = "") {
  const node = document.createElement(tag);
  node.className = cls;
  node.textContent = text;
  return node;
}
function button(text, action, cls = "primary") {
  const b = el("button", cls, text);
  b.onclick = action;
  return b;
}
async function data(name) {
  const r = await fetch("../dados/" + name + ".json");
  if (!r.ok) throw Error(name);
  return r.json();
}
function fail(id) {
  return () => {
    $(id).textContent =
      "Não foi possível carregar este conteúdo. Atualize a página para tentar novamente.";
  };
}

const tabs = [...document.querySelectorAll("[role=tab]")];
function openTab(index, scroll = true) {
  tabs.forEach((tab, i) => {
    tab.setAttribute("aria-selected", i === index);
    tab.tabIndex = i === index ? 0 : -1;
    $("p" + i).hidden = i !== index;
  });
  if (scroll) {
    tabs[index].focus({ preventScroll: true });
    tabs[index].scrollIntoView({
      block: "nearest",
      inline: "center",
      behavior: "smooth",
    });
    $("p" + index).scrollIntoView({ block: "start" });
  }
}
tabs.forEach((tab, i) => {
  tab.onclick = () => openTab(i);
  tab.onkeydown = (e) => {
    const pos = {
      ArrowRight: (i + 1) % 6,
      ArrowLeft: (i + 5) % 6,
      Home: 0,
      End: 5,
    }[e.key];
    if (pos !== undefined) {
      e.preventDefault();
      openTab(pos);
    }
  };
});
$("offer").onclick = () => openTab(5);
function deepLink() {
  const target = $(location.hash.slice(1));
  const panel = target?.closest("[role=tabpanel]");
  if (panel) {
    openTab(Number(panel.id.slice(1)), false);
    target.scrollIntoView();
  }
}
window.addEventListener("hashchange", deepLink);
deepLink();

const today = new Date().toLocaleDateString("sv-SE", {
  timeZone: "America/Sao_Paulo",
});
const day = Date.parse(today) / 86400000;
const local = [1, 3, 6].includes(new Date(today).getUTCDay())
  ? regional.SC
  : {};
$("hello").textContent = local.hero || "Vamos começar com uma questão hoje?";
const tips = [
  "Leia o comentário mesmo quando acertar. Você usou a regra certa?",
  "Marque a palavra que muda o sentido do enunciado, como “exceto”.",
  "Antes de virar o flashcard, diga a resposta em voz alta.",
  "Refaça uma questão de ontem sem olhar o gabarito.",
  "Anote o motivo do erro em uma frase para revisar amanhã.",
];
$("tip").textContent = local.bisu || tips[day % tips.length];
function mood(key) {
  const replies = {
    focado: "Resolva cinco questões e revise os erros.",
    ansioso: "Comece sem cronômetro. Vire um flashcard de cada vez.",
    desanimado: "Escolha um mapa e revise só um tópico.",
    cansado:
      local.cansado ||
      "Descanse hoje. Amanhã você retoma com uma revisão curta.",
  };
  $("reply").textContent = replies[key];
  document
    .querySelectorAll("[data-mood]")
    .forEach((b) => b.setAttribute("aria-pressed", b.dataset.mood === key));
}
document.querySelectorAll("[data-mood]").forEach(
  (b) =>
    (b.onclick = () => {
      mood(b.dataset.mood);
      try {
        localStorage.setItem("humor_SC", b.dataset.mood);
      } catch {}
    }),
);
try {
  const saved = localStorage.getItem("humor_SC");
  if (saved) mood(saved);
} catch {}
data("cbms_brasil")
  .then((states) => {
    const sc = states.find((s) => s.uf === "SC");
    const days = Date.parse(sc.data_prova) / 86400000 - day;
    $("date").textContent =
      days > 0
        ? "Prova em " +
          days +
          (days === 1 ? " dia" : " dias") +
          " · " +
          sc.data_prova.split("-").reverse().join("/")
        : days === 0
          ? "Hoje é dia de prova!"
          : "Próxima prova sem data definida";
  })
  .catch(fail("date"));
data("noticias_curadas")
  .then((n) => {
    for (const item of [...n.estados.SC, ...n.nacional]) {
      const link = el("a", "", item.titulo);
      link.href = item.titulo.includes("15.598/2026")
        ? "https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2026/lei/l15598.htm"
        : item.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      $("news").append(el("strong", "", item.tag), link);
    }
  })
  .catch(fail("news"));

const dialog = document.querySelector("dialog"),
  game = $("game");
function show(title) {
  $("title").textContent = title;
  game.replaceChildren();
  dialog.showModal();
}
$("diagnose").onclick = () => {
  show("Diagnóstico de 3 cliques");
  const answers = [];
  const steps = [
    ["Qual cargo você busca?", "Praça", "Oficial"],
    ["Quanto tempo tem agora?", "5 minutos", "20 minutos"],
    [
      "Qual é sua prioridade?",
      "Praticar questões",
      "Memorizar",
      "Entender um tema",
      "Conferir o TAF",
    ],
  ];
  function step() {
    const [prompt, ...options] = steps[answers.length];
    game.replaceChildren(
      el("h3", "", answers.length + 1 + " de 3 · " + prompt),
    );
    options.forEach((option, i) =>
      game.append(
        button(
          option,
          () => {
            answers.push(i);
            if (answers.length < 3) return step();
            const [role, time, target] = answers;
            const plan = [
              time
                ? "Resolva dez questões e releia os comentários."
                : "Resolva duas questões comentadas.",
              time
                ? "Revise dez cartões de uma disciplina."
                : "Revise três cartões.",
              time
                ? "Estude dois mapas e resuma cada ramo."
                : "Escolha um mapa e explique o tema central.",
              time
                ? "Confira as seis provas e use a calculadora."
                : "Compare seus resultados aos mínimos do edital.",
            ];
            game.replaceChildren(
              el("p", "", steps[0][role + 1] + " · " + steps[1][time + 1]),
              el("h3", "", plan[target]),
              button("Começar", () => {
                dialog.close();
                if (target === 0 && $("cargo").selectedIndex !== role) {
                  $("cargo").selectedIndex = role;
                  $("cargo").dispatchEvent(new Event("change"));
                }
                openTab(target);
                if (target === 3) $("taf").scrollIntoView();
              }),
            );
          },
          "choice",
        ),
      ),
    );
  }
  step();
};

function question(container, q, done) {
  const feedback = el("div");
  feedback.setAttribute("role", "status");
  const choices = q.alternativas.map((text, i) =>
    button("ABCDE"[i] + ". " + text, () => finish(i), "choice"),
  );
  container.append(el("h3", "", q.enunciado), ...choices, feedback);
  function finish(i) {
    if (choices[0].disabled) return;
    choices.forEach((b) => (b.disabled = true));
    choices[q.correta].classList.add("good");
    const right = i === q.correta;
    if (!right && i >= 0) choices[i].classList.add("bad");
    feedback.append(
      el(
        "strong",
        "",
        (right ? "Acertou! " : i < 0 ? "Tempo esgotado. " : "Você errou. ") +
          "Resposta " +
          "ABCDE"[q.correta],
      ),
      el("p", "", q.comentario),
    );
    done(right);
  }
  return finish;
}
const quiz = $("quiz");
Promise.all([data("questoes_estaduais"), data("banco_questoes_nacional")])
  .then(([states, bank]) => {
    function start() {
      const list = [...states.SC, ...bank.multipla_escolha]
        .filter((q) => ["ambos", $("cargo").value].includes(q.cargo))
        .slice(0, 60);
      let i = 0,
        score = 0;
      function draw() {
        const q = list[i];
        const count = el("strong");
        const status = el(
          "p",
          "line",
          "Questão " + (i + 1) + " de " + list.length,
        );
        status.append(count);
        count.textContent = "Acertos · " + score;
        quiz.replaceChildren(status, el("progress"), el("b", "", q.disciplina));
        const progress = quiz.querySelector("progress");
        progress.max = list.length;
        progress.value = i;
        progress.setAttribute("aria-label", "Questões respondidas");
        question(quiz, q, (right) => {
          score += Number(right);
          i++;
          progress.value = i;
          count.textContent = "Acertos · " + score;
          if (i === list.length)
            quiz.append(el("h3", "", score + " acertos em " + i + " questões"));
          quiz.append(
            button(
              i === list.length ? "Refazer simulado" : "Próxima questão",
              () => {
                i === list.length ? start() : draw();
                $("p0").scrollIntoView();
              },
            ),
          );
        });
      }
      draw();
    }
    $("cargo").onchange = start;
    start();
    $("start").disabled = false;
    $("start").onclick = () => {
      show("Desafio IDIB · 10 s");
      let seconds = 10;
      const timer = setInterval(() => {
        $("title").textContent = "Desafio IDIB · " + --seconds + " s";
        if (seconds === 0) finish(-1);
      }, 1000);
      dialog.onclose = () => clearInterval(timer);
      const finish = question(game, states.SC[1], () => {
        clearInterval(timer);
        game.append(button("Concluir", () => dialog.close()));
      });
    };
  })
  .catch(fail("quiz"));

function disclosure(title) {
  const d = el("details");
  d.append(el("summary", "", title));
  return d;
}
function bullets(items) {
  const list = el("ul");
  items.forEach((t) => list.append(el("li", "", t)));
  return list;
}
function bySubject(id, bank, render) {
  const filter = el("select"),
    view = el("div");
  filter.setAttribute("aria-label", "Disciplina");
  filter.add(new Option("Todas as disciplinas", ""));
  Object.keys(bank).forEach((key) => filter.add(new Option(key, key)));
  filter.onchange = () => {
    view.replaceChildren();
    render(
      view,
      filter.value ? bank[filter.value] : Object.values(bank).flat(),
    );
  };
  $(id).append(filter, view);
  filter.onchange();
}
data("flashcards_banco")
  .then((bank) =>
    bySubject("cards", bank, (view, list) => {
      let i = 0,
        back = false;
      const card = button(
        "",
        () => {
          back = !back;
          draw();
        },
        "",
      );
      card.id = "flip";
      const count = el("p");
      function draw() {
        const c = list[i];
        count.textContent = i + 1 + " / " + list.length + " · " + c.disciplina;
        card.textContent = back
          ? c.resposta + "\n\n" + (c.dica_memoria || "")
          : c.pergunta + "\n\nMostrar resposta";
      }
      function move(step) {
        i = (i + step + list.length) % list.length;
        back = false;
        draw();
      }
      view.append(
        count,
        card,
        button("Anterior", () => move(-1), ""),
        " ",
        button("Próximo", () => move(1)),
      );
      draw();
    }),
  )
  .catch(fail("cards"));
data("mapas_banco")
  .then((bank) =>
    bySubject("maps", bank, (view, list) => {
      list.forEach((m, i) => {
        const d = disclosure(m.titulo);
        d.open = i === 0;
        d.append(el("h3", "center", m.centro));
        const branches = el("div", "branches");
        for (const r of m.ramos) {
          const branch = el("article");
          branch.append(el("b", "", r.t), bullets(r.itens));
          branches.append(branch);
        }
        d.append(
          branches,
          el("p", "", m.mnemonico),
          el("strong", "", "Atenção"),
          el("p", "", m.pegadinha),
        );
        view.append(d);
      });
    }),
  )
  .catch(fail("maps"));

fetch("../enxoval_afiliados.json")
  .then((r) => r.json())
  .then((catalogData) => {
    function affiliateButtons(item, tier) {
      const search =
        (tier === "pro" ? item.busca_prem : item.busca_eco) ??
        item.busca ??
        item.nome;
      const mlUrl =
        tier === "pro"
          ? item.url_ml_prem || item.url_ml
          : item.url_ml_eco || item.url_ml;
      const config = catalogData?.afiliados_config || {};
      const query = encodeURIComponent(search);
      const amazonTag = config.amazon_tag
        ? `&tag=${encodeURIComponent(config.amazon_tag)}`
        : "";
      const amazonSearch = `https://www.amazon.com.br/s?k=${query}${amazonTag}`;
      const shopeeSearch = `https://shopee.com.br/search?keyword=${query}`;
      const shopeeAffiliate = config.shopee_aff_id
        ? `https://shope.ee/an_redir?origin_link=${encodeURIComponent(shopeeSearch)}&affiliate_id=${encodeURIComponent(config.shopee_aff_id)}&sub_id=norteialab`
        : shopeeSearch;
      const amazon =
        tier === "pro" && item.busca_prem
          ? amazonSearch
          : item.url_amazon || amazonSearch;
      const wrap = el("div", "aff-btns");
      const links = [
        ["Mercado Livre", mlUrl, "aff-ml", /^https:\/\/meli\.la\/[^/]+$/],
        ["Amazon", amazon, "aff-amz"],
        [
          "Shopee",
          /^https:\/\/(?:shope\.ee|s\.shopee\.com\.br)\/[^/]+$/.test(
            item.url_shopee,
          )
            ? item.url_shopee
            : shopeeAffiliate,
          "aff-shp",
        ],
      ];
      for (const [label, href, cls, affiliatePattern] of links) {
        if (!href || (affiliatePattern && !affiliatePattern.test(href)))
          continue;
        const a = el("a", `aff-btn ${cls}`, label);
        if (
          (label === "Amazon" && new URL(href).pathname === "/s") ||
          (label === "Shopee" && href === shopeeAffiliate)
        ) {
          a.textContent += " · busca";
        }
        if (label === "Mercado Livre") a.textContent += " · vitrine";
        a.href = href;
        a.target = "_blank";
        a.rel = "sponsored noopener noreferrer";
        Object.assign(a.dataset, {
          event: "clique_afiliado",
          uf: "SC",
          destination: label,
          item: item.id,
          tier,
        });
        wrap.append(a);
      }
      return wrap;
    }
    for (const category of catalogData.categorias) {
      const group = disclosure(category.nome);
      group.open = $("shop").childElementCount === 0;
      for (const item of category.itens) {
        const product = el("article");
        const guide = disclosure("O que observar ao comprar?");
        guide.append(bullets(item.o_que_observar));
        product.append(
          el("b", "", item.nome),
          el("p", "", item.obs || item.motivo_vitrine),
          guide,
          affiliateButtons(item, "eco"),
        );
        if (item.busca_prem)
          product.append(
            el("small", "", "Linha premium"),
            affiliateButtons(item, "pro"),
          );
        group.append(product);
      }
      $("shop").append(group);
    }
  })
  .catch(fail("shop"));
