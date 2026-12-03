/* Chanak Foundation donation flow (4 steps). Vanilla JS, no dependencies.
   Funds: florida-pilot | tarragona | general. Metadata is created server-side (api/create-checkout-session).
   TODO-TRANSLATION: ko/fr UI strings not supplied by the owner are left in English on purpose. */
(function () {
  'use strict';
  var root = document.getElementById('donate-flow');
  if (!root) return;
  var LANG = (root.getAttribute('data-lang') || document.documentElement.lang || 'en').slice(0, 2);
  var EN = {
    s1: '1. Choose a fund', s2: '2. Choose an amount', s3: '3. Choose frequency', s4: '4. Payment',
    fl: 'Florida Community Pilot', flNote: 'Goal: $10,000 · first three months',
    ta: 'Light in Historic Tarragona, Spain', taNote: 'Goal: $50,000 · first year',
    ge: 'Where it is needed most', geNote: 'General fund of Chanak TrainUp Education, Inc.',
    other: 'Other amount', otherLabel: 'Other amount (USD, minimum $5)', once: 'One-time', monthly: 'Monthly',
    monthlyNote: 'Monthly gifts renew until you cancel; the link is in every receipt.',
    cover: 'I would like to add the processing fee so that 100% of my gift reaches the fund.',
    card: 'Give by card, Apple Pay or Google Pay', paypalNote: 'PayPal is available for one-time gifts.',
    pgf: 'Or give through PayPal Giving Fund', pgfNote: 'PayPal Giving Fund sends its own receipt.',
    summary: function (a, f, fr) { return 'Your gift: <strong>' + a + '</strong> ' + (fr ? 'every month' : 'one time') + ' to <strong>' + f + '</strong>.'; },
    total: function (t) { return 'Total with fee: <strong>' + t + '</strong>'; },
    err: 'We could not start the payment. Please try again or use another method.',
    badAmount: 'Please enter an amount of at least $5.',
    cancelled: 'Your payment was cancelled. No charge was made.',
    subscribed: 'Thank you! Please check your email to confirm your subscription.',
    legal: 'Gifts are made to Chanak TrainUp Education, Inc., a 501(c)(3) public charity (EIN 36-5154011). No goods or services are provided in exchange for your gift. Designated gifts are used for the chosen project; if it is fully funded or cannot proceed, funds go to the closest similar charitable purpose.',
    num: 'en-US'
  };
  var ES = {
    s1: '1. Elija un fondo', s2: '2. Elija un importe', s3: '3. Elija la frecuencia', s4: '4. Pago',
    fl: 'Florida Community Pilot', flNote: 'Meta: $10,000 · primeros tres meses',
    ta: 'Proyecto Luz en Tarragona, España', taNote: 'Meta: $50,000 · primer año',
    ge: 'Donde más se necesite', geNote: 'Fondo general de Chanak TrainUp Education, Inc.',
    other: 'Otra cantidad', otherLabel: 'Otra cantidad (USD, mínimo $5)', once: 'Única', monthly: 'Mensual',
    monthlyNote: 'Las donaciones mensuales se renuevan hasta que las cancele; el enlace está en cada recibo.',
    cover: 'Deseo añadir la comisión de procesamiento para que el 100 % de mi donación llegue al fondo.',
    card: 'Donar con tarjeta, Apple Pay o Google Pay', paypalNote: 'PayPal está disponible para donaciones únicas.',
    pgf: 'O done a través de PayPal Giving Fund', pgfNote: 'PayPal Giving Fund envía su propio recibo.',
    summary: function (a, f, fr) { return 'Su donación: <strong>' + a + '</strong> ' + (fr ? 'cada mes' : 'una vez') + ' para <strong>' + f + '</strong>.'; },
    total: function (t) { return 'Total con la comisión: <strong>' + t + '</strong>'; },
    err: 'No pudimos iniciar el pago. Inténtelo de nuevo o use otro método.',
    badAmount: 'Introduzca un importe de al menos $5.',
    cancelled: 'Su pago fue cancelado. No se realizó ningún cargo.',
    subscribed: '¡Gracias! Revise su correo para confirmar la suscripción.',
    legal: 'Las donaciones se hacen a Chanak TrainUp Education, Inc., organización pública sin fines de lucro 501(c)(3) (EIN 36-5154011). No se proporcionan bienes ni servicios a cambio de su donación. Las donaciones designadas se destinan al proyecto elegido; si ya está financiado o no puede realizarse, los fondos se destinan al fin benéfico similar más cercano.',
    num: 'es-ES'
  };
  // KO / FR: only strings supplied by the owner are translated; the rest stays English (TODO-TRANSLATION).
  var KO = Object.assign({}, EN, { ta: 'Light in Historic Tarragona, Spain', other: '직접 입력', card: '후원하기', num: 'ko-KR' });
  var FR = Object.assign({}, EN, { ta: 'Projet Lumière à Tarragone, Espagne', other: 'Autre montant', card: 'Donner', legal: 'Les dons sont faits à Chanak TrainUp Education, Inc. (501(c)(3), EIN 36-5154011). No goods or services are provided in exchange for your gift.', num: 'fr-FR' });
  var T = { en: EN, es: ES, ko: KO, fr: FR }[LANG] || EN;

  var FUNDS = {
    'florida-pilot': { amounts: [50, 150, 500, 1500, 2500, 5000], name: T.fl, note: T.flNote },
    tarragona: { amounts: [50, 250, 1000, 2500, 5000, 10000], name: T.ta, note: T.taNote },
    general: { amounts: [50, 150, 500, 1000], name: T.ge, note: T.geNote }
  };
  var PGF = 'https://www.paypal.com/us/fundraiser/charity/5860862';
  var LEGACY_STRIPE = 'https://buy.stripe.com/aFa3cwc3v59383ucoq67S06'; // existing Payment Link, used until Checkout keys are configured
  var q = new URLSearchParams(location.search);
  var state = {
    fund: FUNDS[q.get('fund')] ? q.get('fund') : 'florida-pilot',
    amount: Number(q.get('amount')) >= 5 ? Number(q.get('amount')) : null,
    frequency: 'once', cover: false, otherOpen: false
  };
  var cfg = { stripe: false, paypal: false };
  function fmt(n) { return new Intl.NumberFormat(T.num, { style: 'currency', currency: 'USD', currencyDisplay: 'narrowSymbol', maximumFractionDigits: n % 1 ? 2 : 0 }).format(n); }
  function el(h) { var d = document.createElement('div'); d.innerHTML = h.trim(); return d.firstChild; }
  function gross(a) { return Math.ceil(((a * 100) + 30) / (1 - 0.029)) / 100; }
  function total() { return state.cover ? gross(state.amount) : state.amount; }
  function defaultAmount() { var a = FUNDS[state.fund].amounts; return a[Math.min(2, a.length - 1)]; }
  if (!state.amount) state.amount = defaultAmount();

  var paypalLoaded = false, ppRendered = '';
  function render() {
    window.__donateFund = state.fund;
    var f = FUNDS[state.fund];
    var preset = f.amounts.indexOf(state.amount) > -1 && !state.otherOpen;
    var h = '';
    if (q.get('cancelled')) h += '<p class="df-msg" role="status">' + T.cancelled + '</p>';
    if (q.get('subscribed')) h += '<p class="df-msg" role="status">' + T.subscribed + '</p>';
    h += '<fieldset class="df-step"><legend>' + T.s1 + '</legend><div class="df-funds">';
    Object.keys(FUNDS).forEach(function (k) {
      h += '<label><input type="radio" name="df-fund" value="' + k + '"' + (k === state.fund ? ' checked' : '') + '><span><strong>' + FUNDS[k].name + '</strong><small>' + FUNDS[k].note + '</small></span></label>';
    });
    h += '</div></fieldset><fieldset class="df-step"><legend>' + T.s2 + '</legend><div class="df-amounts" role="group" aria-label="' + T.s2 + '">';
    f.amounts.forEach(function (a) { h += '<button type="button" data-a="' + a + '" aria-pressed="' + (preset && a === state.amount) + '">' + fmt(a) + '</button>'; });
    h += '<button type="button" data-other="1" aria-pressed="' + (!preset) + '">' + T.other + '</button></div>';
    if (!preset) h += '<label class="df-other">' + T.otherLabel + '<input type="number" min="5" step="1" inputmode="numeric" id="df-other" value="' + (state.amount || '') + '"></label>';
    h += '<label class="df-check"><input type="checkbox" id="df-cover"' + (state.cover ? ' checked' : '') + '><span>' + T.cover + '</span></label></fieldset>';
    h += '<fieldset class="df-step"><legend>' + T.s3 + '</legend><div class="df-freq"><label><input type="radio" name="df-freq" value="once"' + (state.frequency === 'once' ? ' checked' : '') + '><span>' + T.once + '</span></label><label><input type="radio" name="df-freq" value="monthly"' + (state.frequency === 'monthly' ? ' checked' : '') + '><span>' + T.monthly + '</span></label></div>';
    if (state.frequency === 'monthly') h += '<p class="df-small">' + T.monthlyNote + '</p>';
    h += '</fieldset><fieldset class="df-step"><legend>' + T.s4 + '</legend><div class="df-summary" aria-live="polite">' + T.summary(fmt(state.amount), f.name, state.frequency === 'monthly') + (state.cover ? '<br>' + T.total(fmt(total())) : '') + '</div>';
    h += '<p class="df-error" id="df-error" role="alert" hidden></p><div class="df-pay"><button type="button" class="btn btn-gold df-stripe" id="df-stripe">' + T.card + '</button>';
    h += '<div id="df-paypal" aria-label="PayPal"></div></div>';
    if (cfg.paypal && state.frequency === 'monthly') h += '<p class="df-small">' + T.paypalNote + '</p>';
    h += '<p class="df-pgf"><a href="' + PGF + '" target="_blank" rel="noopener">' + T.pgf + '</a><small> ' + T.pgfNote + '</small></p></fieldset>';
    h += '<p class="df-legal">' + T.legal + '</p>';
    root.innerHTML = h;
    bind(); mountPayPal();
  }
  function setError(m) { var e = document.getElementById('df-error'); if (e) { e.textContent = m || ''; e.hidden = !m; } }
  function valid() { if (!(state.amount >= 5 && state.amount <= 100000)) { setError(T.badAmount); return false; } setError(''); return true; }
  function track(label) { if (window.gtag) gtag('event', 'donate_click', { event_category: 'donation', event_label: label + '_' + state.fund, value: state.amount, currency: 'USD' }); }
  function bind() {
    root.querySelectorAll('input[name="df-fund"]').forEach(function (r) { r.addEventListener('change', function () { state.fund = r.value; state.otherOpen = false; state.amount = defaultAmount(); render(); }); });
    root.querySelectorAll('.df-amounts button').forEach(function (b) { b.addEventListener('click', function () {
      if (b.getAttribute('data-other')) { state.otherOpen = true; } else { state.otherOpen = false; state.amount = Number(b.getAttribute('data-a')); } render();
      if (state.otherOpen) { var o = document.getElementById('df-other'); if (o) o.focus(); } }); });
    var o = document.getElementById('df-other'); if (o) o.addEventListener('input', function () { state.amount = Number(o.value) || 0; var s = root.querySelector('.df-summary'); if (s) s.innerHTML = T.summary(fmt(state.amount || 0), FUNDS[state.fund].name, state.frequency === 'monthly') + (state.cover && state.amount ? '<br>' + T.total(fmt(total())) : ''); ppRendered = ''; });
    var c = document.getElementById('df-cover'); if (c) c.addEventListener('change', function () { state.cover = c.checked; render(); });
    root.querySelectorAll('input[name="df-freq"]').forEach(function (r) { r.addEventListener('change', function () { state.frequency = r.value; render(); }); });
    document.getElementById('df-stripe').addEventListener('click', startStripe);
  }
  function startStripe() {
    if (!valid()) return;
    track('stripe');
    if (!cfg.stripe) { // fallback to the existing Payment Link (amount is entered on the Stripe page); fund travels as client_reference_id
      window.location.href = LEGACY_STRIPE + '?client_reference_id=' + encodeURIComponent(state.fund); return;
    }
    var btn = document.getElementById('df-stripe'); btn.disabled = true;
    fetch('/api/create-checkout-session', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ fund: state.fund, amount: state.amount, frequency: state.frequency, coverFees: state.cover, locale: LANG }) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.url) throw new Error(j.error || 'err'); return j; }); })
      .then(function (j) { window.location.href = j.url; })
      .catch(function () { btn.disabled = false; setError(T.err); });
  }
  function mountPayPal() {
    var box = document.getElementById('df-paypal');
    if (!box || !cfg.paypal || state.frequency !== 'once' || !(state.amount >= 5)) return;
    var key = [state.fund, state.amount, state.cover].join('|'); if (key === ppRendered) return;
    var go = function () {
      if (!window.paypal) return; box.innerHTML = ''; ppRendered = key;
      window.paypal.Buttons({
        style: { layout: 'horizontal', color: 'gold', shape: 'rect', label: 'donate', height: 45 },
        createOrder: function () { track('paypal'); return fetch('/api/paypal-create-order', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ fund: state.fund, amount: state.amount, coverFees: state.cover, locale: LANG }) }).then(function (r) { return r.json(); }).then(function (j) { if (!j.id) throw new Error('order'); return j.id; }); },
        onApprove: function (d) { return fetch('/api/paypal-capture-order', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ orderId: d.orderID }) }).then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error('cap'); return j; }); }).then(function (j) { var p = root.getAttribute('data-thanks') || '/thank-you'; location.href = p + '?pp=1&fund=' + encodeURIComponent(j.fund) + '&amount=' + encodeURIComponent(j.amount); }).catch(function () { setError(T.err); }); },
        onError: function () { setError(T.err); }
      }).render('#df-paypal');
    };
    if (window.paypal) return go();
    if (paypalLoaded) return; paypalLoaded = true;
    var s = document.createElement('script'); s.src = 'https://www.paypal.com/sdk/js?client-id=' + encodeURIComponent(cfg.paypalClientId) + '&currency=USD&intent=capture&components=buttons'; s.onload = go; s.onerror = function () { paypalLoaded = false; }; document.head.appendChild(s);
  }
  render();
  fetch('/api/donate-config').then(function (r) { return r.ok ? r.json() : {}; }).then(function (c) { cfg = Object.assign(cfg, c || {}); render(); }).catch(function () {});
})();

/* Brevo newsletter form (double opt-in handled by /api/subscribe). */
(function () {
  var form = document.getElementById('sub-form'); if (!form) return;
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
