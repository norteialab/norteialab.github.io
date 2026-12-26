(() => {
  const playlists = [
    ['📋 Editais, Provas & Calendário', [
      ['calendario-concursos-bombeiros-2027', 'Calendário 2027'],
      ['editais-e-provas-anteriores-bombeiro-militar', 'Editais e provas anteriores'],
      ['edital-verticalizado-bombeiros-como-usar', 'Edital verticalizado'],
      ['criterios-redacao-bancas-bombeiros', 'Redação: critérios por banca'],
      ['notas-de-corte-cbm', 'Notas de corte'],
      ['comparativo-cfo-bombeiros-estados', 'CFO por estado'],
    ]],
    ['💪 TAF & Preparo Físico', [
      ['como-passar-no-taf', 'Como passar no TAF'],
      ['guia-barra-fixa-taf-bombeiros', 'Barra fixa'],
      ['10-melhores-acessorios-passar-no-taf', 'Acessórios para o TAF'],
      ['melhor-tenis-corrida-taf', 'Tênis de corrida'],
      ['melhor-oculos-natacao-taf', 'Óculos de natação'],
      ['melhor-relogio-smartwatch-taf', 'Relógios para treino'],
    ]],
    ['🎒 Enxoval & Comparativos', [
      ['enxoval-curso-formacao', 'Enxoval do curso de formação'],
      ['comparativo-enxovais-bombeiro-por-estado', 'Enxovais por estado'],
      ['o-que-comprar-hoje-enxoval-bombeiro', 'O que comprar hoje'],
      ['10-melhores-itens-enxoval-dia-zero', 'Itens para o dia zero'],
      ['comparativo-botinas-coturnos-bombeiro', 'Botina ou coturno?'],
      ['melhor-cadeira-ergonomica-estudar', 'Cadeiras ergonômicas'],
      ['melhor-fone-cancelamento-ruido-estudar', 'Fones para estudar'],
      ['melhor-tablet-notebook-concursos', 'Tablet ou notebook?'],
    ]],
    ['📚 Estudo & Carreira', [
      ['como-estudar-do-zero-concurso-bombeiro', 'Como estudar do zero'],
      ['10-melhores-livros-portugues-redacao-concursos', 'Livros de português e redação'],
      ['10-melhores-itens-papelaria-setup-estudos', 'Papelaria e acessórios'],
      ['10-melhores-estados-bombeiro-militar-brasil', 'Como comparar estados'],
      ['salario-bombeiro-militar-por-estado', 'Salários por estado'],
      ['reflexao-militarismo-dias-atuais', 'Militarismo hoje'],
    ]],
    ['🩺 Saúde, Psicotécnico & Legislação', [
      ['inspecao-saude-psicotecnico-bombeiro', 'Inspeção de saúde e psicotécnico'],
      ['investigacao-social-cbm', 'Investigação social'],
      ['altura-idade-cbm', 'Altura, idade, CNH e escolaridade'],
      ['lei-15598-idade-35-anos-bombeiro-militar', 'Lei dos 35 anos'],
    ]],
  ];

  const bloco = document.createElement('section');
  bloco.className = 'playlists';
  bloco.innerHTML = '<strong>Playlists do Blog</strong>';
  for (const [nome, artigos] of playlists) {
    const grupo = document.createElement('details');
    const titulo = document.createElement('summary');
    titulo.textContent = nome;
    grupo.append(titulo);
    for (const [slug, texto] of artigos) {
      const link = document.createElement('a');
      link.href = slug + '.html';
      link.textContent = texto;
      if (link.pathname === location.pathname) {
        link.setAttribute('aria-current', 'page');
        grupo.open = true;
      }
      grupo.append(link);
    }
    bloco.append(grupo);
  }

  const desktop = matchMedia('(min-width: 1280px)');
  function posicionar() {
    if (desktop.matches) document.querySelector('.leitura nav').after(bloco);
    else document.querySelector('article').append(bloco);
  }
  posicionar();
  desktop.addEventListener('change', posicionar);
})();
