'use strict';
// POST /api/create-checkout-session  -> { url } (Stripe Checkout; card, Apple Pay, Google Pay via dynamic payment methods)
const L = require('../../api/_lib/donations');

module.exports = async (req, res) => {
  if (req.method !== 'POST') return L.json(res, 405, { error: 'Method Not Allowed' });
  try {
    const body = typeof req.body === 'string' ? JSON.parse(req.body) : req.body || {};
    const intent = L.normalizeIntent(body);
    const session = await L.stripeRequest('POST', '/v1/checkout/sessions', L.buildCheckoutParams(intent));
    return L.json(res, 200, { url: session.url });
  } catch (e) {
    return L.json(res, e.status || 500, { error: e.status ? e.message : 'Unable to start checkout' });
  }
};
