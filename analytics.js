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

  const inGuides = location.pathname.startsWith('/guias/');
  if (/^\/calculadora-taf(?:\/(?:index\.html)?)?$/.test(location.pathname)) {
    function trackTaf(event) {
      if (!event.isTrusted || !event.target.matches('#provas input, #sexo')) return;
      document.removeEventListener('input', trackTaf);
      gtag('event', 'uso_calculadora_taf');
    }
    document.addEventListener('input', trackTaf);
  }

  const lojas = new Map([
    ['meli.la', 'Mercado Livre'], ['www.amazon.com.br', 'Amazon'],
    ['shope.ee', 'Shopee'], ['shopee.com.br', 'Shopee'], ['s.shopee.com.br', 'Shopee']
  ]);

  document.addEventListener('click', (event) => {
    const control = event.target.closest('[data-event][data-uf], a[href]');
    if (!control) return;
    const { event: name, uf, destination, item, tier } = control.dataset;
    const link = event.target.closest('a[href]');
    const checkout = link?.hostname === 'pay.kiwify.com.br';
    const params = {
      uf: uf || document.body.dataset.uf || 'BR',
      cargo: control.dataset.cargo || document.body.dataset.cargo,
      destino: destination, item_id: item, faixa: tier
    };

    if (name === 'clique_bio') params.utm_source = control.dataset.utmSource;
    const loja = link?.relList.contains('sponsored') && lojas.get(link.hostname);
    if (loja) {
      const produto = link.querySelector('.prod-nome') || link.closest('tr')?.querySelector('td')
        || link.closest('li')?.querySelector('strong');
      const id = item || produto?.textContent.trim() || link.pathname.slice(1);
      gtag('event', 'clique_afiliado', {
        ...params, loja, destino: loja, item_id: id.slice(0, 100)
      });
    } else if (name && (uf || checkout) && (!checkout || name === 'clique_bio')) {
      gtag('event', name, params);
    }
    if (!link) return;
    const sample = link.pathname.endsWith('/Amostra_Gratis_Kit_Bombeiro_NorteiaLab_2027.pdf');
    const blogCta = inGuides && (checkout || sample || link.matches(
      '#abrir, #kit, .btn, .cta, .oferta, .oferta-link, .prod-card, [data-cta], .cta a, [href*="/calculadora-taf/"]'
    ));
    if (!checkout && !sample && !blogCta) return;

    const label = (link.getAttribute('aria-label') || link.textContent.trim() || item || link.pathname)
      .replace(/\s+/g, ' ').slice(0, 100);
    if (checkout) {
      gtag('event', 'click_kiwify', {
        ...params, destino: 'kiwify', label, item_id: item || link.pathname.slice(1)
      });
    }
    if (sample) gtag('event', 'click_amostra_gratis', { label });
    if (blogCta) gtag('event', 'click_blog_cta', { label, destino: link.pathname });
  });
})();
