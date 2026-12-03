'use strict';
// GET /api/donation-summary?session_id=cs_...  -> { fund, amount, currency, recurring }   (no personal data)
const L = require('../../api/_lib/donations');

module.exports = async (req, res) => {
  try {
    const url = new URL(req.url, 'http://x');
    const id = url.searchParams.get('session_id') || '';
    if (!/^cs_(test|live)_[A-Za-z0-9]+$/.test(id)) return L.json(res, 400, { error: 'Invalid session' });
    const s = await L.stripeRequest('GET', `/v1/checkout/sessions/${id}`);
    if (s.payment_status !== 'paid' && s.status !== 'complete') return L.json(res, 404, { error: 'Not completed' });
    const m = s.metadata || {};
    return L.json(res, 200, {
      fund: L.FUNDS[m.fund] ? m.fund : 'general',
      amount: (s.amount_total || 0) / 100,
      currency: (s.currency || 'usd').toUpperCase(),
      recurring: s.mode === 'subscription',
    });
  } catch (e) {
    return L.json(res, e.status || 500, { error: 'Unavailable' });
  }
};
