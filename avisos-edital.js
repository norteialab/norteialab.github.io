async function tocarConfirmacao() {
  let audio;
  try {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    audio = new AudioContext();
    if (audio.state !== 'running') return;
    const inicio = audio.currentTime;
    const tom = audio.createOscillator();
    const volume = audio.createGain();
    tom.frequency.value = 880;
    volume.gain.setValueAtTime(0, inicio);
    volume.gain.linearRampToValueAtTime(0.045, inicio + 0.012);
    volume.gain.exponentialRampToValueAtTime(0.0001, inicio + 0.36);
    tom.connect(volume).connect(audio.destination);
    const fim = new Promise(resolve => { tom.onended = resolve; });
    tom.start(inicio);
    tom.stop(inicio + 0.38);
    await fim;
  } catch {
    // O navegador pode bloquear o áudio.
  } finally {
    if (audio) audio.close().catch(() => {});
  }
}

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
      if (/needs activation/i.test(result.message)) {
        exibirMensagem('Cadastro temporariamente indisponível. Tente novamente mais tarde.', true);
        return;
      }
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
    try {
      const mlData = new FormData();
      mlData.append('fields[email]', dados.email);
      mlData.append('ml-submit', '1');
      mlData.append('anticsrf', 'true');
      fetch('https://assets.mailerlite.com/jsonp/2887005/forms/207832885762196675/subscribe', {
        method: 'POST',
        mode: 'no-cors',
        body: mlData
      }).catch(() => {});
    } catch {}
    exibirMensagem('✅ Cadastro confirmado! Confira sua caixa de entrada (ou spam) para ver seu simulado grátis.');
    const foguete = document.createElement('span');
    foguete.className = 'alerta-foguete';
    foguete.setAttribute('aria-hidden', 'true');
    foguete.textContent = '🚀';
    msg.prepend(foguete, ' ');
    tocarConfirmacao();
    const uf = dados.uf_cargo.toUpperCase().match(/^(?:CBM-)?([A-Z]{2})(?:\s|$)/)?.[1];
    if (uf && typeof gtag === 'function') gtag('event', 'envio_alerta_uf', { uf });
    const link = document.createElement('a');
    link.href = uf ? `/obrigado/?uf=${uf}` : '/obrigado/';
    link.textContent = 'Acessar meu simulado grátis';
    msg.append(' ', link);
    aoConfirmar?.(dados);
  });
}

function montarAlerta(id, uf = '') {
  const bloco = document.getElementById(id);
  bloco.classList.add('alerta-cbm');
  bloco.innerHTML = `
    <h2>Alerta grátis do seu estado</h2>
    <p>Edital, banca, retificação e simulado novo do seu CBM — direto no seu e-mail. Sem spam.</p>
    <form id="${id}Form" method="post" action="https://formsubmit.co/ajax/contato.norteialab@gmail.com">
      <input type="hidden" name="_captcha" value="false">
      <input type="hidden" name="_subject" value="Alerta estadual NorteiaLab">
      <input type="email" name="email" placeholder="Seu e-mail" aria-label="Seu e-mail" autocomplete="email" required>
      <select name="uf_cargo" aria-label="Estado" required><option value="">UF</option></select>
      <button type="submit">Quero receber alertas</button>
    </form>
    <small>Grátis. Cancele quando quiser.</small>
    <p id="${id}Msg" role="status"></p>`;
  const select = bloco.querySelector('select');
  for (const sigla of 'AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO'.split(' ')) {
    select.add(new Option(sigla, sigla, uf === sigla, uf === sigla));
  }
  configurarAvisosEdital(id + 'Form', id + 'Msg');
}
