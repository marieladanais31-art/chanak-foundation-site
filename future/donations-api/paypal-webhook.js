'use strict';
// POST /api/paypal-webhook  (PAYMENT.CAPTURE.COMPLETED) - safety net if the browser closes after approval.
// Signature is verified with PayPal's verify-webhook-signature API. Idempotent via the same unique key as the capture endpoint.
const L = require('../../api/_lib/donations');
const P = require('./paypal-lib');

module.exports = async (req, res) => {
  if (req.method !== 'POST') return L.json(res, 405, { error: 'Method Not Allowed' });
  try {
    const raw = await L.readRawBody(req);
    const h = req.headers;
    const webhookId = process.env.PAYPAL_WEBHOOK_ID;
    if (!webhookId) throw L.httpError(503, 'Webhook id not configured');
    const v = await P.api('POST', '/v1/notifications/verify-webhook-signature', {
      auth_algo: h['paypal-auth-algo'], cert_url: h['paypal-cert-url'], transmission_id: h['paypal-transmission-id'],
      transmission_sig: h['paypal-transmission-sig'], transmission_time: h['paypal-transmission-time'],
      webhook_id: webhookId, webhook_event: JSON.parse(raw),
    });
    if (v.verification_status !== 'SUCCESS') throw L.httpError(400, 'Invalid signature');
    const event = JSON.parse(raw);
    if (event.event_type !== 'PAYMENT.CAPTURE.COMPLETED') return L.json(res, 200, { ignored: true });
    const cap = event.resource;
    const [fund, locale, fee] = String(cap.custom_id || '').split('|');
    const record = P.recordFromCapture({ payer: {} }, cap, { fund, locale, fee_covered: fee === 'fee1' ? 'true' : 'false' });
    const inserted = await L.supabaseInsertIgnore(record); // email unknown here; the capture endpoint stores it first when it runs
    return L.json(res, 200, { recorded: inserted });
  } catch (e) {
    return L.json(res, e.status || 400, { error: e.message });
  }
};
module.exports.config = { api: { bodyParser: false } };
