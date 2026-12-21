const questions = [
  {
    subject: 'Português', prompt: 'Em qual frase o acento grave indicativo de crase está correto?',
    choices: ['O resultado foi enviado à todos.', 'A equipe retornou à base ao anoitecer.', 'O treinamento começou à partir das oito.', 'As equipes chegaram à pé.'],
    correct: 1, reason: 'O verbo retornar admite a preposição “a”, e o substantivo feminino “base” admite o artigo “a”. A fusão produz “à base”.'
  },
  {
    subject: 'Português', prompt: 'Em “Embora o treino tenha sido adiado, a equipe permaneceu no centro”, qual relação a palavra “embora” estabelece?',
    choices: ['Causa', 'Finalidade', 'Conclusão', 'Concessão'],
    correct: 3, reason: '“Embora” introduz uma concessão. O adiamento poderia levar à saída da equipe, mas ela permaneceu no centro.'
  },
  {
    subject: 'Raciocínio lógico', prompt: 'Qual é a negação de “Todos os inscritos entregaram o documento”?',
    choices: ['Pelo menos um inscrito não entregou o documento.', 'Nenhum inscrito entregou o documento.', 'Todos os inscritos entregaram o documento fora do prazo.', 'Pelo menos um inscrito entregou o documento.'],
    correct: 0, reason: 'Para negar uma afirmação universal, basta afirmar que existe ao menos um contraexemplo.'
  },
  {
    subject: 'Raciocínio lógico', prompt: 'Um pátio tem quatro portões. Uma equipe entra por um portão e sai por outro. Quantos pares ordenados de entrada e saída existem?',
    choices: ['6', '8', '12', '16'],
    correct: 2, reason: 'São quatro escolhas para a entrada e três para a saída. Pelo princípio multiplicativo, 4 × 3 = 12.'
  },
  {
    subject: 'Matemática', prompt: 'Um reservatório de 240 litros está com 75% da capacidade. Após a retirada de 36 litros, qual porcentagem da capacidade resta?',
    choices: ['40%', '60%', '65%', '69%'],
    correct: 1, reason: '75% de 240 são 180 litros. Restam 180 − 36 = 144 litros. Como 144 ÷ 240 = 0,60, o reservatório fica com 60% da capacidade.'
  },
  {
    subject: 'Matemática', prompt: 'Em um mapa na escala 1:25.000, dois pontos distam 6 cm. Qual é a distância real?',
    choices: ['150 m', '250 m', '6 km', '1,5 km'],
    correct: 3, reason: 'Multiplique 6 cm por 25.000 para obter 150.000 cm. Como 100.000 cm equivalem a 1 km, a distância é 1,5 km.'
  },
  {
    subject: 'Física', prompt: 'Um móvel em linha reta passa de 2 m/s para 8 m/s em 3 s. Qual é a aceleração média?',
    choices: ['2 m/s²', '3 m/s²', '6 m/s²', '18 m/s²'],
    correct: 0, reason: 'A aceleração média é a variação da velocidade dividida pelo tempo. Neste caso, (8 − 2) ÷ 3 = 2 m/s².'
  },
  {
    subject: 'Física', prompt: 'Uma carga de 12 kg é elevada verticalmente por 2 m. Com g = 10 m/s², quanto aumenta sua energia potencial gravitacional?',
    choices: ['24 J', '60 J', '240 J', '1.200 J'],
    correct: 2, reason: 'Use ΔE = m × g × Δh. O produto 12 × 10 × 2 resulta em 240 joules.'
  },
  {
    subject: 'Direito Constitucional', prompt: 'Qual alternativa reúne apenas princípios expressos no caput do art. 37 da Constituição Federal?',
    choices: ['Hierarquia, disciplina, sigilo, publicidade e legalidade', 'Legalidade, impessoalidade, moralidade, publicidade e eficiência', 'Economia, proporcionalidade, urgência, eficiência e moralidade', 'Autonomia, contraditório, ampla defesa, legalidade e celeridade'],
    correct: 1, reason: 'O caput do art. 37 enumera legalidade, impessoalidade, moralidade, publicidade e eficiência.'
  },
  {
    subject: 'Direito Constitucional', prompt: 'De acordo com o art. 144, § 5º, da Constituição Federal, qual atividade é atribuída aos corpos de bombeiros militares, além das previstas em lei?',
    choices: ['Polícia judiciária da União', 'Polícia ostensiva', 'Patrulhamento ostensivo das rodovias federais', 'Execução de atividades de defesa civil'],
    correct: 3, reason: 'O § 5º atribui expressamente aos corpos de bombeiros militares a execução de atividades de defesa civil.'
  }
];

const questionList = select('questoes');
const score = select('placar');

function renderQuiz(cebraspe) {
  const items = cebraspe ? cebraspeQuestions : questions;
  let answered = 0;
  let correct = 0;
  const updateScore = () => {
    const errors = answered - correct;
    score.textContent = cebraspe
      ? `Acertos: ${correct} · Erros: ${errors} · Nota líquida: ${correct - errors} · Em branco: ${items.length - answered}`
      : `Acertos: ${correct} de ${items.length} · Respondidas: ${answered} de ${items.length}`;
  };
  questionList.replaceChildren();
  updateScore();
  for (const [index, question] of items.entries()) {
    const card = element('article', 'question panel-box');
    const answers = element('div', 'answers');
    const feedback = element('p', 'feedback');
    feedback.setAttribute('aria-live', 'polite');
    const choices = cebraspe ? ['Certo', 'Errado']
      : question.choices.map((choice, option) => `${String.fromCharCode(65 + option)}. ${choice}`);
    const buttons = choices.map((choice, option) => {
      const button = element('button', 'answer', choice);
      button.type = 'button';
      button.addEventListener('click', () => {
        if (button.getAttribute('aria-disabled') === 'true') return;
        answered += 1;
        const right = option === question.correct;
        correct += Number(right);
        buttons.forEach((answer) => {
          answer.setAttribute('aria-disabled', 'true');
          if (answer !== button) answer.tabIndex = -1;
        });
        button.classList.toggle('incorrect', !right);
        buttons[question.correct].classList.add('correct');
        const answer = cebraspe ? choices[question.correct] : String.fromCharCode(65 + question.correct);
        feedback.textContent = right ? `Correto. ${question.reason}` : `Resposta correta: ${answer}. ${question.reason}`;
        updateScore();
      });
      return button;
    });
    answers.append(...buttons);
    card.append(element('p', 'muted', question.subject),
      element('h3', '', `${index + 1}. ${question.prompt}`), answers, feedback);
    questionList.append(card);
  }
}

function mountQuiz(cebraspe) {
  select('refazer').addEventListener('click', () => {
    renderQuiz(cebraspe);
    questionList.querySelector('button').focus();
  });
  renderQuiz(cebraspe);
}
