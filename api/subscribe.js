'use strict';
// POST /api/subscribe -> Brevo double opt-in. One list per fund+language (BREVO_LIST_MAP), one DOI template per language.
const L = require('./_lib/donations');

module.exports = async (req, res) => {
  if (req.method === 'GET') return L.json(res, 200, { enabled: Boolean(process.env.BREVO_API_KEY && process.env.BREVO_LIST_MAP && process.env.BREVO_DOI_TEMPLATES) });
  if (req.method !== 'POST') return L.json(res, 405, { error: 'Method Not Allowed' });
  try {
    const b = typeof req.body === 'string' ? JSON.parse(req.body) : req.body || {};
    if (b.website_hp) return L.json(res, 200, { ok: true }); // honeypot: silently succeed
    const email = String(b.email || '').trim().toLowerCase();
    const name = String(b.name || '').trim().slice(0, 120);
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || name.length < 2) throw L.httpError(400, 'Name and valid email are required');
    if (!b.consent) throw L.httpError(400, 'Consent is required');
    const locale = L.safeLocale(b.locale);
    const interest = ['donating', 'hosting', 'learning', 'tarragona'].includes(b.interest) ? b.interest : 'learning';
    const fund = L.FUNDS[b.fund] ? b.fund : (interest === 'tarragona' ? 'tarragona' : 'florida-pilot');
    const key = process.env.BREVO_API_KEY;
    if (!key) throw L.httpError(503, 'Newsletter is not configured');
    const lists = JSON.parse(process.env.BREVO_LIST_MAP || '{}');       // {"florida-pilot:en":12,"tarragona:es":15,...}
    const templates = JSON.parse(process.env.BREVO_DOI_TEMPLATES || '{}'); // {"en":1,"es":2,"ko":3,"fr":4}
    const listId = lists[`${fund}:${locale}`];
    if (!listId || !templates[locale]) throw L.httpError(503, 'Newsletter list is not configured');
    const r = await fetch('https://api.brevo.com/v3/contacts/doubleOptinConfirmation', {
      method: 'POST',
      headers: { 'api-key': key, 'Content-Type': 'application/json', accept: 'application/json' },
      body: JSON.stringify({
        email, includeListIds: [listId], templateId: templates[locale],
        redirectionUrl: `${L.siteUrl()}${L.PATHS.donate[locale]}?subscribed=1`,
        attributes: { FIRSTNAME: name, ORGANIZATION: String(b.organization || '').slice(0, 160), LANGUAGE: locale, INTEREST: interest },
      }),
    });
    if (!r.ok && r.status !== 204) throw L.httpError(502, 'Subscription failed');
    return L.json(res, 200, { ok: true });
  } catch (e) {
    return L.json(res, e.status || 500, { error: e.status ? e.message : 'Unable to subscribe' });
  }
};
