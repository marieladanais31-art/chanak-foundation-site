# Donations: setup and testing (branch `redesign-foundation`)

## Flow
`/donate` (EN), `/es/donate`, `/ko/donate`, `/fr/donate` -> fund -> amount -> frequency -> payment.
Funds: `florida-pilot`, `tarragona`, `general`. Deep links: `/donate?fund=tarragona` (from /projects/tarragona/),
`/donate?fund=florida-pilot` (from /microschools-pilot/). Optional `&amount=250`.

* Stripe Checkout (card, Apple Pay, Google Pay via dynamic payment methods) -> `/api/create-checkout-session`.
  Until `STRIPE_SECRET_KEY` is set, the page falls back to the existing Stripe Payment Link (`client_reference_id=<fund>`), so nothing is ever broken.
* PayPal buttons (one-time gifts) appear only if `PAYPAL_CLIENT_ID/SECRET` are set. PayPal Giving Fund link stays as a secondary option.
* Thank-you pages: `/thank-you`, `/es/gracias`, `/ko/thank-you`, `/fr/merci` (Google Ads conversion stays inline in each page).
* Webhooks: `/api/stripe-webhook` (checkout.session.completed, invoice.paid), `/api/paypal-webhook` (PAYMENT.CAPTURE.COMPLETED).
  Signatures verified; idempotent via UNIQUE(provider, source_id) in `public.donations` (run `supabase/donations.sql`).
* Receipts: Resend, in the donor's language, with "No goods or services were provided in exchange for this contribution."
* Newsletter: `/api/subscribe` -> Brevo double opt-in, list per fund + language.

## Keys you must create (never paste them in chat or commit them)
1. Stripe: secret key, webhook endpoint + signing secret, Customer portal (enable cancel) + login link, Apple Pay domain `chanakfoundation.org`.
2. PayPal: REST app (sandbox + live), webhook id. 3. Supabase: run `supabase/donations.sql`. 4. Resend: verified sender domain.
5. Brevo: API key, 12 lists (3 funds x 4 languages), 4 double opt-in templates (one per language).

## Tests
* `node --test tests/donations.test.js` (signature, validation, fees, checkout params, receipt text, webhook idempotency).
* Stripe test mode: `stripe listen --forward-to localhost:3000/api/stripe-webhook`, pay with 4242 4242 4242 4242 (one-time and monthly), then `stripe trigger invoice.paid`.
* PayPal sandbox: use a sandbox buyer account. Check each thank-you page with `?session_id=cs_test_...`.
