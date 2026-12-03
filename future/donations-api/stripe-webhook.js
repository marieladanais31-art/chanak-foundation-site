'use strict';
// POST /api/stripe-webhook  (configure in Stripe: checkout.session.completed, invoice.paid)
// - verifies the signature on the RAW body
// - idempotent: unique (provider, source_id) in the donations table; receipt sent only for NEW rows
// - stores no card data
const L = require('../../api/_lib/donations');

async function handle(event) {
  const obj = event.data && event.data.object;
  if (!obj) return { ignored: true };

  if (event.type === 'checkout.session.completed') {
    // One-time gifts are recorded here. Monthly gifts are recorded on invoice.paid (also covers renewals).
    if (obj.mode !== 'payment' || obj.payment_status !== 'paid') return { ignored: true };
    const record = L.recordFromStripeSession(Object.assign({}, obj, { __sourceId: obj.payment_intent || obj.id }));
    const inserted = await L.supabaseInsertIgnore(record);
    if (inserted) await L.sendReceipt(record);
    return { recorded: inserted };
  }

  if (event.type === 'invoice.paid') {
    const subId = obj.subscription || (obj.parent && obj.parent.subscription_details && obj.parent.subscription_details.subscription);
    if (!subId || !obj.amount_paid) return { ignored: true };
    const sub = await L.stripeRequest('GET', `/v1/subscriptions/${encodeURIComponent(subId)}`);
    const record = L.recordFromStripeSession({
      id: obj.id, __sourceId: obj.id, created: obj.created, amount_paid: obj.amount_paid, currency: obj.currency,
      mode: 'subscription', metadata: sub.metadata || {},
      customer_details: { email: obj.customer_email, address: obj.customer_address },
    });
    record.recurring = true;
    const inserted = await L.supabaseInsertIgnore(record);
    if (inserted) await L.sendReceipt(record);
    return { recorded: inserted };
  }
  return { ignored: true };
}

module.exports = async (req, res) => {
  if (req.method !== 'POST') return L.json(res, 405, { error: 'Method Not Allowed' });
  let event;
  try {
    const raw = await L.readRawBody(req);
    event = L.verifyStripeSignature(raw, req.headers['stripe-signature'], process.env.STRIPE_WEBHOOK_SECRET);
  } catch (e) {
    return L.json(res, e.status || 400, { error: e.message });
  }
  try {
    const out = await handle(event);
    return L.json(res, 200, Object.assign({ received: true }, out));
  } catch (e) {
    console.error('[stripe-webhook]', event.type, e.message);
    return L.json(res, 500, { error: 'Processing failed' }); // Stripe will retry; handler is idempotent
  }
};
module.exports.config = { api: { bodyParser: false } };
module.exports._handle = handle;
