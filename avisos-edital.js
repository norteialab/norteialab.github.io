function configurarAvisosEdital(formId, msgId, aoConfirmar) {
  const form = document.getElementById(formId);
  const msg = document.getElementById(msgId);
  const button = form.querySelector('button[type="submit"]');
  const buttonLabel = button.textContent;

  function exibirMensagem(texto, erro = false) {
    msg.style.color = erro ? '#fca5a5' : '#86efac';
    msg.textContent = texto;
  }

  const origem = form.elements.origem;
  if (origem?.required) {
    origem.addEventListener('invalid', () => {
      exibirMensagem('Selecione onde você nos conheceu para receber os avisos.', true);
    });
    origem.addEventListener('change', () => exibirMensagem(''));
  }

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (button.disabled) return;

    const dados = Object.fromEntries(new FormData(form));
    dados.email = dados.email.trim();
    dados.uf_cargo = dados.uf_cargo.trim();
    if (!dados.uf_cargo) {
      exibirMensagem('Aguarde o carregamento dos dados do CBM ou informe qual CBM você acompanha.', true);
      return;
    }

    button.disabled = true;
    button.textContent = 'Enviando...';
    exibirMensagem('');
    try {
      const response = await fetch(form.action, {
        method: 'POST',
        headers: { Accept: 'application/json', 'Content-Type': 'application/json' },
        body: JSON.stringify(dados),
        signal: AbortSignal.timeout(15000)
      });
      if (!response.ok) throw new Error('Falha no envio');
      const result = await response.json();
      if (result.success !== true && result.success !== 'true') {
        throw new Error('Cadastro não confirmado');
      }
    } catch {
      exibirMensagem('Não foi possível confirmar o cadastro. Tente novamente.', true);
      return;
    } finally {
      button.disabled = false;
      button.textContent = buttonLabel;
    }

    form.reset();
    exibirMensagem('Cadastro confirmado! Você receberá os avisos deste CBM por e-mail.');
    const uf = dados.uf_cargo.toUpperCase().match(/^(?:CBM-)?([A-Z]{2})(?:\s|$)/)?.[1];
    if (uf && typeof gtag === 'function') gtag('event', 'envio_alerta_uf', { uf });
    const link = document.createElement('a');
    link.href = uf ? `/obrigado/?uf=${uf}` : '/obrigado/';
    link.textContent = 'Acessar meu simulado grátis';
    msg.append(' ', link);
    aoConfirmar?.(dados);
  });
}
