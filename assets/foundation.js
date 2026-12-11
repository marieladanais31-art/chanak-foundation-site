'use strict';

const menuButton = document.querySelector('.menu-toggle');
const navigation = document.querySelector('#main-nav');
const narrow = matchMedia('(max-width: 1000px)');
function setMenu(open) {
  menuButton.hidden = !narrow.matches;
  menuButton.setAttribute('aria-expanded', String(narrow.matches && open));
  navigation.hidden = narrow.matches && !open;
}
if (menuButton && navigation) {
  setMenu(false);
  menuButton.addEventListener('click', () => setMenu(menuButton.getAttribute('aria-expanded') !== 'true'));
  narrow.addEventListener('change', () => setMenu(false));
  navigation.addEventListener('keydown', event => {
    if (event.key === 'Escape' && narrow.matches) {
      setMenu(false);
      menuButton.focus();
    }
  });
}

const adsId = 'AW-18109980849';
const consentKey = 'foundation-measurement-v1';
const privacyDialog = document.querySelector('#privacy-choices');
let choice = '';
let measurementStarted = false;
const page = document.body.dataset.page;
const confirmationKind = page === 'thanks' ? 'donation' : page === 'confirmed' ? 'subscription' : null;
const queryName = confirmationKind === 'donation' ? 'session_id' : 'doi';
const pageUrl = new URL(location.href);
const confirmationId = confirmationKind && pageUrl.searchParams.get(queryName);
if (confirmationId) {
  pageUrl.searchParams.delete(queryName);
  history.replaceState(history.state, '', pageUrl);
}
try { choice = localStorage.getItem(consentKey) || ''; } catch { /* Optional storage. */ }

function startMeasurement() {
  if (measurementStarted || choice !== 'granted') return;
  measurementStarted = true;
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  window.gtag('consent', 'default', { ad_storage: 'granted', analytics_storage: 'granted', ad_user_data: 'denied', ad_personalization: 'denied' });
  window.gtag('js', new Date());
  window.gtag('config', adsId, { allow_ad_personalization_signals: false });
  const script = document.createElement('script');
  script.async = true;
  script.src = `https://www.googletagmanager.com/gtag/js?id=${adsId}`;
  document.head.appendChild(script);
}

async function verifyEvent() {
  if (choice !== 'granted' || !confirmationKind || !confirmationId) return;
  const kind = confirmationKind;
  const id = confirmationId;
  try {
    const result = await fetch('/api/verify-confirmation', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ kind, ...(kind === 'donation' ? { id } : { token: id }) }),
    }).then(response => response.json());
    if (!result.verified || choice !== 'granted') return;
    const seen = `foundation-event-${kind}-${result.id}`;
    if (localStorage.getItem(seen)) return;
    localStorage.setItem(seen, '1');
    if (kind === 'donation') window.gtag('event', 'conversion', { send_to: `${adsId}/OJC0CI7GvqQdELHBwbtD`, transaction_id: result.id, value: result.value, currency: result.currency });
    else window.gtag('event', 'foundation_newsletter_confirmed', { event_id: result.id });
  } catch { /* Tracking must not interrupt confirmation or donation. */ }
}

document.querySelector('[data-privacy-open]')?.addEventListener('click', () => privacyDialog.showModal());
privacyDialog?.querySelectorAll('[data-choice]').forEach(button => button.addEventListener('click', () => {
  choice = button.dataset.choice;
  try { localStorage.setItem(consentKey, choice); } catch { /* Optional storage. */ }
  if (choice === 'granted') { startMeasurement(); void verifyEvent(); }
  else if (measurementStarted) window.gtag('consent', 'update', { ad_storage: 'denied', analytics_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
}));
if (choice === 'granted') { startMeasurement(); void verifyEvent(); }
else if (!choice) privacyDialog?.show();

const form = document.querySelector('form[action="/api/subscribe"]');
if (form) {
  const button = form.querySelector('button');
  const status = form.querySelector('p[role="status"]');
  fetch('/api/subscribe').then(response => response.json()).then(data => {
    button.disabled = !data.enabled;
    if (!data.enabled) status.textContent = form.dataset.disabled;
  }).catch(() => { status.textContent = form.dataset.disabled; });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    button.disabled = true;
    const data = Object.fromEntries(new FormData(form));
    data.consent = form.elements.consent.checked;
    try {
      const response = await fetch(form.action, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
      if (!response.ok || !(await response.json()).ok) throw new Error('Rejected');
      status.textContent = form.dataset.pending;
      form.reset();
    } catch { status.textContent = form.dataset.failure; }
    finally { button.disabled = false; }
  });
}

const stateSelect = document.querySelector('select[name="state_code"]');
if (stateSelect) {
  const showState = id => {
    const known = [...stateSelect.options].some(option => option.value === id && id);
    document.querySelectorAll('[data-state-card]').forEach(card => { card.hidden = known && card.dataset.stateCard !== id; });
    const all = document.querySelector('[data-all-states]');
    if (all) all.hidden = !known;
    return known;
  };
  const requested = new URL(location.href).searchParams.get('estado');
  if (requested && showState(requested)) {
    stateSelect.value = requested;
    const heading = document.querySelector('.hero h1');
    if (heading) heading.textContent += ` · ${stateSelect.selectedOptions[0].textContent}`;
  }
  stateSelect.addEventListener('change', () => showState(stateSelect.value));
}

document.querySelectorAll('form[data-interest]').forEach(form => {
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const button = form.querySelector('button');
    const status = form.querySelector('[role="status"]');
    const fields = Object.fromEntries(new FormData(form));
    const audience = form.dataset.interest;
    const source = new URL(location.pathname, location.origin);
    if (fields.state_code) source.searchParams.set('estado', fields.state_code);
    source.searchParams.set('interest', audience);
    button.disabled = true;
    status.textContent = '';
    try {
      const result = await fetch(form.action, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...fields,
          state_code: fields.state_code || 'florida',
          preferred_language: fields.locale,
          consent_given: form.elements.consent_given.checked,
          source_url: source.href,
        }),
      });
      const inquiry = await result.json();
      if (!result.ok || !inquiry.success) throw new Error('Inquiry delivery failed');
      form.reset();
      status.textContent = form.dataset.received;
      if (choice === 'granted' && window.gtag) {
        if (audience === 'families') {
          window.gtag('event', 'conversion', {
            send_to: `${adsId}/P_ijCL2Z3bAcELHBwbtD`,
            transaction_id: inquiry.inquiry_id,
          });
        } else {
          window.gtag('event', 'foundation_host_inquiry', { event_id: inquiry.inquiry_id });
        }
      }
    } catch {
      status.textContent = form.dataset.failure;
    } finally {
      button.disabled = false;
    }
  });
});
