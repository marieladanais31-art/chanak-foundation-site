// Vercel Serverless Function: /api/submit-orientation
// Handles server-side validation, honeypot anti-spam, Supabase RLS persistence, and admin notification.

const floridaLists = {
  families: { id: 17, name: 'Chanak Foundation | Florida | Familias ESA' },
  hosts: { id: 18, name: 'Chanak Foundation | Florida | Iglesias anfitrionas' }
};
const brevoApi = 'https://api.brevo.com/v3/contacts';

async function verifyBrevoList(list, apiKey) {
  const response = await fetch(`${brevoApi}/lists/${list.id}`, {
    headers: { 'api-key': apiKey },
    signal: AbortSignal.timeout(2500)
  });
  return response.ok && (await response.json()).name === list.name;
}

async function saveFloridaInterest(payload) {
  const apiKey = process.env.BREVO_API_KEY;
  if (!apiKey || payload.state_code !== 'florida' || !payload.source_url) return false;

  try {
    const source = new URL(payload.source_url);
    if (source.origin !== 'https://chanakfoundation.org' ||
        !/^\/(?:(?:es|ko|fr)\/)?microschools-pilot\/?$/.test(source.pathname)) return false;

    const audience = source.searchParams.get('interest');
    if (!Object.hasOwn(floridaLists, audience)) return false;
    const list = floridaLists[audience];
    if (!(await verifyBrevoList(list, apiKey))) return false;

    const response = await fetch(brevoApi, {
      method: 'POST',
      headers: { 'api-key': apiKey, 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: payload.guardian_email, listIds: [list.id], updateEnabled: true }),
      signal: AbortSignal.timeout(2500)
    });
    if (!response.ok) console.error('[Brevo Contact Error]', response.status);
    return response.ok;
  } catch {
    console.error('[Brevo Contact Error] Unable to save project interest');
    return false;
  }
}

// Aviso por correo a la Fundación mediante Brevo. Usa el remitente ya verificado
// de la plantilla de confirmación del boletín.
async function emailThroughBrevo(payload) {
  const apiKey = process.env.BREVO_API_KEY;
  if (!apiKey || !payload.source_url) return false;
  try {
    if (new URL(payload.source_url).origin !== 'https://chanakfoundation.org') return false;
    const templates = JSON.parse(process.env.BREVO_DOI_TEMPLATES || '{}');
    const templateId = templates.es || templates.en;
    if (!templateId) return false;
    const headers = { 'api-key': apiKey, 'Content-Type': 'application/json' };
    const template = await fetch(`https://api.brevo.com/v3/smtp/templates/${templateId}`, { headers, signal: AbortSignal.timeout(3000) });
    if (!template.ok) { console.error('[Brevo Notice Error] template', template.status); return false; }
    const sender = (await template.json()).sender?.email;
    if (!sender) return false;
    const response = await fetch('https://api.brevo.com/v3/smtp/email', {
      method: 'POST',
      headers,
      body: JSON.stringify({
        sender: { email: sender, name: 'Chanak Foundation' },
        to: [{ email: 'info@chanakfoundation.org' }],
        replyTo: { email: payload.guardian_email },
        subject: `Nueva solicitud de orientación (${payload.state_code})`,
        textContent: [
          `Nombre: ${payload.guardian_name}`,
          `Correo: ${payload.guardian_email}`,
          `Estado: ${payload.state_code}`,
          `Idioma: ${payload.locale}`,
          `Página de origen: ${payload.source_url}`,
          `Fecha y hora: ${payload.created_at}`
        ].join('\n')
      }),
      signal: AbortSignal.timeout(3000)
    });
    if (!response.ok) console.error('[Brevo Notice Error]', response.status);
    return response.ok;
  } catch {
    console.error('[Brevo Notice Error] Unable to send inquiry notice');
    return false;
  }
}

