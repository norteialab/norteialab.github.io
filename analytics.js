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
    const link = event.target.closest('[data-event][data-uf]');
    if (!link) return;
    gtag('event', link.dataset.event, {
      uf: link.dataset.uf,
      destino: link.dataset.destination,
      item_id: link.dataset.item,
      faixa: link.dataset.tier
    });
  });
})();
