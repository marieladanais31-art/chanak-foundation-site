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
  noscript='JavaScript is required for the donation form.',
  title='Donate | Chanak Foundation', desc='Give to Chanak TrainUp Education, Inc., a 501(c)(3) public charity: Florida Community Pilot, Light in Historic Tarragona, or where it is needed most.',
  h1='Give to a Christ-centered microschool', lead='Choose where your gift goes. Every gift is made to Chanak TrainUp Education, Inc., a 501(c)(3) public charity.',
  nav=['About', 'Mission', 'Programs', 'Impact', 'Contact', 'Donate'], lang_label='Language', skip='Skip to content',
  trust_h='Trust and transparency',
  trust=['Chanak TrainUp Education, Inc. – IRS 501(c)(3) Public Charity 509(a)(2), EIN 36-5154011, UEI T1X3XNBUKSE5, Florida Non-Profit #N25000012528',
         'Accredited K–12 school partner – MSA-CESS Accredited, FLDOE #134620',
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
         'Centro educativo K–12 asociado – acreditado por MSA-CESS, FLDOE #134620',
         'Sello Oro de transparencia de Candid 2026',
         'Junta Directiva de tres miembros, dos de ellos independientes (sin sueldo ni empleo en la escuela)'],
  deduct='Las contribuciones son deducibles de impuestos en la medida permitida por la ley.', reg='Registro de Florida CH84302.',
  sub_h='Manténgase en contacto', f_name='Nombre', f_email='Correo electrónico', f_org='Iglesia u organización', f_int='Me interesa', f_don='Donar', f_host='Abrir una microschool', f_more='Saber más',
  f_consent='Acepto recibir correos de Chanak TrainUp Education, Inc. y entiendo que puedo darme de baja en cualquier momento. Vea nuestra Política de privacidad.', f_btn='Suscribirme',
  f_ok='¡Gracias! Revise su correo para confirmar la suscripción.', f_err='No pudimos suscribirle. Inténtelo de nuevo.', privacy='Política de privacidad', contact='Contacto',
  noscript='Se requiere JavaScript para el formulario de donación.',
  thx_title='Gracias por su donación | Chanak Foundation', thx_h='Gracias por su donación', thx_p='Recibirá un recibo por correo electrónico de Chanak TrainUp Education, Inc. No se proporcionaron bienes ni servicios a cambio de esta contribución.', thx_back='Volver a Chanak Foundation', thx_more='Hacer otra donación')
KO = dict(EN,
  title='후원하기 | Chanak Foundation', desc='501(c)(3) 공익 비영리 법인 Chanak TrainUp Education, Inc.에 후원하세요: 플로리다 커뮤니티 파일럿, 타라고나의 빛 프로젝트, 또는 가장 필요한 곳.',
  h1='그리스도 중심 마이크로 스쿨을 후원하세요', lead='후원금이 쓰일 곳을 선택하세요. 모든 후원금은 501(c)(3) 공익 비영리 법인인 Chanak TrainUp Education, Inc.에 전달됩니다.',
  lang_label='언어', skip='본문으로 건너뛰기',
  navitems=[('/ko', '홈'), ('/ko/about', '소개'), ('/ko/microschools-pilot', '플로리다 파일럿'), ('/ko/how-to-open', '설립 방법'), ('/ko/projects/tarragona', '타라고나'), ('/ko/transparency', '투명성'), ('/ko/contact', '문의'), ('/ko/donate', '후원')],
  privacy_href='/ko/privacy', contact_href='/ko/contact',
  trust_h='신뢰와 투명성',
  trust=['Chanak TrainUp Education, Inc. – IRS 501(c)(3) 공익 비영리 법인 509(a)(2), EIN 36-5154011, UEI T1X3XNBUKSE5, 플로리다 비영리법인 #N25000012528',
         '인증받은 K–12 협력 학교 – MSA-CESS 인증, FLDOE #134620',
         '2026 Candid 골드 투명성 인증',
         '이사 3인으로 구성된 이사회, 그중 2인은 독립 이사(급여 없음, 학교와 고용 관계 없음)'],
  deduct='후원금은 법이 허용하는 범위에서 세금 공제가 가능합니다.', reg='플로리다 등록번호 CH84302.',
  sub_h='소식 받기', f_name='이름', f_email='이메일', f_org='교회 또는 단체', f_int='관심 분야', f_don='후원', f_host='마이크로 스쿨 설립', f_more='더 알아보기',
  f_consent='Chanak TrainUp Education, Inc.의 이메일을 수신하는 데 동의하며, 언제든지 수신 거부할 수 있음을 이해합니다. 개인정보 처리방침을 확인하세요.', f_btn='구독하기',
  f_ok='감사합니다! 이메일을 확인하여 구독을 완료해 주세요.', f_err='구독하지 못했습니다. 다시 시도해 주세요.', privacy='개인정보 처리방침', contact='문의',
  noscript='후원 양식을 사용하려면 JavaScript가 필요합니다.',
  thx_title='후원해 주셔서 감사합니다 | Chanak Foundation', thx_h='후원해 주셔서 감사합니다', thx_p='Chanak TrainUp Education, Inc.에서 이메일로 영수증을 보내드립니다. 이 후원에 대한 대가로 제공된 재화나 서비스는 없습니다.', thx_back='Chanak Foundation으로 돌아가기', thx_more='다시 후원하기',
  todo='<!-- TODO-NATIVE-REVIEW: Korean text must be reviewed by a native reader before relying on it. -->')
