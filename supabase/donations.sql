-- Donations ledger (written ONLY by the server with the service role key). Never stores card data.
CREATE TABLE IF NOT EXISTS public.donations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    provider TEXT NOT NULL CHECK (provider IN ('stripe','paypal')),
    source_id TEXT NOT NULL,                 -- Stripe payment_intent / invoice id, PayPal capture id
    created_at TIMESTAMPTZ NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    currency TEXT NOT NULL DEFAULT 'usd',
    fund TEXT NOT NULL CHECK (fund IN ('florida-pilot','tarragona','general')),
    locale TEXT NOT NULL CHECK (locale IN ('en','es','ko','fr')),
    country TEXT,
    recurring BOOLEAN NOT NULL DEFAULT false,
    fee_covered BOOLEAN NOT NULL DEFAULT false,
    email TEXT,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (provider, source_id)             -- idempotency
);
ALTER TABLE public.donations ENABLE ROW LEVEL SECURITY;
-- No policies for anon/authenticated: only the service role (which bypasses RLS) can read or write.
REVOKE ALL ON public.donations FROM anon, authenticated;
