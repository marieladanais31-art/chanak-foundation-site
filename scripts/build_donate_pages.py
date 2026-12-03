#!/usr/bin/env python3
"""Generates /es/donate, /ko/donate, /fr/donate and the thank-you pages (/es/gracias, /ko/thank-you, /fr/merci).
English /donate.html and /thank-you.html are edited by hand. KO/FR strings that the owner did not supply stay in English
and are flagged TODO-TRANSLATION (HTML comments, not visible). Run: python3 scripts/build_donate_pages.py"""
import os, html

SITE = 'https://chanakfoundation.org'
URL = {'en': '/donate', 'es': '/es/donate', 'ko': '/ko/donate', 'fr': '/fr/donate'}
THX = {'en': '/thank-you', 'es': '/es/gracias', 'ko': '/ko/thank-you', 'fr': '/fr/merci'}
FL_NOTICE = ('A COPY OF THE OFFICIAL REGISTRATION AND FINANCIAL INFORMATION MAY BE OBTAINED FROM THE DIVISION OF CONSUMER SERVICES BY CALLING '
             'TOLL-FREE 1-800-HELP-FLA (435-7352) WITHIN THE STATE. REGISTRATION DOES NOT IMPLY ENDORSEMENT, APPROVAL, OR RECOMMENDATION BY THE STATE.')

EN = dict(
  title='Donate | Chanak Foundation', desc='Give to Chanak TrainUp Education, Inc., a 501(c)(3) public charity: Florida Community Pilot, Light in Historic Tarragona, or where it is needed most.',
  h1='Give to a Christ-centered microschool', lead='Choose where your gift goes. Every gift is made to Chanak TrainUp Education, Inc., a 501(c)(3) public charity.',
  nav=['About', 'Mission', 'Programs', 'Impact', 'Contact', 'Donate'], lang_label='Language', skip='Skip to content',
  trust_h='Trust and transparency',
  trust=['Chanak TrainUp Education, Inc. – IRS 501(c)(3) Public Charity 509(a)(2), EIN 36-5154011, UEI T1X3XNBUKSE5, Florida Non-Profit #N25000012528',
         'Chanak International Academy – MSA-CESS Accredited K–12, FLDOE #134620',
         '2026 Candid Gold Seal of Transparency',
         'Board of Directors of three members, two of them independent (no salary and no employment with the school)'],
  deduct='Contributions are tax-deductible to the extent permitted by law.', reg='Florida registration CH84302.',
  sub_h='Stay in touch', f_name='Name', f_email='Email', f_org='Church or organization', f_int='I am interested in', f_don='Donating', f_host='Hosting a microschool', f_more='Learning more',
  f_consent='I agree to receive emails from Chanak TrainUp Education, Inc. and understand I can unsubscribe at any time. See our Privacy Policy.', f_btn='Subscribe',
  f_ok='Thank you! Please check your email to confirm your subscription.', f_err='We could not subscribe you. Please try again.', privacy='Privacy Policy', contact='Contact',
  thx_title='Thank you for your gift | Chanak Foundation', thx_h='Thank you for your gift', thx_p='You will receive a receipt by email from Chanak TrainUp Education, Inc. No goods or services were provided in exchange for this contribution.', thx_back='Back to Chanak Foundation', thx_more='Make another gift', todo='')
ES = dict(EN,
  title='Donar | Chanak Foundation', desc='Done a Chanak TrainUp Education, Inc., organización pública sin fines de lucro 501(c)(3): Florida Community Pilot, Proyecto Luz en Tarragona o donde más se necesite.',
  h1='Done a una microschool centrada en Cristo', lead='Elija a dónde va su donación. Toda donación se hace a Chanak TrainUp Education, Inc., organización pública sin fines de lucro 501(c)(3).',
  nav=['Nosotros', 'Misión', 'Programas', 'Impacto', 'Contacto', 'Donar'], lang_label='Idioma', skip='Saltar al contenido',
  trust_h='Confianza y transparencia',
  trust=['Chanak TrainUp Education, Inc. – organización pública sin fines de lucro 501(c)(3) del IRS, 509(a)(2), EIN 36-5154011, UEI T1X3XNBUKSE5, Florida Non-Profit #N25000012528',
         'Chanak International Academy – K–12 acreditada por MSA-CESS, FLDOE #134620',
         'Sello Oro de transparencia de Candid 2026',
         'Junta Directiva de tres miembros, dos de ellos independientes (sin sueldo ni empleo en la escuela)'],
  deduct='Las contribuciones son deducibles de impuestos en la medida permitida por la ley.', reg='Registro de Florida CH84302.',
  sub_h='Manténgase en contacto', f_name='Nombre', f_email='Correo electrónico', f_org='Iglesia u organización', f_int='Me interesa', f_don='Donar', f_host='Abrir una microschool', f_more='Saber más',
  f_consent='Acepto recibir correos de Chanak TrainUp Education, Inc. y entiendo que puedo darme de baja en cualquier momento. Vea nuestra Política de privacidad.', f_btn='Suscribirme',
  f_ok='¡Gracias! Revise su correo para confirmar la suscripción.', f_err='No pudimos suscribirle. Inténtelo de nuevo.', privacy='Política de privacidad', contact='Contacto',
  thx_title='Gracias por su donación | Chanak Foundation', thx_h='Gracias por su donación', thx_p='Recibirá un recibo por correo electrónico de Chanak TrainUp Education, Inc. No se proporcionaron bienes ni servicios a cambio de esta contribución.', thx_back='Volver a Chanak Foundation', thx_more='Hacer otra donación')
