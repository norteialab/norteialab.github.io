(function () {
  try {
    const params = new URLSearchParams(window.location.search);
    if (params.get('ignorar_ga') === '1') localStorage.setItem('norteialab_ignore_ga', '1');
    if (params.get('ignorar_ga') === '0') localStorage.removeItem('norteialab_ignore_ga');
    if (localStorage.getItem('norteialab_ignore_ga') === '1' || navigator.webdriver) {
      window['ga-disable-G-L41RQBC4YR'] = true;
      window.gtag = function () {};
      return;
    }
  } catch (e) {}

  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  gtag('js', new Date());
  gtag('config', 'G-L41RQBC4YR');

  document.addEventListener('click', (event) => {
    const control = event.target.closest('[data-event][data-uf], a[href]');
    if (!control) return;
    const { event: name, uf, destination, item, tier } = control.dataset;
    const checkout = control instanceof HTMLAnchorElement
      && control.hostname === 'pay.kiwify.com.br';
    const params = { uf: uf || 'BR', destino: destination, item_id: item, faixa: tier };

    if (name === 'clique_bio') params.utm_source = control.dataset.utmSource;
    if (name === 'clique_afiliado') params.loja = destination;
    if (name && (uf || checkout) && name !== 'clique_checkout_kiwify') {
      gtag('event', name, params);
    }
    if (checkout) gtag('event', 'clique_checkout_kiwify', { ...params, destino: 'kiwify' });
  });
})();
