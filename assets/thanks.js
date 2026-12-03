/* Thank-you pages: shows fund + amount (from Stripe session, no personal data). The Google Ads conversion stays INLINE in each thank-you HTML. */
(function () {
  var boxes = document.querySelectorAll('#gift-detail, .gift-detail'); var lang = (document.documentElement.lang || 'en').slice(0, 2);
  var N = { en: ['Where it is needed most', 'Florida Community Pilot', 'Light in Historic Tarragona, Spain', 'Your gift', 'monthly', 'one-time'],
            es: ['Donde más se necesite', 'Florida Community Pilot', 'Proyecto Luz en Tarragona, España', 'Su donación', 'mensual', 'única'] }[lang] ||
          ['Where it is needed most', 'Florida Community Pilot', 'Light in Historic Tarragona, Spain', 'Your gift', 'monthly', 'one-time']; // TODO-TRANSLATION (ko, fr)
  var loc = { en: 'en-US', es: 'es-ES', ko: 'ko-KR', fr: 'fr-FR' }[lang] || 'en-US';
  function show(fund, amount, recurring) {
    var name = fund === 'florida-pilot' ? N[1] : fund === 'tarragona' ? N[2] : N[0];
    boxes.forEach(function (box) { box.textContent = N[3] + ': ' + new Intl.NumberFormat(loc, { style: 'currency', currency: 'USD' }).format(amount) + ' (' + (recurring ? N[4] : N[5]) + ') · ' + name; });
  }
  var q = new URLSearchParams(location.search), sid = q.get('session_id');
  if (sid && /^cs_(test|live)_/.test(sid)) {
    fetch('/api/donation-summary?session_id=' + encodeURIComponent(sid)).then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) { if (j) { show(j.fund, j.amount, j.recurring); } });
  } else if (q.get('pp') === '1') { var a = Number(q.get('amount')) || 0; show(q.get('fund'), a, false); }
})();
