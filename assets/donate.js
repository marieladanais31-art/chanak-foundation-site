/* Chanak Foundation donation page. Uses the existing Stripe Payment Link and PayPal Giving Fund link (no API keys needed).
   Funds: florida-pilot | tarragona | general. The fund travels to Stripe as client_reference_id.
   TODO-TRANSLATION: ko/fr strings not supplied by the owner stay in English on purpose. */
(function () {
  'use strict';
  var root = document.getElementById('donate-flow');
  if (root) {
    var LANG = (root.getAttribute('data-lang') || document.documentElement.lang || 'en').slice(0, 2);
    var EN = {
      s1: '1. Choose a fund', s2: '2. Choose a suggested amount', s3: '3. Give',
      fl: 'Florida Community Pilot', flNote: 'Goal: $10,000 · first three months',
      ta: 'Light in Historic Tarragona, Spain', taNote: 'Goal: $50,000 · first year',
      ge: 'Where it is needed most', geNote: 'General fund of Chanak TrainUp Education, Inc.',
      other: 'Other amount', otherNote: 'You can enter any amount on the secure payment page.',
      stripe: 'Give securely with Stripe', pgf: 'Give through PayPal Giving Fund',
      stripeNote: 'Stripe accepts cards, Apple Pay and Google Pay. Chanak TrainUp Education, Inc. issues your receipt.',
      pgfNote: 'PayPal Giving Fund issues its own receipt. It does not record the fund you chose here.',
      summary: function (a, f) { return 'Suggested gift: <strong>' + a + '</strong> for <strong>' + f + '</strong>. Please enter this amount on the secure payment page.'; },
      summaryOther: function (f) { return 'Your gift for <strong>' + f + '</strong>. Please enter any amount on the secure payment page.'; },
      cancelled: 'Your payment was cancelled. No charge was made.',
      subscribed: 'Thank you! Please check your email to confirm your subscription.',
      legal: 'Gifts are made to Chanak TrainUp Education, Inc., a 501(c)(3) public charity (EIN 36-5154011). No goods or services are provided in exchange for your gift. Designated gifts are used for the chosen project; if it is fully funded or cannot proceed, funds go to the closest similar charitable purpose.',
      num: 'en-US'
    };
    var ES = {
      s1: '1. Elija un fondo', s2: '2. Elija un importe sugerido', s3: '3. Done',
      fl: 'Florida Community Pilot', flNote: 'Meta: $10,000 · primeros tres meses',
      ta: 'Proyecto Luz en Tarragona, España', taNote: 'Meta: $50,000 · primer año',
      ge: 'Donde más se necesite', geNote: 'Fondo general de Chanak TrainUp Education, Inc.',
      other: 'Otra cantidad', otherNote: 'Puede escribir cualquier importe en la página de pago segura.',
      stripe: 'Donar de forma segura con Stripe', pgf: 'Donar con PayPal Giving Fund',
      stripeNote: 'Stripe acepta tarjetas, Apple Pay y Google Pay. Chanak TrainUp Education, Inc. emite su recibo.',
      pgfNote: 'PayPal Giving Fund emite su propio recibo. No registra el fondo que eligió aquí.',
      summary: function (a, f) { return 'Donación sugerida: <strong>' + a + '</strong> para <strong>' + f + '</strong>. Escriba este importe en la página de pago segura.'; },
      summaryOther: function (f) { return 'Su donación para <strong>' + f + '</strong>. Escriba cualquier importe en la página de pago segura.'; },
      cancelled: 'Su pago fue cancelado. No se realizó ningún cargo.',
      subscribed: '¡Gracias! Revise su correo para confirmar la suscripción.',
      legal: 'Las donaciones se hacen a Chanak TrainUp Education, Inc., organización pública sin fines de lucro 501(c)(3) (EIN 36-5154011). No se proporcionan bienes ni servicios a cambio de su donación. Las donaciones designadas se destinan al proyecto elegido; si ya está financiado o no puede realizarse, los fondos se destinan al fin benéfico similar más cercano.',
      num: 'es-ES'
    };
    // KO / FR: only strings supplied by the owner are translated; the rest stays English (TODO-TRANSLATION).
    var KO = Object.assign({}, EN, { other: '직접 입력', stripe: '후원하기', num: 'ko-KR' });
    var FR = Object.assign({}, EN, { ta: 'Projet Lumière à Tarragone, Espagne', other: 'Autre montant', stripe: 'Donner', num: 'fr-FR',
      legal: 'Les dons sont faits à Chanak TrainUp Education, Inc. (501(c)(3), EIN 36-5154011). No goods or services are provided in exchange for your gift.' });
    var T = { en: EN, es: ES, ko: KO, fr: FR }[LANG] || EN;
    var FUNDS = {
      'florida-pilot': { amounts: [50, 150, 500, 1500, 2500, 5000], name: T.fl, note: T.flNote },
      tarragona: { amounts: [50, 250, 1000, 2500, 5000, 10000], name: T.ta, note: T.taNote },
      general: { amounts: [50, 150, 500, 1000], name: T.ge, note: T.geNote }
    };
    var PGF = 'https://www.paypal.com/us/fundraiser/charity/5860862';
    var STRIPE = 'https://buy.stripe.com/aFa3cwc3v59383ucoq67S06';
    var q = new URLSearchParams(location.search);
    var state = { fund: FUNDS[q.get('fund')] ? q.get('fund') : 'florida-pilot', amount: Number(q.get('amount')) >= 5 ? Number(q.get('amount')) : null, other: false };
    function defaultAmount() { var a = FUNDS[state.fund].amounts; return a[Math.min(2, a.length - 1)]; }
    if (!state.amount) state.amount = defaultAmount();
    function fmt(n) { return new Intl.NumberFormat(T.num, { style: 'currency', currency: 'USD', currencyDisplay: 'narrowSymbol', maximumFractionDigits: 0 }).format(n); }
    function track(label) { if (window.gtag) gtag('event', 'donate_click', { event_category: 'donation', event_label: label + '_' + state.fund, value: state.other ? undefined : state.amount, currency: 'USD' }); }
    function render() {
      window.__donateFund = state.fund;
      var f = FUNDS[state.fund], h = '';
      if (q.get('cancelled')) h += '<p class="df-msg" role="status">' + T.cancelled + '</p>';
      if (q.get('subscribed')) h += '<p class="df-msg" role="status">' + T.subscribed + '</p>';
      h += '<fieldset class="df-step"><legend>' + T.s1 + '</legend><div class="df-funds">';
      Object.keys(FUNDS).forEach(function (k) { h += '<label><input type="radio" name="df-fund" value="' + k + '"' + (k === state.fund ? ' checked' : '') + '><span><strong>' + FUNDS[k].name + '</strong><small>' + FUNDS[k].note + '</small></span></label>'; });
      h += '</div></fieldset><fieldset class="df-step"><legend>' + T.s2 + '</legend><div class="df-amounts" role="group" aria-label="' + T.s2 + '">';
      f.amounts.forEach(function (a) { h += '<button type="button" data-a="' + a + '" aria-pressed="' + (!state.other && a === state.amount) + '">' + fmt(a) + '</button>'; });
      h += '<button type="button" data-other="1" aria-pressed="' + state.other + '">' + T.other + '</button></div>';
      if (state.other) h += '<p class="df-small">' + T.otherNote + '</p>';
      h += '</fieldset><fieldset class="df-step"><legend>' + T.s3 + '</legend><div class="df-summary" aria-live="polite">' + (state.other ? T.summaryOther(f.name) : T.summary(fmt(state.amount), f.name)) + '</div>';
      h += '<div class="df-pay"><a class="btn btn-gold df-stripe" id="df-stripe" href="' + STRIPE + '?client_reference_id=' + encodeURIComponent(state.fund) + '" target="_blank" rel="noopener noreferrer">' + T.stripe + '</a>';
      h += '<a class="btn btn-secondary df-stripe" id="df-pgf" href="' + PGF + '" target="_blank" rel="noopener">' + T.pgf + '</a></div>';
      h += '<p class="df-small">' + T.stripeNote + '</p><p class="df-small">' + T.pgfNote + '</p></fieldset><p class="df-legal">' + T.legal + '</p>';
      root.innerHTML = h; bind();
    }
    function bind() {
      root.querySelectorAll('input[name="df-fund"]').forEach(function (r) { r.addEventListener('change', function () { state.fund = r.value; state.other = false; state.amount = defaultAmount(); render(); }); });
      root.querySelectorAll('.df-amounts button').forEach(function (b) { b.addEventListener('click', function () { if (b.getAttribute('data-other')) { state.other = true; } else { state.other = false; state.amount = Number(b.getAttribute('data-a')); } render(); }); });
      document.getElementById('df-stripe').addEventListener('click', function () { track('stripe'); });
      document.getElementById('df-pgf').addEventListener('click', function () { track('paypal_giving_fund'); });
    }
    render();
  }
})();

