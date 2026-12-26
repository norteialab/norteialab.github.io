(() => {
  const barra = document.querySelector('.compartilhar');
  const url = document.querySelector('link[rel="canonical"]').href;
  const title = document.querySelector('h1').textContent;
  const aviso = barra.querySelector('output');
  barra.querySelector('a').href = 'https://wa.me/?text=' + encodeURIComponent(title + ' ' + url);

  async function copiar(mensagem) {
    try {
      await navigator.clipboard.writeText(url);
      aviso.textContent = mensagem;
    } catch {
      window.prompt('Copie o link do guia', url);
    }
  }

  barra.querySelector('[data-story]').addEventListener('click', async () => {
    aviso.textContent = '';
    if (navigator.share) {
      try {
        await navigator.share({ title, url });
        return;
      } catch (erro) {
        if (erro.name === 'AbortError') return;
      }
    }
    copiar('Link copiado! Cole no adesivo de link do Story no Instagram.');
  });
  barra.querySelector('[data-tiktok]').addEventListener('click', () => {
    copiar('Link copiado! Cole no TikTok ou envie a um amigo.');
  });
})();
