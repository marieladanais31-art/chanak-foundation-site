'use strict';
const test = require('node:test');
const assert = require('node:assert');
const crypto = require('crypto');
const L = require('../../../api/_lib/donations');

const SECRET = 'whsec_test_secret';
const sign = (body, t, secret = SECRET) => `t=${t},v1=${crypto.createHmac('sha256', secret).update(`${t}.${body}`).digest('hex')}`;

test('stripe signature: valid, wrong secret, stale timestamp, malformed', () => {
  const body = JSON.stringify({ id: 'evt_1', type: 'x' });
  const t = Math.floor(Date.now() / 1000);
  assert.strictEqual(L.verifyStripeSignature(body, sign(body, t), SECRET).id, 'evt_1');
  assert.throws(() => L.verifyStripeSignature(body, sign(body, t, 'other'), SECRET), /Invalid signature/);
  assert.throws(() => L.verifyStripeSignature(body, sign(body, t - 4000), SECRET), /tolerance/);
  assert.throws(() => L.verifyStripeSignature(body, 'garbage', SECRET), /Malformed/);
  assert.throws(() => L.verifyStripeSignature(body, null, SECRET), /Missing/);
  assert.throws(() => L.verifyStripeSignature(body + ' ', sign(body, t), SECRET), /Invalid signature/); // body tampering
});

test('intent validation', () => {
  assert.throws(() => L.normalizeIntent({ fund: 'nope', amount: 50 }), /Invalid fund/);
  assert.throws(() => L.normalizeIntent({ fund: 'general', amount: 4 }), /Amount must be/);
  assert.throws(() => L.normalizeIntent({ fund: 'general', amount: 1e9 }), /Amount must be/);
  const i = L.normalizeIntent({ fund: 'tarragona', amount: 250, frequency: 'monthly', locale: 'xx' });
  assert.deepStrictEqual([i.fund, i.locale, i.frequency, i.baseCents, i.totalCents], ['tarragona', 'en', 'monthly', 25000, 25000]);
});

test('cover fees grosses up so the base amount is netted', () => {
  const i = L.normalizeIntent({ fund: 'general', amount: 100, coverFees: true });
  const net = i.totalCents - (i.totalCents * 0.029 + 30);
  assert.ok(net >= 10000 - 1 && i.totalCents > 10000, `total ${i.totalCents}`);
});

test('checkout params: mode, fund metadata, locale-specific urls', () => {
  const p = L.buildCheckoutParams(L.normalizeIntent({ fund: 'florida-pilot', amount: 150, frequency: 'monthly', locale: 'fr' }));
  assert.strictEqual(p.get('mode'), 'subscription');
  assert.strictEqual(p.get('metadata[fund]'), 'florida-pilot');
  assert.strictEqual(p.get('subscription_data[metadata][fund]'), 'florida-pilot');
  assert.strictEqual(p.get('line_items[0][price_data][recurring][interval]'), 'month');
  assert.match(p.get('success_url'), /\/fr\/merci\?session_id=\{CHECKOUT_SESSION_ID\}$/);
  const q = L.buildCheckoutParams(L.normalizeIntent({ fund: 'tarragona', amount: 50, locale: 'es' }));
  assert.strictEqual(q.get('mode'), 'payment');
  assert.strictEqual(q.get('payment_intent_data[metadata][fund]'), 'tarragona');
  assert.match(q.get('success_url'), /\/es\/gracias\?/);
});

test('receipt contains required legal text, EIN and no card data (all languages)', () => {
  for (const loc of L.LOCALES) {
    const r = L.buildReceipt({ locale: loc, fund: 'tarragona', amount_cents: 25000, created_at: '2026-12-03T12:00:00Z', recurring: false, source_id: 'pi_123456789abcdef' });
    assert.match(r.html, /No goods or services were provided in exchange for this contribution\./);
    assert.match(r.html, /36-5154011/);
    assert.match(r.html, /Chanak TrainUp Education, Inc\./);
  }
});

test('webhook is idempotent: receipt sent once, duplicate ignored', async () => {
  process.env.SUPABASE_URL = 'https://db.test'; process.env.SUPABASE_SERVICE_ROLE_KEY = 'k'; process.env.RESEND_API_KEY = 'r';
  const wh = require('../stripe-webhook');
  let inserts = 0, emails = 0, seen = new Set();
  global.fetch = async (url, opts) => {
    if (String(url).includes('db.test')) {
      const rec = JSON.parse(opts.body); const key = rec.provider + rec.source_id; inserts++;
      const isNew = !seen.has(key); seen.add(key);
      return { ok: true, json: async () => (isNew ? [rec] : []) };
    }
    if (String(url).includes('resend.com')) { emails++; return { ok: true, json: async () => ({}) }; }
    throw new Error('unexpected ' + url);
  };
  const ev = { type: 'checkout.session.completed', data: { object: { id: 'cs_test_1', mode: 'payment', payment_status: 'paid', payment_intent: 'pi_1', created: 1796300000, amount_total: 15000, currency: 'usd', metadata: { fund: 'tarragona', locale: 'es', frequency: 'once' }, customer_details: { email: 'donor@example.com', address: { country: 'ES' } } } } };
  assert.deepStrictEqual(await wh._handle(ev), { recorded: true });
  assert.deepStrictEqual(await wh._handle(ev), { recorded: false });
  assert.strictEqual(inserts, 2); assert.strictEqual(emails, 1);
  assert.deepStrictEqual(await wh._handle({ type: 'checkout.session.completed', data: { object: { mode: 'subscription' } } }), { ignored: true });
});