FR = dict(EN,
  title='Faire un don | Chanak Foundation', desc="Faites un don à Chanak TrainUp Education, Inc., organisation publique 501(c)(3) : Florida Community Pilot, Projet Lumière à Tarragone ou là où le besoin est le plus grand.",
  h1='Soutenez une microschool centrée sur le Christ', lead="Choisissez la destination de votre don. Chaque don est fait à Chanak TrainUp Education, Inc., organisation publique 501(c)(3).",
  lang_label='Langue', skip='Aller au contenu',
  navitems=[('/fr', 'Accueil'), ('/fr/about', 'À propos'), ('/fr/microschools-pilot', 'Pilote en Floride'), ('/fr/how-to-open', 'Ouvrir une microschool'), ('/fr/projects/tarragona', 'Tarragone'), ('/fr/transparency', 'Transparence'), ('/fr/contact', 'Contact'), ('/fr/donate', 'Faire un don')],
  privacy_href='/fr/privacy', contact_href='/fr/contact',
  trust_h='Confiance et transparence',
  trust=['Chanak TrainUp Education, Inc. – organisation publique IRS 501(c)(3) 509(a)(2), EIN 36-5154011, UEI T1X3XNBUKSE5, association à but non lucratif de Floride n° N25000012528',
         'École partenaire K–12 accréditée – accréditation MSA-CESS, FLDOE n° 134620',
         "Sceau d'or de transparence Candid 2026",
         "Conseil d'administration de trois membres, dont deux indépendants (sans salaire ni emploi à l'école)"],
  deduct="Les contributions sont déductibles d'impôts dans la mesure permise par la loi.", reg='Enregistrement en Floride CH84302.',
  sub_h='Restons en contact', f_name='Nom', f_email='Courriel', f_org='Église ou organisation', f_int='Je suis intéressé(e) par', f_don='Faire un don', f_host='Ouvrir une microschool', f_more='En savoir plus',
  f_consent="J'accepte de recevoir des courriels de Chanak TrainUp Education, Inc. et je comprends que je peux me désabonner à tout moment. Consultez notre politique de confidentialité.", f_btn="S'abonner",
  f_ok='Merci ! Veuillez vérifier votre courriel pour confirmer votre abonnement.', f_err="Nous n'avons pas pu vous abonner. Veuillez réessayer.", privacy='Politique de confidentialité', contact='Contact',
  noscript='JavaScript est requis pour le formulaire de don.',
  thx_title='Merci pour votre don | Chanak Foundation', thx_h='Merci pour votre don', thx_p="Vous recevrez un reçu par courriel de Chanak TrainUp Education, Inc. Aucun bien ni service n'a été fourni en échange de cette contribution.", thx_back='Retour à Chanak Foundation', thx_more='Faire un autre don',
  todo='<!-- TODO-NATIVE-REVIEW: French text must be reviewed by a native reader before relying on it. -->')
D = {'en': EN, 'es': ES, 'ko': KO, 'fr': FR}
HOME = {'en': '/', 'es': '/es', 'ko': '/ko', 'fr': '/fr'}
PATH = {'es': 'es/donate/index.html', 'ko': 'ko/donate/index.html', 'fr': 'fr/donate/index.html'}
TPATH = {'es': 'es/gracias/index.html', 'ko': 'ko/thank-you/index.html', 'fr': 'fr/merci/index.html'}
e = html.escape

def clean(u):
    return u if u == '/' else u.rstrip('/')

