window.dataLayer = window.dataLayer || [];
function gtag() { window.dataLayer.push(arguments); }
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