/* Newsletter form (Brevo double opt-in via /api/subscribe). The form stays hidden until the server says it is configured. */
(function () {
  var form = document.getElementById('sub-form'); if (!form) return;
  var wrap = document.getElementById('stay-in-touch'); var section = form.closest('section') || wrap;
  var holder = wrap || form;
  if (holder) holder.hidden = true;
  fetch('/api/subscribe').then(function (r) { return r.ok ? r.json() : { enabled: false }; }).then(function (j) { if (j && j.enabled && holder) holder.hidden = false; }).catch(function () {});
  var msg = document.getElementById('sub-msg');
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var d = new FormData(form);
    var body = { name: d.get('name'), email: d.get('email'), organization: d.get('organization'), interest: d.get('interest'), consent: d.get('consent') === 'on', website_hp: d.get('website_hp'), locale: form.getAttribute('data-lang') || 'en', fund: form.getAttribute('data-fund') || window.__donateFund || undefined };
    var btn = form.querySelector('button[type=submit]'); btn.disabled = true;
    fetch('/api/subscribe', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
      .then(function (x) { msg.textContent = x.ok ? form.getAttribute('data-ok') : (x.j.error || form.getAttribute('data-err')); if (x.ok) form.reset(); })
      .catch(function () { msg.textContent = form.getAttribute('data-err'); })
      .then(function () { btn.disabled = false; });
  });
})();
