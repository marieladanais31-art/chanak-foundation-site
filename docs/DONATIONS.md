# Donations (branch `redesign-foundation`)

The site uses the links that already exist (no API keys needed):
* Stripe Payment Link `https://buy.stripe.com/aFa3cwc3v59383ucoq67S06?client_reference_id=<fund>` (fund = `florida-pilot` | `tarragona` | `general`).
* PayPal Giving Fund `https://www.paypal.com/us/fundraiser/charity/5860862` (cannot record the chosen fund; the page says so).

`/donate`, `/es/donate`, `/ko/donate`, `/fr/donate`: choose fund -> suggested amount -> give. Deep links: `?fund=tarragona`, `?fund=florida-pilot`, `&amount=250`.
Thank-you pages: `/thank-you`, `/es/gracias`, `/ko/thank-you`, `/fr/merci` (Google Ads conversion inline).

Manual step in Stripe (needed for the conversion to count): Payment Link > After payment > redirect to `https://chanakfoundation.org/thank-you`.

## Newsletter (Brevo)
`api/subscribe.js` keeps the forms HIDDEN until `BREVO_API_KEY`, `BREVO_LIST_MAP` and `BREVO_DOI_TEMPLATES` are set (see `.env.example`).

## Optional future work (not deployed)
`future/donations-api/` holds a Stripe Checkout + PayPal + webhook implementation with tests (`node --test future/donations-api/tests/donations.test.js`).
It is excluded from deploy (`.vercelignore`). It is only worth enabling if you want monthly gifts or a donations ledger; it needs API keys.