def head(lang, t, title, desc, url_map, noindex=False):
    alts = ''.join(f'  <link rel="alternate" hreflang="{l}" href="{SITE}{clean(u)}">\n' for l, u in url_map.items())
    if 'en' in url_map: alts += f'  <link rel="alternate" hreflang="x-default" href="{SITE}{clean(url_map["en"])}">\n'
    fonts = '  <link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700&display=swap">\n' if lang == 'ko' else ''
    robots = '  <meta name="robots" content="noindex">\n' if noindex else ''
    conv = '''<!-- Google Ads conversion: Donación completada (inline on purpose; no personal data) -->
<script>if (typeof gtag === 'function') { gtag('event', 'conversion', { 'send_to': 'AW-18109980849/OJC0CI7GvqQdELHBwbtD' }); }</script>
''' if noindex else ''
    return f'''<!doctype html>
<html lang="{lang}" data-static-locale>
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
<script async src="https://www.googletagmanager.com/gtag/js?id=AW-18109980849"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','AW-18109980849');</script>
{conv}  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}" />
{robots}  <link rel="canonical" href="{SITE}{clean(url_map[lang])}">
{alts}{fonts}  <link rel="stylesheet" href="/styles.css?v=20261204layout" />
  <link rel="stylesheet" href="/assets/donate.css?v=1" />
  <link rel="icon" type="image/svg+xml" href="/assets/chanak_logo_embedded.svg">
  <link rel="manifest" href="/site.webmanifest">
  <script src="/site.js?v=20261204layout" defer></script>
</head>
'''

def header(lang, t, urlmap):
    if t.get('navitems'):
        items = t['navitems']
        li = ''.join(f'<li><a href="{h}">{e(x)}</a></li>' for h, x in items[:-1])
        h, x = items[-1]
        li += f'<li><a class="is-active" href="{h}" style="background-color:#C9A84C;color:#fff;padding:8px 16px;border-radius:4px;font-weight:bold;">{e(x)}</a></li>'
    else:
        n = t['nav']; links = ['/about.html', '/mission.html', '/programs.html', '/impact.html', '/contact.html']
        li = ''.join(f'<li><a href="{h}">{e(x)}</a></li>' for h, x in zip(links, n[:5]))
        li += f'<li><a class="is-active" href="{URL[lang]}" style="background-color:#C9A84C;color:#fff;padding:8px 16px;border-radius:4px;font-weight:bold;">{e(n[5])}</a></li>'
    names = {'en': 'English', 'es': 'Español', 'ko': '한국어', 'fr': 'Français'}
    cur_attr = ' aria-current="true"'
    lb = ''.join('<li><a href="%s" hreflang="%s" lang="%s"%s>%s</a></li>' % (clean(urlmap[l]), l, l, cur_attr if l == lang else '', names[l]) for l in ('en', 'es', 'ko', 'fr') if l in urlmap)
    return f'''<body>
<a class="sr-only" href="#main">{e(t['skip'])}</a>
<header class="site-header">
  <div class="container nav-wrap">
    <a class="brand" href="{HOME[lang]}" aria-label="Chanak Foundation"><img class="brand-logo" src="/assets/chanak_foundation_logo_transparent.png" alt="Chanak TrainUp Education, Inc. · 501(c)(3) Public Charity"></a>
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
    <p class="small"><a href="{t.get('privacy_href','/privacy.html')}">{e(t['privacy'])}</a> · <a href="{t.get('contact_href','/contact.html')}">{e(t['contact'])}</a> · 7901 4th St N, Ste 300, St. Petersburg, FL 33702 · <a href="mailto:info@chanakfoundation.org">info@chanakfoundation.org</a></p>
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
  <section class="donate-hero foundation-page-intro"><div class="container center-copy">
    <h1>{e(t['h1'])}</h1>
    <p class="hero-lead">{e(t['lead'])}</p>
  </div></section>
  <section class="section" id="choose-gift"><div class="container"><div id="donate-flow" data-lang="{lang}" data-thanks="{THX[lang]}"></div>
    <noscript><p>{e(t['noscript'])} <a href="https://www.paypal.com/us/fundraiser/charity/5860862">PayPal Giving Fund</a></p></noscript></div></section>
  <section class="section alt" id="trust"><div class="container"><h2>{e(t['trust_h'])}</h2><ul>{trust}</ul></div></section>
  <section class="section" id="stay-in-touch"><div class="container center-copy"><h2>{e(t['sub_h'])}</h2>
      {form}</div></section>
</main>
''' + footer(lang, t) + '''<script src="/assets/donate.js?v=2" defer></script>
</body>
</html>
''')

def thanks_page(lang):
    t = D[lang]
    return (head(lang, t, t['thx_title'], t['thx_p'], THX, noindex=True) + header(lang, t, THX) + f'''{t['todo']}
<main id="main">
  <section class="section"><div class="container center-copy">
    <h1>{e(t['thx_h'])}</h1>
    <p>{e(t['thx_p'])}</p>
    <p><a class="btn btn-primary" href="/">{e(t['thx_back'])}</a> <a class="btn btn-secondary" href="{URL[lang]}">{e(t['thx_more'])}</a></p>
  </div></section>
</main>
''' + footer(lang, t) + '''</body>
</html>
''')

if __name__ == '__main__':
    for lang in ('es', 'ko', 'fr'):
        for path, content in ((PATH[lang], donate_page(lang)), (TPATH[lang], thanks_page(lang))):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, 'w', encoding='utf-8').write(content)
            print('wrote', path)
