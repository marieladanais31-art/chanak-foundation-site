'use strict';
const L = require('../../api/_lib/donations');
const base = () => (process.env.PAYPAL_ENV === 'live' ? 'https://api-m.paypal.com' : 'https://api-m.sandbox.paypal.com');

async function token() {
  const id = process.env.PAYPAL_CLIENT_ID, sec = process.env.PAYPAL_CLIENT_SECRET;
  if (!id || !sec) throw L.httpError(503, 'PayPal is not configured');
  const r = await fetch(`${base()}/v1/oauth2/token`, {
    method: 'POST',
    headers: { Authorization: 'Basic ' + Buffer.from(`${id}:${sec}`).toString('base64'), 'Content-Type': 'application/x-www-form-urlencoded' },
    body: 'grant_type=client_credentials',
  });
  const j = await r.json();
  if (!r.ok) throw L.httpError(502, 'PayPal auth failed');
  return j.access_token;
}

async function api(method, path, body) {
  const t = await token();
  const r = await fetch(`${base()}${path}`, { method, headers: { Authorization: `Bearer ${t}`, 'Content-Type': 'application/json' }, body: body ? JSON.stringify(body) : undefined });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw L.httpError(r.status === 422 ? 422 : 502, (j && j.message) || 'PayPal error');
  return j;
}

function recordFromCapture(order, capture, meta) {
  const payer = order.payer || {};
  return {
    provider: 'paypal',
    source_id: capture.id,
    created_at: capture.create_time || new Date().toISOString(),
    amount_cents: Math.round(Number(capture.amount.value) * 100),
    currency: String(capture.amount.currency_code || 'USD').toLowerCase(),
    fund: L.FUNDS[meta.fund] ? meta.fund : 'general',
    locale: L.safeLocale(meta.locale),
    country: (payer.address && payer.address.country_code) || null,
    recurring: false,
    fee_covered: meta.fee_covered === 'true',
    email: payer.email_address || null,
  };
}

module.exports = { api, recordFromCapture, base };
