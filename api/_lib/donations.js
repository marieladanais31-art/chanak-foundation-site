'use strict';
/**
 * Shared helpers for the donation flow (Stripe, PayPal, Supabase, Resend, Brevo).
 * No third-party dependencies: only Node built-ins and fetch (Node 18+).
 * Secrets are read ONLY from environment variables (see .env.example).
 */
const crypto = require('crypto');

const ENTITY = {
  name: 'Chanak TrainUp Education, Inc.',
  ein: '36-5154011',
  status: '501(c)(3) Public Charity',
};

const FUNDS = {
  'florida-pilot': {
    amounts: [50, 150, 500, 1500, 2500, 5000],
    names: { en: 'Florida Community Pilot', es: 'Florida Community Pilot', ko: 'Florida Community Pilot', fr: 'Florida Community Pilot' },
  },
  tarragona: {
    amounts: [50, 250, 1000, 2500, 5000, 10000],
    names: { en: 'Light in Historic Tarragona, Spain', es: 'Proyecto Luz en Tarragona, España', ko: 'Light in Historic Tarragona, Spain', fr: 'Projet Lumière à Tarragone, Espagne' }, // TODO-NATIVE-REVIEW (ko, fr)
  },
  general: {
    amounts: [50, 150, 500, 1000],
    names: { en: 'Where it is needed most', es: 'Donde más se necesite', ko: 'Where it is needed most', fr: 'Là où le besoin est le plus grand' }, // TODO-TRANSLATION (ko), TODO-NATIVE-REVIEW (fr)
  },
};

const LOCALES = ['en', 'es', 'ko', 'fr'];
const MIN_AMOUNT = 5;      // USD
const MAX_AMOUNT = 100000; // USD
const PATHS = {
  donate: { en: '/donate', es: '/es/donate', ko: '/ko/donate', fr: '/fr/donate' },
  thanks: { en: '/thank-you', es: '/es/gracias', ko: '/ko/thank-you', fr: '/fr/merci' },
  subscribed: { en: '/subscription-confirmed', es: '/es/suscripcion-confirmada', ko: '/ko/subscription-confirmed', fr: '/fr/abonnement-confirme' },
};

function siteUrl() {
  return (process.env.SITE_URL || 'https://chanakfoundation.org').replace(/\/+$/, '');
}

function safeLocale(l) {
  return LOCALES.includes(l) ? l : 'en';
}

/** Validates the browser request and returns a normalized donation intent (amounts in cents). */
function normalizeIntent(body) {
  const b = body || {};
  const fund = FUNDS[b.fund] ? b.fund : null;
  if (!fund) throw httpError(400, 'Invalid fund');
  const locale = safeLocale(b.locale);
  const frequency = b.frequency === 'monthly' ? 'monthly' : 'once';
  const amount = Number(b.amount);
  if (!Number.isFinite(amount) || amount < MIN_AMOUNT || amount > MAX_AMOUNT) {
    throw httpError(400, `Amount must be between ${MIN_AMOUNT} and ${MAX_AMOUNT} USD`);
  }
  const baseCents = Math.round(amount * 100);
  const coverFees = Boolean(b.coverFees);
  const totalCents = coverFees ? grossUp(baseCents) : baseCents;
  return { fund, locale, frequency, baseCents, totalCents, coverFees };
}

/** Amount that, after the processor fee, leaves the base amount. Fee model is configurable (TODO-CPA: confirm nonprofit rate). */
function grossUp(baseCents) {
  const pct = Number(process.env.FEE_PERCENT || 2.9) / 100;
  const fixed = Math.round(Number(process.env.FEE_FIXED_USD || 0.3) * 100);
  return Math.ceil((baseCents + fixed) / (1 - pct));
}

function httpError(status, message) {
  const e = new Error(message);
  e.status = status;
  return e;
}

/** Form-encoded parameters for POST /v1/checkout/sessions. */
function buildCheckoutParams(intent) {
  const { fund, locale, frequency, baseCents, totalCents, coverFees } = intent;
  const site = siteUrl();
  const p = new URLSearchParams();
  const recurring = frequency === 'monthly';
  p.set('mode', recurring ? 'subscription' : 'payment');
  p.set('success_url', `${site}${PATHS.thanks[locale]}?session_id={CHECKOUT_SESSION_ID}`);
  p.set('cancel_url', `${site}${PATHS.donate[locale]}?fund=${encodeURIComponent(fund)}&cancelled=1`);
  p.set('client_reference_id', fund);
  p.set('locale', locale);
  p.set('line_items[0][quantity]', '1');
  p.set('line_items[0][price_data][currency]', 'usd');
  p.set('line_items[0][price_data][unit_amount]', String(totalCents));
  p.set('line_items[0][price_data][product_data][name]', `${ENTITY.name} - ${FUNDS[fund].names.en}${recurring ? ' (monthly)' : ''}`);
  if (recurring) p.set('line_items[0][price_data][recurring][interval]', 'month');
  const meta = { fund, locale, frequency, fee_covered: coverFees ? 'true' : 'false', base_amount_cents: String(baseCents) };
  for (const [k, v] of Object.entries(meta)) {
    p.set(`metadata[${k}]`, v);
    p.set(recurring ? `subscription_data[metadata][${k}]` : `payment_intent_data[metadata][${k}]`, v);
  }
  p.set(recurring ? 'subscription_data[description]' : 'payment_intent_data[description]', `Donation - ${FUNDS[fund].names.en}`);
  return p;
}