module.exports = async (req, res) => {
  // CORS Headers
  res.setHeader('Access-Control-Allow-Credentials', true);
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET,POST,OPTIONS');
  res.setHeader(
    'Access-Control-Allow-Headers',
    'X-CSRF-Token, X-Requested-With, Accept, Accept-Version, Content-Length, Content-MD5, Content-Type, Date, X-Api-Version'
  );

  if (req.method === 'OPTIONS') {
    return res.status(200).end();
  }

  if (req.method === 'GET') {
    res.setHeader('Cache-Control', 'no-store');
    const apiKey = process.env.BREVO_API_KEY;
    if (!apiKey) return res.status(200).json({ brevo_ready: false });
    try {
      const results = await Promise.all(Object.values(floridaLists).map(list => verifyBrevoList(list, apiKey)));
      return res.status(200).json({ brevo_ready: results.every(Boolean) });
    } catch {
      return res.status(200).json({ brevo_ready: false });
    }
  }

  if (req.method !== 'POST') {
    return res.status(405).json({ success: false, error: 'Method Not Allowed' });
  }

  try {
    const body = typeof req.body === 'string' ? JSON.parse(req.body) : (req.body || {});
    const {
      guardian_name,
      guardian_email,
      state_code,
      grade_range,
      preferred_language,
      message,
      consent_given,
      academy_contact_consent,
      source_url,
      locale,
      website_hp // Honeypot field
    } = body;

    // 1. Anti-Spam Honeypot Check: Bots fill hidden fields
    if (website_hp) {
      console.warn('[Anti-Spam] Honeypot triggered, discarding bot submission silently.');
      return res.status(400).json({ success: false, error: 'Unable to submit this request' });
    }

    // 2. Server-side Validation
    if (!guardian_name || typeof guardian_name !== 'string' || guardian_name.trim().length < 2) {
      return res.status(400).json({ success: false, error: 'Valid guardian name is required' });
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!guardian_email || typeof guardian_email !== 'string' || !emailRegex.test(guardian_email.trim())) {
      return res.status(400).json({ success: false, error: 'Valid email address is required' });
    }

    if (!state_code || typeof state_code !== 'string') {
      return res.status(400).json({ success: false, error: 'State selection is required' });
    }

    if (consent_given !== true) {
      return res.status(400).json({ success: false, error: 'Consent is required to proceed' });
    }

    const payload = {
      guardian_name: guardian_name.trim().slice(0, 100),
      guardian_email: guardian_email.trim().toLowerCase().slice(0, 120),
      state_code: state_code.trim().slice(0, 30),
      grade_range: grade_range ? String(grade_range).slice(0, 50) : null,
      preferred_language: preferred_language ? String(preferred_language).slice(0, 20) : 'both',
      message: message ? String(message).slice(0, 1500) : null,
      consent_given: Boolean(consent_given),
      academy_contact_consent: Boolean(academy_contact_consent),
      source_url: source_url ? String(source_url).slice(0, 300) : null,
      locale: locale ? String(locale).slice(0, 10) : 'en',
      created_at: new Date().toISOString()
    };

    const brevoSaving = saveFloridaInterest(payload);
    let savedInSupabase = false;
    let emailDispatched = false;

    // 3. Supabase Database Persistence
    const supabaseUrl = process.env.SUPABASE_URL;
    const supabaseKey = process.env.SUPABASE_SERVICE_ROLE_KEY || process.env.SUPABASE_ANON_KEY;

    if (supabaseUrl && supabaseKey) {
      try {
        const cleanUrl = supabaseUrl.replace(/\/$/, '');
        const response = await fetch(`${cleanUrl}/rest/v1/orientation_inquiries`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'apikey': supabaseKey,
            'Authorization': `Bearer ${supabaseKey}`,
            'Prefer': 'return=minimal'
          },
          body: JSON.stringify([payload])
        });

        if (!response.ok) {
          console.error('[Supabase Error]', response.status);
        } else {
          savedInSupabase = true;
        }
      } catch (dbErr) {
        console.error('[Supabase Network Error]', dbErr);
      }
    } else {
      console.warn('[Supabase Warning] SUPABASE_URL or keys not configured in environment variables.');
    }

    // 4. Email Backup via Resend (to info@chanakfoundation.org)
    const resendApiKey = process.env.RESEND_API_KEY;
    if (resendApiKey) {
      try {
        const emailResponse = await fetch('https://api.resend.com/emails', {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${resendApiKey}`,
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            from: process.env.RESEND_FROM || 'Chanak Foundation <onboarding@resend.dev>',
            to: ['info@chanakfoundation.org'],
            reply_to: payload.guardian_email,
            subject: `Nueva Solicitud de Orientación: ${payload.guardian_name} (${payload.state_code.toUpperCase()})`,
            text: [
              `Nombre: ${payload.guardian_name}`,
              `Correo: ${payload.guardian_email}`,
              `Estado: ${payload.state_code}`,
              `Nivel escolar: ${payload.grade_range || 'No especificado'}`,
              `Idioma: ${payload.preferred_language}`,
              `Mensaje: ${payload.message || 'Ninguno'}`,
              `Página de origen: ${payload.source_url || 'No indicada'}`,
              `Fecha y hora: ${payload.created_at}`
            ].join('\n')
          })
        });

        if (emailResponse.ok) {
          console.log('[Resend] Email notification successfully delivered to info@chanakfoundation.org');
          emailDispatched = true;
        } else {
          console.error('[Resend Error]', emailResponse.status);
        }
      } catch (emailErr) {
        console.error('[Resend Network Error]', emailErr);
      }
    } else {
      console.warn('[Resend Warning] RESEND_API_KEY not configured.');
    }

    if (!emailDispatched) emailDispatched = await emailThroughBrevo(payload);

    const savedInBrevo = await brevoSaving;
    if (!savedInSupabase && !emailDispatched && !savedInBrevo) {
      return res.status(503).json({ success: false, error: 'Unable to save or deliver this request' });
    }

    return res.status(200).json({
      success: true,
      inquiry_id: require('node:crypto').randomUUID(),
      message: 'Orientation inquiry submitted successfully',
      saved_in_supabase: savedInSupabase,
      email_dispatched: emailDispatched,
      saved_in_brevo: savedInBrevo
    });
  } catch (err) {
    console.error('[Server Error in submit-orientation]', err);
    return res.status(500).json({
      success: false,
      error: 'No pudimos guardar tu solicitud, escríbenos a info@chanakfoundation.org'
    });
  }
};
