const cebraspeQuestions = [
  {
    subject: 'Língua Portuguesa',
    prompt: 'Em “Ainda que a vistoria termine cedo, o relatório será entregue amanhã”, a oração inicial expressa concessão.',
    correct: 0,
    reason: '“Ainda que” equivale a “embora” nesse contexto. O fim antecipado da vistoria poderia sugerir uma entrega mais cedo, mas a oração principal mantém a previsão de entrega para amanhã. Essa relação é concessiva.'
  },
  {
    subject: 'Língua Portuguesa',
    prompt: 'Na frase “Fazem três semanas que a biblioteca reabriu”, o plural de “fazem” é exigido pela expressão “três semanas”.',
    correct: 1,
    reason: 'Quando indica tempo decorrido, “fazer” é impessoal e fica na terceira pessoa do singular. “Três semanas” indica o intervalo de tempo. A forma adequada é “Faz três semanas que a biblioteca reabriu”.'
  },
  {
    subject: 'Língua Portuguesa',
    prompt: 'Em “As anotações a que o relatório se refere foram revisadas”, o “a” antes de “que” deve receber acento grave.',
    correct: 1,
    reason: 'O verbo pronominal “referir-se” pede a preposição “a”. Nessa construção, ela vem antes do pronome relativo “que”, sem artigo feminino para formar a crase. Basta escrever “a que o relatório se refere”.'
  },
  {
    subject: 'Matemática',
    prompt: 'Um material de R$ 250 que sofre aumento de 20% e, em seguida, desconto de 20% sobre o novo valor passa a custar R$ 240.',
    correct: 0,
    reason: 'O aumento leva o preço a 250 × 1,20 = R$ 300. O desconto é calculado sobre R$ 300, portanto vale R$ 60. O preço final é R$ 240. Percentuais iguais e de sentidos opostos incidem aqui sobre bases diferentes.'
  },
  {
    subject: 'Raciocínio Lógico',
    prompt: 'A negação de “Se o arquivo foi enviado, então o protocolo foi emitido” é “O arquivo foi enviado e o protocolo não foi emitido”.',
    correct: 0,
    reason: 'Para uma implicação P → Q ser falsa, P precisa ser verdadeira e Q precisa ser falsa. Essa é a situação em que a primeira condição ocorre e a consequência prometida falha. Em símbolos, a negação é P ∧ ¬Q.'
  },
  {
    subject: 'Raciocínio Lógico',
    prompt: 'Em uma caixa com três fichas verdes e duas azuis, a probabilidade de tirar duas verdes em duas retiradas sem reposição é de 9/25.',
    correct: 1,
    reason: 'A primeira retirada tem chance 3/5 de dar verde. Se isso ocorrer, sobram duas fichas verdes entre quatro fichas, e a chance da segunda passa a 2/4. O produto é 3/10. O resultado 9/25 supõe reposição.'
  },
  {
    subject: 'Noções de Informática',
    prompt: 'Em uma planilha com a fórmula =B2*$C$1 em D2, copiar D2 uma linha para baixo produz =B3*$C$1.',
    correct: 0,
    reason: 'B2 é uma referência relativa e acompanha o deslocamento de uma linha, tornando-se B3. Os cifrões de $C$1 fixam a coluna C e a linha 1, mantendo a referência original na cópia.'
  },
  {
    subject: 'Noções de Informática',
    prompt: 'Sincronizar uma pasta com a nuvem, por si só, garante recuperar um arquivo apagado em qualquer data.',
    correct: 1,
    reason: 'A sincronização pode propagar a exclusão para a cópia na nuvem. A recuperação pode depender de lixeira, histórico de versões e prazos de retenção. Uma cópia de segurança separada, com restauração testada, ajuda a proteger arquivos desse tipo de perda.'
  },
  {
    subject: 'Física',
    prompt: 'Ao dobrar a profundidade em água uniforme e em repouso, dobra-se a pressão manométrica devida à coluna de água.',
    correct: 0,
    reason: 'A contribuição da coluna líquida é p = ρgh. Com densidade ρ e gravidade g constantes, p varia diretamente com a profundidade h. A pressão absoluta soma a pressão na superfície, de modo que ela segue outra relação.'
  },
  {
    subject: 'Física',
    prompt: 'Dois corpos com a mesma massa que recebem a mesma quantidade de calor, sem perdas nem mudança de fase, sempre apresentam a mesma variação de temperatura.',
    correct: 1,
    reason: 'No modelo de calor sensível, Q = mcΔT, em que c é o calor específico. Mesmo com Q e m iguais, um material com calor específico maior aquece menos. É preciso conhecer c para comparar as variações.'
  },
  {
    subject: 'Química',
    prompt: 'Uma solução preparada com 12 g de soluto e volume final de 400 mL tem concentração comum de 30 g/L.',
    correct: 0,
    reason: 'A concentração comum é a massa de soluto dividida pelo volume final da solução. Converta 400 mL para 0,400 L e calcule 12 ÷ 0,400 = 30 g/L.'
  },
  {
    subject: 'Química',
    prompt: 'Para balancear a equação H₂ + O₂ → H₂O, pode-se trocar a fórmula H₂O por H₂O₂ mantendo os coeficientes iguais a 1.',
    correct: 1,
    reason: 'Trocar o índice da fórmula altera a identidade do produto. H₂O₂ é peróxido de hidrogênio. Para conservar átomos e manter a água como produto, ajuste os coeficientes para 2 H₂ + O₂ → 2 H₂O.'
  },
  {
    subject: 'Direito Constitucional',
    prompt: 'A Constituição Federal exige autorização do Estado para criar uma associação civil voltada a fins lícitos.',
    correct: 1,
    reason: 'O art. 5º, XVIII, estabelece que a criação de associações independe de autorização. O inciso XVII protege a associação para fins lícitos e veda a de caráter paramilitar. A distinção é entre liberdade de criação e limites constitucionais à finalidade.'
  },
  {
    subject: 'História de Alagoas · Complemento',
    prompt: 'A Serra da Barriga, em União dos Palmares, preserva a memória do Quilombo dos Palmares e da resistência à escravidão.',
    correct: 0,
    reason: 'O Iphan localiza o sítio arqueológico do Quilombo dos Palmares na Serra da Barriga. A associação entre o local, União dos Palmares e a formação de comunidades livres ajuda a situar Palmares como parte da história da resistência à escravidão.'
  },
  {
    subject: 'Geografia de Alagoas · Complemento',
    prompt: 'No baixo curso, o Rio São Francisco separa Alagoas de Pernambuco até chegar ao Oceano Atlântico.',
    correct: 1,
    reason: 'No trecho próximo à foz, o Rio São Francisco separa Alagoas de Sergipe. Penedo e Piaçabuçu ficam no lado alagoano. Pernambuco faz divisa terrestre ao norte de Alagoas.'
  }
];