async function stripeRequest(method, path, params) {
  const key = process.env.STRIPE_SECRET_KEY;
  if (!key) throw httpError(503, 'Stripe is not configured');
  const res = await fetch(`https://api.stripe.com${path}`, {
    method,
    headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/x-www-form-urlencoded' },
    body: method === 'GET' ? undefined : params ? params.toString() : undefined,
  });
  const json = await res.json();
  if (!res.ok) throw httpError(res.status, (json.error && json.error.message) || 'Stripe error');
  return json;
}

/** Verifies the Stripe-Signature header against the RAW body. Returns the parsed event or throws. */
function verifyStripeSignature(rawBody, header, secret, toleranceSec = 300, now = Date.now()) {
  if (!secret) throw httpError(503, 'Webhook secret not configured');
  if (!header) throw httpError(400, 'Missing signature');
  const parts = String(header).split(',').map((s) => s.trim().split('='));
  const t = (parts.find((x) => x[0] === 't') || [])[1];
  const sigs = parts.filter((x) => x[0] === 'v1').map((x) => x[1]);
  if (!t || !sigs.length) throw httpError(400, 'Malformed signature');
  if (Math.abs(now / 1000 - Number(t)) > toleranceSec) throw httpError(400, 'Timestamp outside tolerance');
  const expected = crypto.createHmac('sha256', secret).update(`${t}.${rawBody}`, 'utf8').digest('hex');
  const ok = sigs.some((s) => s.length === expected.length && crypto.timingSafeEqual(Buffer.from(s), Buffer.from(expected)));
  if (!ok) throw httpError(400, 'Invalid signature');
  return JSON.parse(rawBody);
}

/** Builds the donation record we store (never any card data). */
function recordFromStripeSession(session, metaOverride) {
  const meta = Object.assign({}, session.metadata || {}, metaOverride || {});
  return {
    provider: 'stripe',
    source_id: session.__sourceId || session.id,
    created_at: new Date((session.created || Date.now() / 1000) * 1000).toISOString(),
    amount_cents: session.amount_total != null ? session.amount_total : session.amount_paid,
    currency: (session.currency || 'usd').toLowerCase(),
    fund: FUNDS[meta.fund] ? meta.fund : 'general',
    locale: safeLocale(meta.locale),
    country: (session.customer_details && session.customer_details.address && session.customer_details.address.country) || null,
    recurring: meta.frequency === 'monthly' || session.mode === 'subscription',
    fee_covered: meta.fee_covered === 'true',
    email: (session.customer_details && session.customer_details.email) || session.customer_email || null,
  };
}

async function supabaseInsertIgnore(record) {
  const url = process.env.SUPABASE_URL;
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!url || !key) throw httpError(503, 'Database is not configured');
  const res = await fetch(`${url}/rest/v1/donations?on_conflict=provider,source_id`, {
    method: 'POST',
    headers: {
      apikey: key,
      Authorization: `Bearer ${key}`,
      'Content-Type': 'application/json',
      Prefer: 'resolution=ignore-duplicates,return=representation',
    },
    body: JSON.stringify(record),
  });
  if (!res.ok) throw httpError(502, `Database error ${res.status}`);
  const rows = await res.json();
  return Array.isArray(rows) && rows.length > 0; // true only when a NEW row was inserted (idempotency)
}

