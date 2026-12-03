'use strict';
// POST /api/paypal-capture-order {orderId} -> { fund, amount, currency } (records the gift, sends receipt)
const L = require('../../api/_lib/donations');
const P = require('./paypal-lib');

module.exports = async (req, res) => {
  if (req.method !== 'POST') return L.json(res, 405, { error: 'Method Not Allowed' });
  try {
    const body = typeof req.body === 'string' ? JSON.parse(req.body) : req.body || {};
    if (!/^[A-Z0-9]{10,30}$/.test(String(body.orderId || ''))) throw L.httpError(400, 'Invalid order');
    const order = await P.api('POST', `/v2/checkout/orders/${body.orderId}/capture`);
    const pu = order.purchase_units && order.purchase_units[0];
    const cap = pu && pu.payments && pu.payments.captures && pu.payments.captures[0];
    if (!cap || cap.status !== 'COMPLETED') throw L.httpError(402, 'Payment not completed');
    const [fund, locale, fee] = String(pu.custom_id || '').split('|');
    const record = P.recordFromCapture(order, cap, { fund, locale, fee_covered: fee === 'fee1' ? 'true' : 'false' });
    const inserted = await L.supabaseInsertIgnore(record);
    if (inserted) await L.sendReceipt(record);
    return L.json(res, 200, { fund: record.fund, amount: record.amount_cents / 100, currency: record.currency.toUpperCase() });
  } catch (e) {
    return L.json(res, e.status || 500, { error: e.status ? e.message : 'Unable to capture payment' });
  }
};
