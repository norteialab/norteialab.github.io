(function () {
  const FRASES = [
    "Constância vence talento quando o talento não treina todo dia.",
    "Quem revisa 20 minutos hoje lembra na hora da prova.",
    "O TAF não aceita desculpa de última hora — comece hoje.",
    "Um tópico fechado por dia constrói a aprovação sem desespero.",
    "Disciplina silenciosa hoje, farda conquistada amanhã.",
    "Não espere o edital abrir para começar a resolver questões da banca.",
    "Treino difícil, prova fácil. Mantenha o ritmo.",
    "Errou no simulado? Ótimo — é um erro a menos no dia da prova.",
    "Foco no que está no seu controle: horas líquidas, revisões e barra fixa.",
    "A maioria para na metade do caminho. Continue firme."
  ];

  const BISUS = [
    { cat: "Português", texto: "Crase antes de verbo, palavra masculina ou pronome de tratamento (exceto Senhora/Senhorita/Dona) é PROIBIDA." },
    { cat: "TAF · Corrida", texto: "Para fechar 2.400m em 12 min, seu ritmo alvo é exatamente 5:00/km (2 min por volta em pista de 400m). Não queime a largada!" },
    { cat: "Revisão 24h", texto: "Estudou um assunto hoje? Faça 5 flashcards amanhã em 10 minutos para travar a curva do esquecimento." },
    { cat: "TAF · Barra", texto: "Na isometria feminina, mantenha o queixo ACIMA da barra sem encostar nela; na dinâmica masculina, estenda 100% os cotovelos na descida." },
    { cat: "Redação", texto: "Use sempre estrutura de 4 parágrafos: Introdução (tese + 2 argumentos), D1, D2 e Conclusão com proposta concreta." },
    { cat: "TAF · Natação", texto: "Em piscina de 25m, não pare para respirar na virada — toque e impulsione forte com os pés na parede para ganhar 3 a 5 segundos." },
    { cat: "Direito Adm.", texto: "Princípios expressos no Art. 37 da CF/88: LIMPE (Legalidade, Impessoalidade, Moralidade, Publicidade e Eficiência)." },
    { cat: "Simulados", texto: "Em provas Cebraspe (Certo/Errado), deixar em branco quando não sabe vale muito mais do que chutar e perder 1 ponto líquido." },
    { cat: "Enxoval", texto: "Amacie o coturno tático e o tênis de corrida semanas antes do curso de formação para evitar bolhas no Dia Zero." },
    { cat: "APH / Bombeiros", texto: "Avaliação primária no PHTLS 10ª ed.: X-ABCDE — o X (controle de hemorragia exsanguinante) vem ANTES da via aérea!" }
  ];

  const dayOfYear = Math.floor((Date.now() - new Date(new Date().getFullYear(), 0, 0)) / 86400000);

  // 1. Contagem regressiva automática no Hero
  const countEl = document.getElementById("vivoContagem");
  if (countEl) {
    const provaIso = countEl.dataset.prova || "";
    if (provaIso) {
      const hoje = new Date();
      hoje.setHours(0, 0, 0, 0);
      const alvo = new Date(provaIso + "T00:00:00");
      const diff = Math.ceil((alvo - hoje) / 86400000);
      if (diff > 0) {
        countEl.textContent = `Faltam ${diff} dias para a prova (${provaIso.split("-").reverse().join("/")})`;
      } else if (diff === 0) {
        countEl.textContent = "Hoje é dia de prova! Boa prova, futuro bombeiro!";
      }
    }
  }

  // 2. Frase do dia rotativa
  const fraseEl = document.getElementById("vivoFraseDia");
  if (fraseEl) {
    fraseEl.textContent = `“${FRASES[dayOfYear % FRASES.length]}”`;
  }

  // 3. Seção "Como você está se sentindo hoje?" (4 Mascotes NorteiaLab)
  const humorBox = document.getElementById("humorMissao");
  const humorBtns = document.querySelectorAll("[data-humor]");
  if (humorBox && humorBtns.length) {
    const uf = humorBox.dataset.uf || "SC";
    const MISSOES = {
      focado: {
        titulo: "Missão Foco Total (60 min)",
        texto: "Aproveite a energia alta! Faça um bloco de questões cronometrado no Simulado e treine 1 tema de Redação.",
        cta: "Abrir Simulado Grátis agora",
        href: `../cbm/?uf=${uf}&view=simulado`
      },
      cansado: {
        titulo: "Missão Energia Baixa (15 min)",
        texto: "Sem culpa — hoje o objetivo é só manter a constância. Revise 15 Flashcards rápidos e leia 1 Mapa Mental ilustrado.",
        cta: "Fazer 15 min de Flashcards",
        href: `../cbm/?uf=${uf}&view=flashcards`
      },
      ansioso: {
        titulo: "Missão Clareza (25 min)",
        texto: "Ansiedade vem da falta de plano. Abra o Edital Verticalizado, escolha apenas 1 tópico curto e marque como concluído.",
        cta: "Organizar 1 tópico no Edital",
        href: `../cbm/?uf=${uf}&view=edital`
      },
      desanimado: {
        titulo: "Missão Resgate (10 min)",
        texto: "Lembre por que você começou. Assista a 1 vídeo motivacional no Charlie Mike e faça 10 minutos de mobilidade/TAF.",
        cta: "Abrir Charlie Mike agora",
        href: `../cbm/?uf=${uf}&view=charliemike`
      }
    };

    function selecionarHumor(chave) {
      const m = MISSOES[chave];
      if (!m) return;
      humorBtns.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.humor === chave)));
      humorBox.innerHTML =
        `<h3>${m.titulo}</h3><p>${m.texto}</p>` +
        `<a class="action primary" href="${m.href}">${m.cta}</a>`;
    }

    humorBtns.forEach((btn) => {
      btn.addEventListener("click", () => selecionarHumor(btn.dataset.humor));
    });
    selecionarHumor("focado");
  }

  // 4. Bisu do Dia rotativo
  const bisuCat = document.getElementById("bisuCat");
  const bisuTexto = document.getElementById("bisuTexto");
  const btnOutroBisu = document.getElementById("btnOutroBisu");
  if (bisuCat && bisuTexto) {
    let idx = dayOfYear % BISUS.length;
    function renderBisu() {
      const b = BISUS[idx % BISUS.length];
      bisuCat.textContent = b.cat;
      bisuTexto.textContent = b.texto;
    }
    renderBisu();
    if (btnOutroBisu) {
      btnOutroBisu.addEventListener("click", () => {
        idx = (idx + 1) % BISUS.length;
        renderBisu();
      });
    }
  }
})();