const RECEIPT_TEXT = {
  en: { subject: 'Your donation receipt - Chanak TrainUp Education, Inc.', hello: 'Thank you for your generous gift.', amount: 'Amount', date: 'Date', fund: 'Fund', freq: 'Type', monthly: 'Monthly gift', once: 'One-time gift', legal: 'No goods or services were provided in exchange for this contribution.', manage: 'Manage or cancel your monthly gift', ref: 'Reference' },
  es: { subject: 'Su recibo de donación - Chanak TrainUp Education, Inc.', hello: 'Gracias por su generosa donación.', amount: 'Importe', date: 'Fecha', fund: 'Fondo', freq: 'Tipo', monthly: 'Donación mensual', once: 'Donación única', legal: 'No goods or services were provided in exchange for this contribution. (No se proporcionaron bienes ni servicios a cambio de esta contribución.)', manage: 'Gestionar o cancelar su donación mensual', ref: 'Referencia' },
  ko: { subject: 'Donation receipt - Chanak TrainUp Education, Inc.', hello: 'Thank you for your generous gift.', amount: 'Amount', date: 'Date', fund: 'Fund', freq: 'Type', monthly: 'Monthly gift', once: 'One-time gift', legal: 'No goods or services were provided in exchange for this contribution.', manage: 'Manage or cancel your monthly gift', ref: 'Reference' }, // TODO-TRANSLATION (ko)
  fr: { subject: 'Votre reçu de don - Chanak TrainUp Education, Inc.', hello: 'Merci pour votre généreux don.', amount: 'Montant', date: 'Date', fund: 'Fonds', freq: 'Type', monthly: 'Don mensuel', once: 'Don unique', legal: 'No goods or services were provided in exchange for this contribution. (Aucun bien ni service n\'a été fourni en échange de cette contribution.)', manage: 'Gérer ou annuler votre don mensuel', ref: 'Référence' }, // TODO-NATIVE-REVIEW (fr)
};

function esc(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function formatUsd(cents, locale) {
  const loc = { en: 'en-US', es: 'es-ES', ko: 'ko-KR', fr: 'fr-FR' }[locale] || 'en-US';
  return new Intl.NumberFormat(loc, { style: 'currency', currency: 'USD' }).format(cents / 100);
}

function buildReceipt(record) {
  const t = RECEIPT_TEXT[safeLocale(record.locale)];
  const loc = safeLocale(record.locale);
  const fundName = FUNDS[record.fund].names[loc];
  const date = new Date(record.created_at).toLocaleDateString({ en: 'en-US', es: 'es-ES', ko: 'ko-KR', fr: 'fr-FR' }[loc], { year: 'numeric', month: 'long', day: 'numeric', timeZone: 'UTC' });
  const manage = record.recurring && process.env.STRIPE_PORTAL_LOGIN_URL
    ? `<p><a href="${esc(process.env.STRIPE_PORTAL_LOGIN_URL)}">${esc(t.manage)}</a></p>` : '';
  const html = `<div style="font-family:Arial,sans-serif;max-width:560px;margin:auto;color:#0D274D">
<h2>${esc(ENTITY.name)}</h2>
<p>${esc(t.hello)}</p>
<table style="border-collapse:collapse;width:100%">
<tr><td>${esc(t.amount)}</td><td><strong>${esc(formatUsd(record.amount_cents, loc))}</strong></td></tr>
<tr><td>${esc(t.date)}</td><td>${esc(date)}</td></tr>
<tr><td>${esc(t.fund)}</td><td>${esc(fundName)}</td></tr>
<tr><td>${esc(t.freq)}</td><td>${esc(record.recurring ? t.monthly : t.once)}</td></tr>
<tr><td>${esc(t.ref)}</td><td>${esc(String(record.source_id).slice(-12))}</td></tr>
</table>
<p>${esc(ENTITY.name)} - ${esc(ENTITY.status)} (509(a)(2)) - EIN ${esc(ENTITY.ein)}</p>
<p><strong>${esc(t.legal)}</strong></p>
${manage}
<p style="font-size:12px;color:#475569">${esc(ENTITY.name)}, 7901 4th St N, Ste 300, St. Petersburg, FL 33702, USA</p>
<!-- TODO-CPA: confirm any additional tax-receipt wording required (IRS Pub. 1771 / Florida FDACS) -->
</div>`;
  return { subject: t.subject, html };
}

async function sendReceipt(record) {
  const key = process.env.RESEND_API_KEY;
  if (!key || !record.email) return { skipped: true };
  const { subject, html } = buildReceipt(record);
  const res = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ from: process.env.RESEND_FROM || 'Chanak Foundation <donations@chanakfoundation.org>', to: [record.email], subject, html }),
  });
  return { ok: res.ok };
}

async function readRawBody(req) {
  const chunks = [];
  for await (const c of req) chunks.push(typeof c === 'string' ? Buffer.from(c) : c);
  return Buffer.concat(chunks).toString('utf8');
}

function json(res, status, obj) {
  res.statusCode = status;
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', 'no-store');
  res.end(JSON.stringify(obj));
}

module.exports = {
  ENTITY, FUNDS, LOCALES, PATHS, MIN_AMOUNT, MAX_AMOUNT,
  siteUrl, safeLocale, normalizeIntent, grossUp, httpError, buildCheckoutParams, stripeRequest,
  verifyStripeSignature, recordFromStripeSession, supabaseInsertIgnore, buildReceipt, sendReceipt, readRawBody, json, formatUsd,
};
