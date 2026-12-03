'use strict';
// POST /api/paypal-create-order -> { id }   (one-time gifts; monthly gifts use Stripe)
const L = require('../../api/_lib/donations');
const P = require('./paypal-lib');

module.exports = async (req, res) => {
  if (req.method !== 'POST') return L.json(res, 405, { error: 'Method Not Allowed' });
  try {
    const body = typeof req.body === 'string' ? JSON.parse(req.body) : req.body || {};
    const intent = L.normalizeIntent(Object.assign({}, body, { frequency: 'once' }));
    const custom = [intent.fund, intent.locale, intent.coverFees ? 'fee1' : 'fee0'].join('|');
    const order = await P.api('POST', '/v2/checkout/orders', {
      intent: 'CAPTURE',
      purchase_units: [{
        custom_id: custom,
        description: `Donation - ${L.FUNDS[intent.fund].names.en}`.slice(0, 127),
        amount: { currency_code: 'USD', value: (intent.totalCents / 100).toFixed(2) },
      }],
      application_context: { shipping_preference: 'NO_SHIPPING', user_action: 'PAY_NOW', brand_name: L.ENTITY.name },
    });
    return L.json(res, 200, { id: order.id });
  } catch (e) {
    return L.json(res, e.status || 500, { error: e.status ? e.message : 'Unable to create order' });
  }
};
