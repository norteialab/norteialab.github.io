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

const estadosAlerta = 'AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO'.split(' ');

function configurarAvisosEdital(formId, msgId, obterCargo) {
  const form = document.getElementById(formId);
  const msg = document.getElementById(msgId);
  const button = form.querySelector('button[type="submit"]');
  const buttonLabel = button.textContent;

  function exibirMensagem(texto, erro = false) {
    msg.style.color = erro ? '#fca5a5' : '#86efac';
    msg.textContent = texto;
  }

  let iniciou = false;
  function registrarInicio() {
    if (iniciou || typeof gtag !== 'function') return;
    iniciou = true;
    gtag('event', 'form_start', { form_id: formId });
  }
  form.addEventListener('input', registrarInicio);

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (button.disabled) return;

    registrarInicio();
    const dados = new FormData(form);
    const uf = dados.get('fields[uf_cargo]');
    if (!estadosAlerta.includes(uf)) {
      exibirMensagem('Aguarde o carregamento dos dados do CBM ou informe qual CBM você acompanha.', true);
      return;
    }

    // Capture a seleção antes do envio. O cargo pode mudar enquanto a resposta chega.
    const cargo = obterCargo?.();
    const perfil = { praca: 'Praça (Soldado)', oficial: 'Oficial (CFO)' };
    dados.set('fields[uf_cargo]', `CBM-${uf} - ${perfil[cargo] || 'Cargo não informado'}`);
    const origem = dados.get('fields[origem]');
    if (!origem) dados.delete('fields[origem]');

    button.disabled = true;
    button.textContent = 'Enviando...';
    exibirMensagem('');
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    try {
      const response = await fetch(form.action, {
        method: 'POST',
        body: new URLSearchParams(dados),
        credentials: 'omit',
        referrerPolicy: 'no-referrer',
        redirect: 'error',
        keepalive: true,
        signal: controller.signal
      });
      if (!response.ok) throw new Error('Falha no envio');
      const result = await response.json();
      if (result.success !== true) throw new Error('Cadastro não confirmado');
    } catch {
      exibirMensagem('Não foi possível confirmar o cadastro. Tente novamente.', true);
      return;
    } finally {
      clearTimeout(timeout);
      button.disabled = false;
      button.textContent = buttonLabel;
    }

    form.reset();
    iniciou = false;
    exibirMensagem('✅ Cadastro confirmado! Confira sua caixa de entrada (ou spam) para ver seu simulado grátis.');
    const foguete = document.createElement('span');
    foguete.className = 'alerta-foguete';
    foguete.setAttribute('aria-hidden', 'true');
    foguete.textContent = '🚀';
    msg.prepend(foguete, ' ');
    tocarConfirmacao();
    if (typeof gtag === 'function') {
      const detalhes = { form_id: formId, uf, cargo: cargo || 'nao_informado' };
      if (origem) detalhes.origem_self_attribution = origem;
      gtag('event', 'generate_lead', detalhes);
    }
    const params = new URLSearchParams({ uf });
    if (cargo) params.set('cargo', cargo);
    const link = document.createElement('a');
    link.href = `/obrigado/?${params}`;
    link.textContent = 'Acessar meu simulado grátis';
    msg.append(' ', link);
  });
}

function montarAlerta(id, uf = '', obterCargo) {
  const bloco = document.getElementById(id);
  bloco.classList.add('alerta-cbm');
  bloco.innerHTML = `
    <h2>Alerta grátis do seu estado</h2>
    <p>Edital, banca, retificação e simulado novo do seu CBM — direto no seu e-mail. Sem spam.</p>
    <form id="${id}Form" method="post" action="https://assets.mailerlite.com/jsonp/2887005/forms/207832885762196675/subscribe">
      <input type="hidden" name="anticsrf" value="true">
      <input type="hidden" name="ml-submit" value="1">
      <input type="email" name="fields[email]" placeholder="Seu e-mail" aria-label="Seu e-mail" autocomplete="email" required>
      <select name="fields[uf_cargo]" aria-label="Estado" required><option value="">Seu estado</option></select>
      <button type="submit">Quero receber alertas</button>
    </form>
    <small>Ao se cadastrar, você aceita receber avisos por e-mail via MailerLite. Cancele quando quiser. <a href="/politica-de-privacidade.html#alertas">Privacidade</a></small>
    <p id="${id}Msg" role="status"></p>`;
  const select = bloco.querySelector('select');
  for (const sigla of estadosAlerta) {
    select.add(new Option(sigla, sigla, uf === sigla, uf === sigla));
  }
  configurarAvisosEdital(id + 'Form', id + 'Msg', obterCargo);
}