# KO / FR: English UI with TODO-TRANSLATION; only owner-supplied wording is localized (see assets/donate.js).
KO = dict(EN, todo='<!-- TODO-TRANSLATION: Korean UI strings pending; page shows English except wording supplied by the owner. TODO-NATIVE-REVIEW -->')
FR = dict(EN, todo='<!-- TODO-TRANSLATION: French UI strings pending; page shows English except wording supplied by the owner. TODO-NATIVE-REVIEW -->')
D = {'en': EN, 'es': ES, 'ko': KO, 'fr': FR}
PATH = {'es': 'es/donate/index.html', 'ko': 'ko/donate/index.html', 'fr': 'fr/donate/index.html'}
TPATH = {'es': 'es/gracias/index.html', 'ko': 'ko/thank-you/index.html', 'fr': 'fr/merci/index.html'}
e = html.escape

def head(lang, t, title, desc, url_map, noindex=False):
    alts = ''.join(f'  <link rel="alternate" hreflang="{l}" href="{SITE}{u}">\n' for l, u in url_map.items())
    alts += f'  <link rel="alternate" hreflang="x-default" href="{SITE}{url_map["en"]}">\n'
    fonts = '  <link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700&display=swap">\n' if lang == 'ko' else ''
    robots = '  <meta name="robots" content="noindex">\n' if noindex else ''
    conv = '''<!-- Google Ads conversion: Donación completada (inline on purpose; no personal data) -->
<script>if (typeof gtag === 'function') { gtag('event', 'conversion', { 'send_to': 'AW-18109980849/OJC0CI7GvqQdELHBwbtD' }); }</script>
''' if noindex else ''
    return f'''<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
<script async src="https://www.googletagmanager.com/gtag/js?id=AW-18109980849"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','AW-18109980849');</script>
{conv}  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}" />
{robots}  <link rel="canonical" href="{SITE}{url_map[lang]}">
{alts}{fonts}  <link rel="stylesheet" href="/styles.css?v=20261107d" />
  <link rel="stylesheet" href="/assets/donate.css?v=1" />
  <link rel="icon" type="image/svg+xml" href="/assets/chanak_logo_embedded.svg">
  <link rel="manifest" href="/site.webmanifest">
</head>
'''

def header(lang, t, urlmap):
    n = t['nav']; links = ['/about.html', '/mission.html', '/programs.html', '/impact.html', '/contact.html']
    li = ''.join(f'<li><a href="{h}">{e(x)}</a></li>' for h, x in zip(links, n[:5]))
    li += f'<li><a class="is-active" href="{URL[lang]}" style="background-color:#C9A84C;color:#fff;padding:8px 16px;border-radius:4px;font-weight:bold;">{e(n[5])}</a></li>'
    pm = urlmap
    cur_attr = ' aria-current="true"'
    lb = ''.join('<li><a href="%s" hreflang="%s" lang="%s"%s>%s</a></li>' % (pm[l], l, l, cur_attr if l == lang else '', nm) for l, nm in [('en', 'English'), ('es', 'Español'), ('ko', '한국어'), ('fr', 'Français')])
    return f'''<body>
<a class="sr-only" href="#main">{e(t['skip'])}</a>
<header class="site-header">
  <div class="container nav-wrap">
    <a class="brand" href="/" aria-label="Chanak Foundation"><img class="brand-logo" src="/assets/chanak_foundation_logo_transparent.png" alt="Chanak TrainUp Education, Inc. · 501(c)(3) Public Charity"></a>
    <nav aria-label="Main navigation"><ul class="nav-links">{li}</ul></nav>
    <nav aria-label="{e(t['lang_label'])}"><ul class="langbar">{lb}</ul></nav>
  </div>
</header>
'''

