'use strict';
// GET /api/donate-config -> which payment methods are configured (so the page never shows a broken button)
const L = require('../../api/_lib/donations');
module.exports = async (req, res) => {
  L.json(res, 200, {
    stripe: Boolean(process.env.STRIPE_SECRET_KEY),
    paypal: Boolean(process.env.PAYPAL_CLIENT_ID && process.env.PAYPAL_CLIENT_SECRET),
    paypalClientId: process.env.PAYPAL_CLIENT_ID || null, // public by design (used by the PayPal JS SDK)
    paypalEnv: process.env.PAYPAL_ENV === 'live' ? 'live' : 'sandbox',
  });
};
