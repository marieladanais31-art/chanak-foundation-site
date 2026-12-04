'use strict';

const L = require('./_lib/donations');
const { verify } = require('./_lib/subscription-token');
const paymentUrls = new Set([
  'https://buy.stripe.com/8x2eVe7NffNHgA060267S0m',
  'https://buy.stripe.com/8x28wQ3wZ30VcjK3RU67S0f',
]);

module.exports = async (req, res) => {
  if (req.method !== 'POST') return L.json(res, 405, { verified: false });
  try {
    const body = typeof req.body === 'string' ? JSON.parse(req.body) : req.body || {};
    if (body.kind === 'subscription') {
      const id = verify(body.token, process.env.BREVO_API_KEY);
      return L.json(res, 200, id ? { verified: true, id } : { verified: false });
    }
    if (body.kind !== 'donation' || typeof body.id !== 'string' || !/^cs_live_[a-zA-Z0-9]{10,180}$/.test(body.id)) {
      return L.json(res, 400, { verified: false });
    }
    const session = await L.stripeRequest('GET', `/v1/checkout/sessions/${body.id}`);
    if (!session.livemode || session.status !== 'complete' || session.payment_status !== 'paid' || !/^plink_[a-zA-Z0-9]+$/.test(session.payment_link || '') || session.currency !== 'usd' || !Number.isSafeInteger(session.amount_total) || session.amount_total <= 0) {
      return L.json(res, 200, { verified: false });
    }
    const paymentLink = await L.stripeRequest('GET', `/v1/payment_links/${session.payment_link}`);
    if (!paymentUrls.has(paymentLink.url)) return L.json(res, 200, { verified: false });
    return L.json(res, 200, { verified: true, id: session.id, value: session.amount_total / 100, currency: 'USD' });
  } catch (error) {
    return L.json(res, error.status === 503 ? 503 : 400, { verified: false });
  }
};