def footer(lang, t):
    return f'''<footer class="site-footer">
  <div class="container">
    <p><strong>Chanak TrainUp Education, Inc.</strong> — 501(c)(3) Public Charity (509(a)(2)) — EIN 36-5154011 — UEI T1X3XNBUKSE5 — Florida Non-Profit #N25000012528 — FDACS #CH84302 — Candid Gold Seal 2026</p>
    <p class="small" style="line-height:1.4;">{e(FL_NOTICE)} {e(t['reg'])}</p>
    <!-- TODO-CPA: confirm the exact Florida/FDACS solicitation wording and the deductibility sentence -->
    <p class="small">{e(t['deduct'])}</p>
    <p class="small"><a href="/privacy.html">{e(t['privacy'])}</a> · <a href="/contact.html">{e(t['contact'])}</a> · 7901 4th St N, Ste 300, St. Petersburg, FL 33702 · <a href="mailto:info@chanakfoundation.org">info@chanakfoundation.org</a></p>
  </div>
</footer>
'''

def donate_page(lang):
    t = D[lang]
    trust = ''.join(f'<li>{e(x)}</li>' for x in t['trust'])
    form = f'''<form id="sub-form" data-lang="{lang}" data-ok="{e(t['f_ok'])}" data-err="{e(t['f_err'])}" novalidate>
        <label>{e(t['f_name'])}<input name="name" type="text" autocomplete="name" required></label>
        <label>{e(t['f_email'])}<input name="email" type="email" autocomplete="email" required></label>
        <label>{e(t['f_org'])}<input name="organization" type="text" autocomplete="organization"></label>
        <label>{e(t['f_int'])}<select name="interest"><option value="donating">{e(t['f_don'])}</option><option value="hosting">{e(t['f_host'])}</option><option value="learning">{e(t['f_more'])}</option></select></label>
        <div class="hp" aria-hidden="true"><label>Website<input name="website_hp" type="text" tabindex="-1" autocomplete="off"></label></div>
        <label class="sub-consent"><input type="checkbox" name="consent" required><span>{e(t['f_consent'])}</span></label>
        <button class="btn btn-primary" type="submit">{e(t['f_btn'])}</button>
        <p id="sub-msg" role="status" aria-live="polite"></p>
      </form>'''
    return (head(lang, t, t['title'], t['desc'], URL) + header(lang, t, URL) + f'''{t['todo']}
<main id="main">
  <section class="donate-hero"><div class="container center-copy">
    <h1>{e(t['h1'])}</h1>
    <p class="hero-lead">{e(t['lead'])}</p>
  </div></section>
  <section class="section" id="choose-gift"><div class="container"><div id="donate-flow" data-lang="{lang}" data-thanks="{THX[lang]}"></div>
    <noscript><p>JavaScript is required for the donation form. <a href="https://www.paypal.com/us/fundraiser/charity/5860862">PayPal Giving Fund</a></p></noscript></div></section>
  <section class="section alt" id="trust"><div class="container"><h2>{e(t['trust_h'])}</h2><ul>{trust}</ul></div></section>
  <section class="section" id="stay-in-touch"><div class="container center-copy"><h2>{e(t['sub_h'])}</h2>
      {form}</div></section>
</main>
''' + footer(lang, t) + '''<script src="/assets/donate.js?v=1" defer></script>
</body>
</html>
''')

def thanks_page(lang):
    t = D[lang]
    return (head(lang, t, t['thx_title'], t['thx_p'], THX, noindex=True) + header(lang, t, THX) + f'''{t['todo']}
<main id="main">
  <section class="section"><div class="container center-copy">
    <h1>{e(t['thx_h'])}</h1>
    <p id="gift-detail" class="hero-lead" aria-live="polite"></p>
    <p>{e(t['thx_p'])}</p>
    <p><a class="btn btn-primary" href="/">{e(t['thx_back'])}</a> <a class="btn btn-secondary" href="{URL[lang]}">{e(t['thx_more'])}</a></p>
  </div></section>
</main>
''' + footer(lang, t) + '''<script src="/assets/thanks.js?v=1" defer></script>
</body>
</html>
''')

if __name__ == '__main__':
    for lang in ('es', 'ko', 'fr'):
        for path, content in ((PATH[lang], donate_page(lang)), (TPATH[lang], thanks_page(lang))):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, 'w', encoding='utf-8').write(content)
            print('wrote', path)
