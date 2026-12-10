#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Builds Home, Florida Community Pilot, How to open and Project Luz in Tarragona in EN/ES/KO/FR from the owner's final copy.
KO/FR: only texts supplied by the owner are used; sections not supplied are omitted (listed in the report) and the page carries
TODO-NATIVE-REVIEW (internal HTML comment, not visible). Run: python3 scripts/build_copy_pages.py"""
import os, re, html, json, sys
sys.path.insert(0, os.path.dirname(__file__))
import build_donate_pages as B
e = html.escape
SITE = B.SITE
PFX = {'en': '', 'es': '/es', 'ko': '/ko', 'fr': '/fr'}
URLS = {
  'home':  {'en': '/', 'es': '/es', 'ko': '/ko', 'fr': '/fr'},
  'pilot': {l: PFX[l] + '/microschools-pilot' for l in PFX},
  'how':   {l: PFX[l] + '/how-to-open' for l in PFX},
  'tarr':  {l: PFX[l] + '/projects/tarragona' for l in PFX},
  'about': {'en': '/about', 'ko': '/ko/about', 'fr': '/fr/about'},
  'transp': {'ko': '/ko/transparency', 'fr': '/fr/transparency'},
  'privacy': {'en': '/privacy', 'ko': '/ko/privacy', 'fr': '/fr/privacy'},
  'contact': {'en': '/contact', 'ko': '/ko/contact', 'fr': '/fr/contact'},
}
STRIPE_FL = 'https://buy.stripe.com/8x2eVe7NffNHgA060267S0m'   # Florida Community Pilot (redirects to /thank-you)
STRIPE_TA = 'https://buy.stripe.com/8x28wQ3wZ30VcjK3RU67S0f'   # Project Luz in Tarragona (redirects to /thank-you)
def out_path(url): return (url.strip('/') + '/index.html') if url.strip('/') else 'index.html'
def inline(s):
    s = e(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', s)
    return s
def money(lang, n):
    s = f'{n:,}'
    if lang == 'es': return '$' + s.replace(',', '.')
    if lang == 'fr': return s.replace(',', ' ') + ' $'
    return '$' + s

def sub_form(lang, fund):
    t = B.D[lang]
    return f'''<form id="sub-form" data-lang="{lang}" data-fund="{fund}" data-ok="{e(t['f_ok'])}" data-err="{e(t['f_err'])}" novalidate>
        <label>{e(t['f_name'])}<input name="name" type="text" autocomplete="name" required></label>
        <label>{e(t['f_email'])}<input name="email" type="email" autocomplete="email" required></label>
        <label>{e(t['f_org'])}<input name="organization" type="text" autocomplete="organization"></label>
        <label>{e(t['f_int'])}<select name="interest"><option value="donating">{e(t['f_don'])}</option><option value="hosting">{e(t['f_host'])}</option><option value="learning">{e(t['f_more'])}</option></select></label>
        <div class="hp" aria-hidden="true"><label>Website<input name="website_hp" type="text" tabindex="-1" autocomplete="off"></label></div>
        <label class="sub-consent"><input type="checkbox" name="consent" required><span>{e(t['f_consent'])}</span></label>
        <button class="btn btn-primary" type="submit">{e(t['f_btn'])}</button>
        <p id="sub-msg" role="status" aria-live="polite"></p>
      </form>'''

def render(lang, blocks):
    o = ['<section class="section"><div class="container prose">']
    for b in blocks:
        k = b[0]
        if k == 'sec': o.append('</div></section><section class="section%s"><div class="container prose">' % (' alt' if b[1] == 'alt' else ''))
        elif k == 'h1': o.append(f'<h1>{inline(b[1])}</h1>')
        elif k == 'lead': o.append(f'<p class="hero-lead">{inline(b[1])}</p>')
        elif k == 'h2': o.append(f'<h2>{inline(b[1])}</h2>')
        elif k == 'p': o.append(f'<p>{inline(b[1])}</p>')
        elif k == 'small': o.append(f'<p class="small">{inline(b[1])}</p>')
        elif k == 'ul': o.append('<ul>' + ''.join(f'<li>{inline(x)}</li>' for x in b[1]) + '</ul>')
        elif k == 'ol': o.append('<ol>' + ''.join(f'<li>{inline(x)}</li>' for x in b[1]) + '</ol>')
        elif k == 'table':
            head, rows = b[1], b[2]; total = len(b) > 3 and b[3]
            tr = ''
            for i, r in enumerate(rows):
                last = total and i == len(rows) - 1
                tag = 'th' if last else 'td'
                tr += '<tr>' + ''.join(f'<{tag}>{c if c.startswith("<a ") else inline(c)}</{tag}>' for c in r) + '</tr>'
            o.append('<div class="tbl"><table><thead><tr>' + ''.join(f'<th scope="col">{inline(h)}</th>' for h in head) + f'</tr></thead><tbody>{tr}</tbody></table></div>')
        elif k == 'cta': o.append('<p class="cta-row">' + ' '.join(f'<a class="btn btn-{c}" href="{h}">{inline(l)}</a>' for l, h, c in b[1]) + '</p>')
        elif k == 'form': o.append(f'<div id="stay-in-touch"><h2>{e(B.D[lang]["sub_h"])}</h2>{sub_form(lang, b[1])}</div>')
        elif k == 'raw': o.append(b[1])
    o.append('</div></section>')
    return '\n'.join(o)

def build(page, lang, title, desc, blocks, todo=''):
    t = B.D[lang]
    urlmap = URLS[page]
    ld = ''
    if page == 'home':
        ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "NGO", "name": "Chanak TrainUp Education, Inc.", "url": SITE + "/", "logo": SITE + "/assets/chanak_foundation_logo_transparent.png", "taxID": "36-5154011", "address": {"@type": "PostalAddress", "streetAddress": "7901 4th St N, Ste 300", "addressLocality": "St. Petersburg", "addressRegion": "FL", "postalCode": "33702", "addressCountry": "US"}}, ensure_ascii=False) + '</script>\n'
    doc = B.head(lang, t, title, desc, urlmap).replace('</head>', ld + '</head>')
    doc += B.header(lang, t, urlmap) + (todo + '\n' if todo else '') + '<main id="main">\n' + render(lang, blocks) + '\n</main>\n' + B.footer(lang, t)
    doc += '<script src="/assets/donate.js?v=2" defer></script>\n</body>\n</html>\n'
    p = out_path(urlmap[lang]); os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    open(p, 'w', encoding='utf-8').write(doc); print('wrote', p)

D = lambda lang, fund, amt=None: B.URL[lang] + '?fund=' + fund + (f'&amount={amt}' if amt else '')

# ------------------------------------------------------------------ ENGLISH
def en():
    L = 'en'
    home = [('h1', 'Christ-centered microschools for families who are ready to learn, and need a bridge to start.'),
      ('lead', 'Chanak Foundation helps churches and community partners open small, accredited, Christ-centered microschools, and helps low-income Hispanic families bridge the gap while their education scholarship funds activate.'),
      ('cta', [('Donate now', B.URL[L], 'gold'), ('See the Florida Community Pilot', URLS['pilot'][L], 'secondary')]),
      ('sec', 'alt'), ('h2', 'The need'), ('p', 'Many families qualify for state education scholarships, but funds can take weeks or months to activate. In that gap, children wait. Our pilot gives eligible families a bridge so learning starts on time.'),
      ('h2', 'What we do'),
      ('ul', ['**Small cohorts.** Microschools of 5 to 25 students, led by trained local Coordinators and Mentors.',
              '**Accredited learning.** Mastery-based K–12 learning delivered with our accredited school partner (MSA-CESS Accredited, FLDOE #134620), with an 80% mastery standard before students advance.',
              '**Host partners.** Churches and community entities provide the classroom; Chanak provides the curriculum, training, student records and compliance.',
              '**Our 60/20/20 model.** 60% U.S. core academics, 20% local and bilingual extension, 20% Life Skills and biblical leadership.']),
      ('sec', ''), ('h2', 'Florida Community Pilot'),
      ('p', 'We are opening one pilot microschool in Florida for 8 to 12 students, with room to grow to 20–25 seats, within 60 to 90 days (target: Q1 / Spring 2027). A $10,000 seed budget covers the first three months.'),
      ('cta', [('See the full pilot plan', URLS['pilot'][L], 'secondary')]),
      ('h2', 'Where your gift goes'),
      ('p', 'For the $10,000 pilot budget: $4,500 bridge scholarships, $2,500 classroom readiness and equipment, $2,000 Coordinator and Mentor training and safeguarding, $1,000 learning platform, diagnostics and operating coverage.'),
      ('sec', 'alt'), ('h2', 'Help a child start learning on time'),
      ('table', ['Your gift', 'What it makes possible'], [[f'<a href="{D(L,"florida-pilot",a)}">{money(L,a)}</a>', d] for a, d in [(50, 'Learning platform and diagnostic assessments'), (150, "A family's bridge scholarship while ESA funds activate"), (500, 'Classroom equipment: tablets and STEM kits'), (1500, 'Coordinator and Mentor training, background checks and safeguarding'), (2500, 'Readiness of a host site and its classroom'), (5000, 'Bridge scholarships for several eligible families')]]),
      ('p', 'Or choose any amount.'), ('cta', [('Give today and open a classroom door', D(L, 'florida-pilot'), 'gold')]),
      ('sec', ''), ('h2', 'Trust and transparency'), ('ul', B.EN['trust']),
      ('sec', 'alt'), ('form', 'general')]
    build('home', L, 'Chanak Foundation | Christ-centered microschools in Florida', 'Chanak Foundation helps churches and community partners open small, accredited, Christ-centered microschools, and bridges the gap for low-income families while education scholarship funds activate.', home)
    pilot = [('h1', 'Florida Community Pilot: a $10,000, three-month start for a church-hosted microschool'),
      ('lead', 'One pilot microschool in Florida will serve 8 to 12 students, with room to grow to 20–25 seats, starting within 60 to 90 days (target: Q1 / Spring 2027).'),
      ('h2', 'Not in Florida? Churches and family groups in any U.S. state'), ('p', 'The pilot and budget on this page are for Florida. Churches, ministries and family groups in any U.S. state can also contact us to explore opening a microschool. Legal requirements differ from state to state and are reviewed before anything starts. Chanak is an approved education provider in school-choice and ESA programs in Florida, Arizona, Alabama, Utah, Wyoming, South Carolina and New Hampshire; each state decides who is eligible and when. Elsewhere, a microschool does not rely on those funds.'),
      ('cta', [('How to open a microschool', URLS['how'][L], 'secondary'), ('Contact us', '/contact.html', 'secondary')]),
      ('h2', 'How it works'),
      ('p', 'Every site operates under one IRS-recognized 501(c)(3), Chanak TrainUp Education, Inc., through a local affiliation agreement with a church or community entity that provides the classroom. Our accredited school partner (MSA-CESS Accredited K–12, FLDOE #134620) provides the curriculum, central student records, training and compliance. Locally recruited Coordinators (on site) and Mentors (academic and personal support) are trained and certified by Chanak.'),
      ('h2', 'Phase 1 seed budget (first three months)'),
      ('table', ['Use of funds', 'Amount', 'What it covers'], [
        ['Bridge scholarships', '$4,500', 'Direct support for students from low-income families (at or below 185% of the federal poverty level) while their ESA funds activate'],
        ['Host-site readiness and equipment', '$2,500', "Adapting the host's existing space; basic classroom equipment (tablets and STEM kits)"],
        ['Coordinator and Mentor training', '$2,000', 'Training and certification of two local Coordinators and Mentors, including background checks and safeguarding'],
        ['Platform, diagnostics and coverage', '$1,000', 'Student information system, diagnostic assessments and operating insurance for 12 weeks'],
        ['Total', '$10,000', '']], True),
      ('sec', 'alt'), ('h2', 'Phase 2 (2027–2028)'),
      ('p', 'We plan to grow through local affiliations to 3 or 4 sites and 40 to 60 seats, building on the seven states where Chanak is an approved education provider in school-choice and ESA programs: Florida, Arizona, Alabama, Utah, Wyoming, South Carolina and New Hampshire.'),
      ('h2', 'Who we serve'), ('p', 'Our commitment is that at least one-third of pilot students come from households at or below 185% of the federal poverty level, and we expect the share could reach about half, mostly Hispanic and working-class families.'),
      ('h2', 'Path to sustainability'), ('p', 'From the fourth month, we expect ESA funds and family contributions to cover ordinary operations, so that philanthropy is no more than about 15% of the budget at scale. These are projections that we will report against openly.'),
      ('h2', 'Governance'), ('p', 'A board of three, two of them independent; Candid 2026 Gold Seal of Transparency.'),
      ('cta', [('Give to the pilot', STRIPE_FL, 'gold'), ('Host a microschool', URLS['how'][L], 'secondary'), ('Contact us', '/contact.html', 'secondary')])]
    build('pilot', L, 'Florida Community Pilot | Chanak Foundation', 'A $10,000, three-month start for one church-hosted, accredited, Christ-centered microschool in Florida serving 8 to 12 students.', pilot)
    how = [('h1', 'How to Open a Microschool with Chanak Foundation'),
      ('lead', 'Two simple routes. In both, Chanak handles the student records system, the scholarship administration and compliance, so you can focus on the children.'),
      ('h2', 'Route 1: Church or host entity (from 5 families)'),
      ('ol', ['**Tell us about your group.** A church, ministry or community entity with at least 5 families interested in a small, Christ-centered school.',
              '**We review your space and readiness.** Safe classroom space, local requirements, and background checks and safeguarding for adults who will work with students.',
              '**Sign a local affiliation agreement.** Your organization keeps its own identity; the school operates under Chanak\'s single 501(c)(3).',
              '**Train your team.** Chanak trains and certifies your Coordinator (on site) and Mentors (academic and personal support).',
              '**Open.** Diagnostics place each student, and learning starts in cohorts of 5 to 25 students.']),
      ('p', '**What your organization does not carry:** the student information system, ESA or scholarship billing, and academic record-keeping. Chanak does that centrally.'),
      ('cta', [('Register your group', '/contact.html', 'gold')]),
      ('sec', 'alt'), ('h2', 'Route 2: Families in the seven ESA states'),
      ('p', 'Families in Florida, Arizona, Alabama, Utah, Wyoming, South Carolina and New Hampshire can tell us they would like a microschool near them. We connect interested families with host sites that are opening or planning to open, and explain how their state scholarship works.'),
      ('cta', [('Tell us you are interested', '/contact.html', 'gold')]),
      ('h2', 'Good to know'),
      ('ul', ['Microschools are not independent campuses: accreditation belongs to the accredited school partner of Chanak, and every site is supervised by Chanak.', 'ESA use applies only in states where Chanak is an approved provider and only for approved services.', 'Opening depends on local requirements and readiness; we never promise a date before the site is cleared.']),
      ('sec', ''), ('form', 'florida-pilot')]
    build('how', L, 'How to Open a Microschool | Chanak Foundation', 'Two routes to open a Christ-centered microschool with Chanak Foundation: as a church or host entity (from 5 families) or as a family in the seven ESA states.', how)
    tarr = [('h1', 'Project Luz in Tarragona: an accredited Christ-centered school for families and missionary children'),
      ('lead', 'In partnership with Asociación Cristiana EducaFe (Spain), Chanak Foundation is raising $50,000 (about €46,000) for the first full year of a small, accredited K–12 microschool in Tarragona for 8 to 12 students.'),
      ('h2', 'Why Tarragona'),
      ('p', 'Tarragona was Tarraco, capital of the Roman province of Hispania Tarraconensis. Paul wrote to the church in Rome of his plan to travel to Spain (Romans 15:24–28). Today Catalonia is a proud, culturally rich community in which evangelical Christians are few: about 3.6% of the population of Catalonia (2023), and only 0.54% of the Catalan people group according to Joshua Project. Families who want a Christ-centered education for their children have almost no options. Missionary families serving in the region also need accredited K–12 education for their children without leaving the field.'),
      ('h2', 'What the school offers'),
      ('p', 'Our accredited school partner (MSA-CESS Accredited K–12; Florida DOE #134620) provides the curriculum, records and training; Coordinators and Mentors are trained and certified by Chanak. In Spain there are no ESA funds, so this project depends on gifts and on a scholarship fund for local families and missionary children (MKs). Opening depends on the municipal licences and the educational authorization that Spanish law requires.'),
      ('sec', 'alt'), ('h2', 'Year-1 goal: $50,000'),
      ('table', ['Use of funds', 'Amount'], [["Architect's technical project (about €6,000) and City Hall fees and licences", '$9,500'], ['Building work and adaptation of the premises for teaching use', '$12,500'], ['One year\'s rent of premises in Tarragona and deposit (if a local church donates space, this amount goes entirely to scholarships)', '$12,000'], ['Training of 2 Coordinators and Mentors, digital equipment, and SIS and MSA-CESS licences', '$7,000'], ['Year-1 scholarship fund for local families and missionary children', '$9,000'], ['Total', '$50,000']], True),
      ('h2', 'Give'),
      ('raw', '<p class="cta-row">' + ' '.join(f'<a class="btn btn-secondary" href="{D(L,"tarragona",a)}">{money(L,a)}</a>' for a in [50, 250, 1000, 2500, 5000, 10000]) + f' <a class="btn btn-gold" href="{STRIPE_TA}">Other amount</a></p>'),
      ('p', 'Gifts are made to Chanak TrainUp Education, Inc. (501(c)(3), EIN 36-5154011), which directs the funds for this project with Asociación Cristiana EducaFe under a written agreement.'),
      ('sec', ''), ('form', 'tarragona'),
      ('small', 'Sources: Joshua Project, Catalonian in Spain (no as-of year shown); ARA, 29 Oct 2025 (3.6%, 2023 data).')]
    build('tarr', L, 'Project Luz in Tarragona | Chanak Foundation', 'Chanak Foundation and Asociación Cristiana EducaFe are raising $50,000 for the first year of an accredited, Christ-centered K–12 microschool in Tarragona, Spain.', tarr)

# ------------------------------------------------------------------ SPANISH
def es():
    L = 'es'
    home = [('h1', 'Microschools cristianas para familias que quieren aprender y necesitan un puente para empezar.'),
      ('lead', 'Chanak Foundation ayuda a iglesias y entidades comunitarias a abrir pequeñas microschools acreditadas y centradas en Cristo, y ayuda a familias hispanas de bajos ingresos a cubrir el tiempo que tardan en activarse sus fondos de becas educativas.'),
      ('cta', [('Donar ahora', B.URL[L], 'gold'), ('Ver el Piloto Comunitario en Florida', URLS['pilot'][L], 'secondary')]),
      ('sec', 'alt'), ('h2', 'La necesidad'), ('p', 'Muchas familias califican para becas estatales de educación, pero los fondos pueden tardar semanas o meses en activarse. En ese intervalo, los niños esperan. Nuestro piloto ofrece a las familias elegibles un puente para que el aprendizaje empiece a tiempo.'),
      ('h2', 'Qué hacemos'),
      ('ul', ['**Grupos pequeños.** Microschools de 5 a 25 estudiantes, dirigidas por Coordinadores y Mentores locales formados por Chanak.',
              '**Aprendizaje acreditado.** Aprendizaje por dominio de K–12 con nuestro centro educativo asociado (acreditado por MSA-CESS, FLDOE #134620), con un estándar de dominio del 80 % antes de avanzar.',
              '**Socios anfitriones.** Iglesias y entidades comunitarias aportan el aula; Chanak aporta el currículo, la formación, los registros de los estudiantes y el cumplimiento normativo.',
              '**Modelo 60/20/20.** 60 % académico estadounidense, 20 % extensión local y bilingüe, 20 % Life Skills y liderazgo bíblico.']),
      ('sec', ''), ('h2', 'Piloto Comunitario en Florida'),
      ('p', 'Abriremos una microschool piloto en Florida para 8 a 12 estudiantes, con capacidad de crecer a 20–25 plazas, en 60 a 90 días (objetivo: primer trimestre / primavera de 2027). Un presupuesto semilla de $10,000 cubre los tres primeros meses.'),
      ('cta', [('Ver el plan completo del piloto', URLS['pilot'][L], 'secondary')]),
      ('sec', 'alt'), ('h2', 'Ayude a que un niño empiece a aprender a tiempo'),
      ('table', ['Su donación', 'Lo que hace posible'], [[f'<a href="{D(L,"florida-pilot",a)}">{money(L,a)}</a>', d] for a, d in [(50, 'Plataforma de aprendizaje y evaluaciones diagnósticas'), (150, 'La beca puente de una familia mientras se activan sus fondos ESA'), (500, 'Equipamiento del aula: tabletas y kits STEM'), (1500, 'Formación de Coordinadores y Mentores, verificación de antecedentes y protección infantil'), (2500, 'Preparación de una sede anfitriona y su aula'), (5000, 'Becas puente para varias familias elegibles')]]),
      ('p', 'También puede elegir otra cantidad.'), ('cta', [('Done hoy y abra la puerta de un aula', D(L, 'florida-pilot'), 'gold')]),
      ('sec', ''), ('h2', 'Confianza y transparencia'), ('ul', B.ES['trust']),
      ('sec', 'alt'), ('form', 'general')]
    build('home', L, 'Chanak Foundation | Microschools cristianas en Florida', 'Chanak Foundation ayuda a iglesias y entidades comunitarias a abrir microschools acreditadas y centradas en Cristo, y ayuda a familias de bajos ingresos mientras se activan sus fondos de becas.', home)
    pilot = [('h1', 'Piloto Comunitario en Florida: $10,000 y tres meses para empezar una microschool en una iglesia'),
      ('lead', 'Una microschool piloto en Florida atenderá a 8 a 12 estudiantes, con capacidad de crecer a 20–25 plazas, en 60 a 90 días (objetivo: primer trimestre / primavera de 2027). Todas las sedes operan bajo una única organización 501(c)(3), Chanak TrainUp Education, Inc., mediante un acuerdo local de afiliación con una iglesia o entidad comunitaria que aporta el aula.'),
      ('h2', '¿No está en Florida? Iglesias y grupos de familias de cualquier estado'), ('p', 'El piloto y el presupuesto de esta página son para Florida. Las iglesias, ministerios y grupos de familias de cualquier estado de EE. UU. también pueden escribirnos para valorar abrir una microschool. Los requisitos legales cambian según el estado y se revisan antes de empezar. Chanak es proveedor aprobado en programas de elección escolar y ESA de Florida, Arizona, Alabama, Utah, Wyoming, Carolina del Sur y New Hampshire; cada estado decide quién puede participar y cuándo. En los demás, la microschool no cuenta con esos fondos.'),
      ('cta', [('Cómo abrir una microschool', URLS['how'][L], 'secondary'), ('Contáctenos', '/contact.html', 'secondary')]),
      ('h2', 'Uso de los fondos'),
      ('table', ['Uso de los fondos', 'Monto', 'Qué cubre'], [
        ['Becas puente', '$4,500', 'Apoyo directo a estudiantes de familias de bajos ingresos (hasta el 185 % del nivel federal de pobreza) mientras se activan sus fondos ESA'],
        ['Preparación de la sede y equipamiento', '$2,500', 'Adecuación del espacio existente; equipamiento básico del aula (tabletas y kits STEM)'],
        ['Formación de Coordinadores y Mentores', '$2,000', 'Formación y certificación de dos Coordinadores y Mentores locales, con verificación de antecedentes y protección infantil'],
        ['Plataforma, diagnósticos y cobertura', '$1,000', 'Sistema de información estudiantil, evaluaciones diagnósticas y póliza operativa por 12 semanas'],
        ['Total', '$10,000', '']], True),
      ('sec', 'alt'), ('h2', 'Fase 2 (2027–2028)'), ('p', 'Crecer mediante afiliaciones locales a 3 o 4 sedes y de 40 a 60 plazas, aprovechando los siete estados donde Chanak es proveedor aprobado en programas de elección escolar y ESA: Florida, Arizona, Alabama, Utah, Wyoming, Carolina del Sur y New Hampshire.'),
      ('h2', 'A quién servimos'), ('p', 'Nuestro compromiso es que al menos un tercio de los estudiantes del piloto provenga de hogares con ingresos de hasta el 185 % del nivel federal de pobreza; esperamos que la proporción pueda llegar a cerca de la mitad.'),
      ('h2', 'Camino hacia la sostenibilidad'), ('p', 'A partir del cuarto mes esperamos que los fondos ESA y las aportaciones familiares cubran la operación ordinaria, de modo que la filantropía sea como máximo alrededor del 15 % del presupuesto a escala. Son proyecciones sobre las que informaremos con transparencia.'),
      ('cta', [('Donar al piloto', STRIPE_FL, 'gold'), ('Abrir una microschool', URLS['how'][L], 'secondary'), ('Contáctenos', '/contact.html', 'secondary')])]
    build('pilot', L, 'Piloto Comunitario en Florida | Chanak Foundation', 'Un inicio de $10,000 y tres meses para una microschool acreditada y centrada en Cristo, acogida por una iglesia en Florida, para 8 a 12 estudiantes.', pilot)
    how = [('h1', 'Cómo abrir una Microschool con Chanak Foundation'),
      ('lead', 'Dos rutas sencillas. En ambas, Chanak se encarga del sistema de registros estudiantiles, de la administración de las becas y del cumplimiento normativo, para que usted se concentre en los niños.'),
      ('h2', 'Ruta 1: Iglesia o entidad anfitriona (desde 5 familias)'),
      ('ol', ['**Cuéntenos sobre su grupo.** Una iglesia, ministerio o entidad comunitaria con al menos 5 familias interesadas en una escuela pequeña centrada en Cristo.',
              '**Revisamos su espacio y su preparación.** Aula segura, requisitos locales, verificación de antecedentes y protección infantil para los adultos que trabajarán con los estudiantes.',
              '**Firme un acuerdo local de afiliación.** Su organización conserva su identidad; la escuela opera bajo la única 501(c)(3) de Chanak.',
              '**Forme a su equipo.** Chanak forma y certifica a su Coordinador (presencial en la sede) y a sus Mentores (acompañamiento académico y personal).',
              '**Abra.** Las pruebas diagnósticas ubican a cada estudiante y el aprendizaje comienza en grupos de 5 a 25 estudiantes.']),
      ('p', '**Lo que su organización no tiene que asumir:** el sistema de información estudiantil, la facturación de ESA o becas y los registros académicos. Chanak lo gestiona de forma centralizada.'),
      ('cta', [('Registre su grupo', '/contact.html', 'gold')]),
      ('sec', 'alt'), ('h2', 'Ruta 2: Familias en los siete estados ESA'),
      ('p', 'Las familias de Florida, Arizona, Alabama, Utah, Wyoming, Carolina del Sur y New Hampshire pueden decirnos que desean una microschool cerca de ellas. Conectamos a las familias interesadas con sedes anfitrionas que están por abrir y les explicamos cómo funciona su beca estatal.'),
      ('cta', [('Díganos que le interesa', '/contact.html', 'gold')]),
      ('h2', 'Conviene saber'),
      ('ul', ['Las microschools no son campus independientes: la acreditación pertenece al centro educativo asociado de Chanak y cada sede está supervisada por Chanak.', 'El uso de ESA aplica solo en los estados donde Chanak es proveedor aprobado y solo para servicios aprobados.', 'La apertura depende de los requisitos locales; nunca prometemos fecha antes de que la sede esté autorizada.']),
      ('sec', ''), ('form', 'florida-pilot')]
    build('how', L, 'Cómo abrir una Microschool | Chanak Foundation', 'Dos rutas para abrir una microschool centrada en Cristo con Chanak Foundation: como iglesia o entidad anfitriona (desde 5 familias) o como familia en los siete estados ESA.', how)
    tarr = [('h1', 'Proyecto Luz en Tarragona: una escuela acreditada y centrada en Cristo para familias e hijos de misioneros'),
      ('lead', 'En alianza con la Asociación Cristiana EducaFe (España), Chanak Foundation reúne $50.000 USD (unos 46.000 €) para el primer año completo de una microschool K–12 acreditada en Tarragona, para 8 a 12 estudiantes.'),
      ('h2', 'Por qué Tarragona'),
      ('p', 'Tarragona fue Tarraco, capital de la provincia romana de la Hispania Tarraconense. Pablo escribió a la iglesia de Roma que pensaba viajar a España (Romanos 15:24–28). Hoy Cataluña es una comunidad orgullosa y de rica cultura en la que los cristianos evangélicos son pocos: alrededor del 3,6 % de la población de Cataluña (2023) y solo el 0,54 % del pueblo catalán según Joshua Project. Las familias que desean una educación centrada en Cristo para sus hijos casi no tienen opciones. Las familias misioneras que sirven en la región también necesitan una educación K–12 acreditada para sus hijos sin tener que dejar el campo.'),
      ('h2', 'Qué ofrece la escuela'),
      ('p', 'Nuestro centro educativo asociado (K–12 acreditado por MSA-CESS; FLDOE #134620) aporta el currículo, los registros y la formación; los Coordinadores y Mentores son formados y certificados por Chanak. En España no existen fondos ESA, por lo que este proyecto depende de donaciones y de un fondo de becas para familias locales e hijos de misioneros (MK). La apertura depende de las licencias municipales y de la autorización educativa que exige la ley española.'),
      ('sec', 'alt'), ('h2', 'Meta del año 1: $50.000'),
      ('table', ['Destino de los fondos', 'Importe'], [['Proyecto técnico de arquitecto (unos 6.000 €) y tasas y licencias municipales', '$9.500'], ['Obras y adecuación del local para uso docente', '$12.500'], ['Alquiler anual del local en Tarragona y fianza (si una iglesia local cede el espacio, este importe pasa íntegramente a becas)', '$12.000'], ['Formación de 2 Coordinadores y Mentores, equipamiento digital y licencias SIS y MSA-CESS', '$7.000'], ['Fondo de becas del año 1 para familias locales e hijos de misioneros', '$9.000'], ['Total', '$50.000']], True),
      ('h2', 'Dona'),
      ('raw', '<p class="cta-row">' + ' '.join(f'<a class="btn btn-secondary" href="{D(L,"tarragona",a)}">{money(L,a)}</a>' for a in [50, 250, 1000, 2500, 5000, 10000]) + f' <a class="btn btn-gold" href="{STRIPE_TA}">Otra cantidad</a></p>'),
      ('p', 'Las donaciones se hacen a Chanak TrainUp Education, Inc. (501(c)(3), EIN 36-5154011), que dirige los fondos de este proyecto junto con la Asociación Cristiana EducaFe mediante un acuerdo escrito.'),
      ('sec', ''), ('form', 'tarragona'),
      ('small', 'Fuentes: Joshua Project, Catalonian en España (sin año indicado); ARA, 29 oct. 2025 (3,6 %, datos de 2023).')]
    build('tarr', L, 'Proyecto Luz en Tarragona | Chanak Foundation', 'Chanak Foundation y la Asociación Cristiana EducaFe reúnen $50.000 para el primer año de una microschool K–12 acreditada y centrada en Cristo en Tarragona, España.', tarr)

# ------------------------------------------------------------------ KOREAN
def ko():
    L = 'ko'; TD = B.D[L]['todo']
    ids = '비영리 법인 IRS 501(c)(3) | EIN: 36-5154011 | FDACS #CH84302 | Candid Gold 2026'
    intro = '차낙 트레인업 에듀케이션(Chanak TrainUp Education, Inc.)은 MSA-CESS K–12 인증(FLDOE #134620) 교육 기반 아래, 지역 교회 및 공동체와의 협약을 통해 검증된 기독교 마이크로 스쿨(Microschool) 설립과 장학 사업을 지원합니다. 모든 지부는 단일 501(c)(3) 비영리 법인 체계 안에서 운영되며, 현지에서 훈련된 코디네이터(Coordinators)와 멘토(Mentors)가 학생 한 명 한 명을 성경적 가치관과 완전학습(Mastery Learning 80% 기준, 60/20/20 교육과정)으로 지도합니다.'
    routes = ['**지역 교회 및 협력 기관 (최소 5가정 이상):** 안전한 공간과 코디네이터를 준비하면, 차낙이 교육과정, SIS 학사 시스템, 멘토 지원 및 주정부 교육 장학금(ESA) 행정 전반을 60~90일 내에 지원합니다.',
              '**미국 7개 승인 주(State) 가정:** 플로리다, 애리조나, 앨라배마, 유타, 와이오밍, 사우스캐롤라이나, 뉴햄프셔의 ESA 교육 바우처 프로그램 연계 안내를 받으실 수 있습니다.']
    pil_h = '플로리다 커뮤니티 파일럿 (Florida Community Pilot) — 목표 모금액: $10,000 USD'
    pil_p = '3개월 초기 정착 및 저소득층 가정(연방 빈곤선 185% 이하) 지원을 위한 종자 기금입니다(이후 주정부 ESA 기금으로 자립 운영):'
    pil_rows = [['$4,500 USD', '저소득층 학생을 위한 브릿지 장학금 (ESA 승인 기간 학습 지원)'], ['$2,500 USD', '협력 교회/기관 내 기존 교실 환경 개선 및 STEM/디지털 학습 장비'], ['$2,000 USD', '현지 코디네이터 2명 및 멘토 전문 교육·신원조회(Safeguarding)'], ['$1,000 USD', 'SIS 학사 플랫폼, 진단 평가 및 운영 보험']]
    give = '후원하기 (Chanak TrainUp Education, Inc.)'
    gl = lambda stripe, fund: '<p class="cta-row">' + ' '.join(f'<a class="btn btn-secondary" href="{D(L,fund,a)}">{money(L,a)}</a>' for a in ([50, 150, 500, 1500, 2500, 5000] if fund == 'florida-pilot' else [50, 250, 1000, 2500, 5000, 10000])) + f' <a class="btn btn-gold" href="{stripe}">직접 입력</a></p>'
    gift_rows = [[f'<a href="{D(L,"florida-pilot",a)}">{money(L,a)}</a>', d] for a, d in [(50, '학습 플랫폼과 진단 평가'), (150, 'ESA 자금이 활성화되는 동안 한 가정의 브릿지 장학금'), (500, '교실 장비: 태블릿과 STEM 키트'), (1500, '코디네이터·멘토 교육, 신원 조회 및 아동 보호'), (2500, '협력 장소와 교실 준비'), (5000, '자격을 갖춘 여러 가정을 위한 브릿지 장학금')]]
    home = [('h1', '가정과 지역 교회를 세우는 기독교 K–12 마이크로 스쿨 네트워크'), ('small', '차낙 트레인업 에듀케이션 (Chanak TrainUp Education, Inc.) · ' + ids), ('lead', intro),
            ('cta', [('후원하기', B.URL[L], 'gold'), ('플로리다 커뮤니티 파일럿', URLS['pilot'][L], 'secondary')]),
            ('sec', 'alt'), ('h2', '필요'), ('p', '많은 가정이 주정부 교육 장학금 자격을 갖추고 있지만, 자금이 실제로 활성화되기까지 몇 주 또는 몇 달이 걸릴 수 있습니다. 그 사이 아이들은 기다려야 합니다. 저희 파일럿은 자격을 갖춘 가정에 다리를 놓아 학습이 제때 시작되도록 돕습니다.'),
            ('h2', '우리가 하는 일'), ('ul', ['**소규모 학습 그룹.** 5명에서 25명 규모의 마이크로 스쿨을, 훈련받은 현지 코디네이터와 멘토가 이끕니다.',
                '**인증된 학습.** 인증받은 협력 학교(MSA-CESS 인증, FLDOE #134620)와 함께 제공하는 완전학습(Mastery Learning) 기반 K–12 교육으로, 학생은 80% 숙달 기준을 충족해야 다음 단계로 나아갑니다.',
                '**협력 교회·기관.** 교회와 지역 단체가 교실을 제공하고, 차낙은 교육과정, 교육 훈련, 학적 기록, 규정 준수를 담당합니다.',
                '**60/20/20 모델.** 60% 미국 핵심 학과목, 20% 현지·이중언어 확장, 20% 생활 기술(Life Skills)과 성경적 리더십.']),
            ('sec', ''), ('h2', '마이크로 스쿨 설립 2가지 경로'), ('ol', routes), ('cta', [('마이크로 스쿨 설립 2가지 경로', URLS['how'][L], 'secondary')]),
            ('sec', 'alt'), ('h2', pil_h), ('p', pil_p), ('table', ['금액', '용도'], pil_rows),
            ('h2', '아이가 제때 배움을 시작하도록 도와주세요'), ('table', ['후원 금액', '가능하게 하는 일'], gift_rows), ('p', '원하시는 금액을 직접 입력하셔도 됩니다.'), ('raw', gl(STRIPE_FL, 'florida-pilot')),
            ('sec', ''), ('h2', B.KO['trust_h']), ('ul', B.KO['trust']), ('sec', 'alt'), ('form', 'general')]
    build('home', L, '차낙 트레인업 에듀케이션 | Chanak Foundation', '가정과 지역 교회를 세우는 기독교 K–12 마이크로 스쿨 네트워크. 플로리다 커뮤니티 파일럿 목표 모금액 $10,000.', home, TD)
    pilot = [('h1', '플로리다 커뮤니티 파일럿: 교회가 품는 마이크로 스쿨을 위한 3개월, $10,000의 시작'), ('small', ids),
             ('lead', '플로리다에 문을 여는 파일럿 마이크로 스쿨은 8~12명의 학생을 대상으로 하며, 20~25석까지 확장할 수 있습니다. 60~90일 이내(목표: 2027년 1분기/봄)에 시작합니다.'),
      ('h2', '플로리다 외 지역: 모든 주의 교회와 가정 모임'), ('p', '이 페이지의 시범 사업과 예산은 플로리다를 위한 것입니다. 미국 어느 주의 교회, 사역 단체, 가정 모임이든 마이크로스쿨 개설을 검토하기 위해 문의하실 수 있습니다. 법적 요건은 주마다 다르며 시작 전에 검토합니다. Chanak은 플로리다, 애리조나, 앨라배마, 유타, 와이오밍, 사우스캐롤라이나, 뉴햄프셔의 학교 선택 및 ESA 프로그램에서 승인된 교육 제공 기관이며, 참여 자격과 시기는 각 주가 결정합니다. 그 외 지역의 마이크로스쿨은 이 기금에 의존하지 않습니다.'),
      ('cta', [('마이크로스쿨 개설 방법', URLS['how'][L], 'secondary'), ('문의하기', URLS['contact'][L], 'secondary')]),
             ('h2', '운영 방식'), ('p', '모든 지부는 IRS가 인정한 단일 501(c)(3) 비영리 법인 Chanak TrainUp Education, Inc. 아래에서, 교실을 제공하는 교회 또는 지역 단체와 맺은 현지 제휴 협약을 통해 운영됩니다. 인증받은 협력 학교(MSA-CESS 인증 K–12, FLDOE #134620)가 교육과정, 중앙 학적 기록, 교육 훈련, 규정 준수를 제공합니다. 현지에서 선발된 코디네이터(현장)와 멘토(학업 및 개인 지원)는 차낙이 교육하고 인증합니다.'),
             ('h2', '1단계 종자 예산(첫 3개월)'),
             ('table', ['용도', '금액', '포함 내용'], [['브릿지 장학금', '$4,500', 'ESA 자금이 활성화되는 동안, 저소득층 가정(연방 빈곤선 185% 이하)의 학생을 직접 지원'], ['협력 장소 준비 및 장비', '$2,500', '협력 기관의 기존 공간 개조; 기본 교실 장비(태블릿과 STEM 키트)'], ['코디네이터·멘토 교육', '$2,000', '현지 코디네이터와 멘토 2명의 교육 및 인증(신원 조회와 아동 보호 포함)'], ['플랫폼, 진단 평가 및 보험', '$1,000', '학생 정보 시스템, 진단 평가, 12주간 운영 보험'], ['합계', '$10,000', '']], True),
             ('sec', 'alt'), ('h2', '2단계 (2027–2028)'), ('p', '현지 제휴를 통해 3~4개 지부, 40~60석으로 확장할 계획입니다. 차낙이 학교 선택 및 ESA 프로그램의 승인 교육 제공자로 등록된 7개 주(플로리다, 애리조나, 앨라배마, 유타, 와이오밍, 사우스캐롤라이나, 뉴햄프셔)를 기반으로 합니다.'),
             ('h2', '섬기는 대상'), ('p', '파일럿 학생의 최소 3분의 1은 연방 빈곤선 185% 이하 가정 출신이어야 한다는 것이 저희의 약속이며, 그 비율이 약 절반까지 늘어날 수 있을 것으로 기대합니다. 대부분 히스패닉 및 노동자 가정입니다.'),
             ('h2', '지속 가능성으로 가는 길'), ('p', '4개월째부터는 ESA 자금과 가정의 기여금이 일상 운영비를 충당할 것으로 기대하며, 규모가 커졌을 때 후원금 비중은 예산의 약 15%를 넘지 않도록 하겠습니다. 이는 전망치이며, 결과를 투명하게 보고하겠습니다.'),
             ('h2', '거버넌스'), ('p', '이사 3인(그중 2인은 독립 이사), Candid 2026 골드 투명성 인증.'),
             ('h2', give), ('raw', gl(STRIPE_FL, 'florida-pilot')),
             ('cta', [('파일럿 후원하기', STRIPE_FL, 'gold'), ('마이크로 스쿨 설립', URLS['how'][L], 'secondary'), ('문의하기', URLS['contact'][L], 'secondary')]),
             ('sec', ''), ('form', 'florida-pilot')]
    build('pilot', L, '플로리다 커뮤니티 파일럿 | Chanak Foundation', '플로리다 커뮤니티 파일럿 — 목표 모금액 $10,000 USD. 3개월 초기 정착 및 저소득층 가정 지원.', pilot, TD)
    how = [('h1', '차낙 파운데이션과 함께 마이크로 스쿨 설립하기'), ('lead', '두 가지 간단한 경로가 있습니다. 두 경로 모두 학생 기록 시스템, 장학금 행정, 규정 준수는 차낙이 맡으므로, 여러분은 아이들에게 집중하시면 됩니다.'),
           ('h2', '경로 1: 교회 또는 협력 기관 (5가정 이상)'),
           ('ol', ['**그룹을 소개해 주세요.** 작은 그리스도 중심 학교에 관심 있는 5가정 이상이 있는 교회, 사역 단체 또는 지역 단체.', '**공간과 준비 상태를 검토합니다.** 안전한 교실 공간, 현지 요건, 그리고 학생과 함께 일할 성인에 대한 신원 조회와 아동 보호.', '**현지 제휴 협약을 체결합니다.** 귀 기관은 고유한 정체성을 유지하며, 학교는 차낙의 단일 501(c)(3) 아래에서 운영됩니다.', '**팀을 교육합니다.** 차낙이 코디네이터(현장)와 멘토(학업 및 개인 지원)를 교육하고 인증합니다.', '**문을 엽니다.** 진단 평가로 학생별 수준을 확인하고, 5명에서 25명 규모의 그룹으로 학습을 시작합니다.']),
           ('p', '**귀 기관이 맡지 않아도 되는 것:** 학생 정보 시스템, ESA 또는 장학금 청구, 학업 기록 관리. 차낙이 중앙에서 처리합니다.'),
           ('cta', [('그룹 등록하기', URLS['contact'][L], 'gold')]),
           ('sec', 'alt'), ('h2', '경로 2: ESA 7개 주 가정'), ('ol', routes[1:]) if False else ('p', '플로리다, 애리조나, 앨라배마, 유타, 와이오밍, 사우스캐롤라이나, 뉴햄프셔의 가정은 가까운 곳에 마이크로 스쿨이 생기기를 원한다고 알려 주실 수 있습니다. 개원했거나 개원을 준비 중인 협력 장소와 관심 있는 가정을 연결해 드리고, 주정부 장학금이 어떻게 작동하는지 안내해 드립니다.'),
           ('cta', [('관심 있다고 알려 주세요', URLS['contact'][L], 'gold')]),
           ('h2', '알아 두세요'), ('ul', ['마이크로 스쿨은 독립 캠퍼스가 아닙니다. 인증은 차낙의 인증 협력 학교에 속하며, 모든 지부는 차낙이 감독합니다.', 'ESA는 차낙이 승인된 제공자인 주에서, 승인된 서비스에 한해서만 사용할 수 있습니다.', '개원은 현지 요건과 준비 상태에 달려 있으며, 장소가 승인되기 전에는 개원일을 약속하지 않습니다.']),
           ('sec', ''), ('form', 'florida-pilot')]
    build('how', L, '마이크로 스쿨 설립 | Chanak Foundation', '지역 교회 및 협력 기관(최소 5가정) 또는 미국 7개 승인 주 가정을 위한 마이크로 스쿨 설립 2가지 경로.', how, TD)
    rows = [['$9,500 USD', '건축 기술 설계 프로젝트(약 6,000유로) 및 시청 교육용 인허가 비용'], ['$12,500 USD', '교육 시설 법적 기준에 맞춘 교실 리모델링 및 안전 설비 공사'], ['$12,000 USD', '타라고나 1년차 공간 임대 및 보증금 (현지 교회가 공간을 무상 제공할 경우 전액 학생 장학금으로 전환)'], ['$7,000 USD', '현지 코디네이터 2명 및 멘토 교육, 디지털 학습 장비, SIS/MSA-CESS 라이선스'], ['$9,000 USD', '현지 가정 및 선교사 자녀(MK) 1년차 장학 기금']]
    tarr = [('h1', '역사적인 타라고나(타라코)의 빛 — 기독교 교육 및 선교사 자녀(MK) 지원'), ('lead', 'Light in Historic Tarragona (Tarraco), Spain — 목표 모금액: $50,000 USD (약 46,000유로)'),
            ('p', '스페인 카탈루냐는 깊고 풍요로운 문화와 역사를 지닌 공동체이지만, 오늘날 유럽에서 가장 영적 필요가 큰 선교지 중 하나입니다. 선교 통계(Joshua Project 등)에 따르면 카탈루냐 토착민 중 복음주의 기독교인은 약 0.54%에 불과합니다(카탈루냐 전체 인구 기준 약 3.6%).'),
            ('p', '로마서 15장 24절과 28절에서 사도 바울이 서바나(스페인) 방문을 계획했던 역사적 기록과 초기 교회의 전승은 고대 로마의 중심지였던 타라코(현 타라고나)를 가리킵니다. 차낙 트레인업 에듀케이션(Chanak TrainUp Education, Inc.)은 스페인 현지 협력 기관인 기독교 협회 에두카페(Asociación Cristiana EducaFe)와 함께 타라고나에 기독교 교육 공동체를 세우고, 현지 가정과 유럽 내 한인 선교사 자녀(MK)들에게 MSA-CESS 인증 미국 K–12 교육 과정을 제공하고자 합니다(스페인에는 미국식 ESA 정부 지원 제도가 없어 초기 설립 및 장학 후원이 필수적입니다).'),
            ('sec', 'alt'), ('h2', '타라고나 1년차 설립 투명 예산 — 총 $50,000 USD'), ('table', ['금액', '용도'], rows),
            ('h2', '후원 참여'), ('p', '미국 501(c)(3) 세금 공제 가능 · 수취 법인: Chanak TrainUp Education, Inc. (EIN 36-5154011)'), ('raw', gl(STRIPE_TA, 'tarragona')), ('sec', ''), ('form', 'tarragona'),
            ('small', '출처: Joshua Project, 스페인의 카탈루냐인 (기준 연도 미표기); ARA, 2025년 10월 29일 (3.6%, 2023년 자료).')]
    build('tarr', L, '타라고나의 빛 프로젝트 | Chanak Foundation', '역사적인 타라고나(타라코)의 빛 — 기독교 교육 및 선교사 자녀(MK) 지원. 목표 모금액 $50,000 USD.', tarr, TD)

# ------------------------------------------------------------------ FRENCH
def fr():
    L = 'fr'; TD = B.D[L]['todo']
    ids = 'Organisation à but non lucratif IRS 501(c)(3) | EIN : 36-5154011 | FDACS #CH84302 | Candid Gold 2026'
    intro = "Chanak TrainUp Education, Inc. soutient le développement de Microschools chrétiennes accréditées (MSA-CESS K–12, FLDOE #134620) à travers des accords d'affiliation locale avec des églises et des partenaires communautaires. Chaque site opère sous notre unique entité 501(c)(3), avec des Coordinateurs (Coordinators) sur place et des Mentors assurant le suivi académique (Mastery Learning 80 %, modèle 60/20/20)."
    routes = ["**Voie 1 — Église ou partenaire local (dès 5 familles) :** vous apportez un espace sûr et des Coordinateurs locaux formés ; Chanak fournit le cadre accrédité, la plateforme SIS, les Mentors et la gestion des bourses ESA.",
              "**Voie 2 — Familles dans les 7 États ESA approuvés :** Floride, Arizona, Alabama, Utah, Wyoming, Caroline du Sud et New Hampshire."]
    pil_h = 'Pilote Communautaire en Floride (Florida Community Pilot) — Objectif : 10 000 USD (3 mois de démarrage)'
    rows = [['4 500 USD', "Bourses passerelles directes pour les élèves issus de foyers à faibles revenus (≤185 % FPL) durant l'activation des fonds ESA."], ['2 500 USD', "Adaptation des locaux existants de l'entité hôte et équipement pédagogique de base."], ['2 000 USD', "Formation et certification de 2 Coordinateurs locaux et Mentors (vérifications et protection de l'enfance incluses)."], ['1 000 USD', 'Plateforme SIS, évaluations diagnostiques et assurance opérationnelle.']]
    gl = lambda stripe, fund: '<p class="cta-row">' + ' '.join(f'<a class="btn btn-secondary" href="{D(L,fund,a)}">{money(L,a)}</a>' for a in ([50, 150, 500, 1500, 2500, 5000] if fund == 'florida-pilot' else [50, 250, 1000, 2500, 5000, 10000])) + f' <a class="btn btn-gold" href="{stripe}">Autre montant</a></p>'
    gift_rows = [[f'<a href="{D(L,"florida-pilot",a)}">{money(L,a)}</a>', d] for a, d in [(50, "Plateforme d'apprentissage et évaluations diagnostiques"), (150, "La bourse passerelle d'une famille pendant l'activation des fonds ESA"), (500, 'Équipement de la classe : tablettes et kits STEM'), (1500, "Formation des Coordinateurs et Mentors, vérifications des antécédents et protection de l'enfance"), (2500, "Préparation d'un site hôte et de sa salle de classe"), (5000, 'Bourses passerelles pour plusieurs familles admissibles')]]
    home = [('h1', 'Réseau de Microschools Chrétiennes K–12 pour les Familles et les Églises'), ('small', 'Chanak TrainUp Education, Inc. · ' + ids), ('lead', intro),
            ('cta', [('Donner', B.URL[L], 'gold'), ('Pilote Communautaire en Floride', URLS['pilot'][L], 'secondary')]),
            ('sec', 'alt'), ('h2', 'Le besoin'), ('p', "De nombreuses familles sont admissibles aux bourses d'éducation de leur État, mais l'activation des fonds peut prendre des semaines, voire des mois. Pendant ce temps, les enfants attendent. Notre pilote offre aux familles admissibles un pont pour que l'apprentissage commence à temps."),
            ('h2', 'Ce que nous faisons'), ('ul', ["**Petits groupes.** Des microschools de 5 à 25 élèves, dirigées par des Coordinateurs et des Mentors locaux formés.",
                "**Apprentissage accrédité.** Un enseignement K–12 par maîtrise, avec notre école partenaire accréditée (MSA-CESS, FLDOE n° 134620), avec un seuil de maîtrise de 80 % avant de progresser.",
                "**Partenaires hôtes.** Les églises et entités communautaires fournissent la salle de classe ; Chanak fournit le programme, la formation, les dossiers scolaires et la conformité.",
                "**Notre modèle 60/20/20.** 60 % de formation de base américaine, 20 % d'extension locale et bilingue, 20 % de compétences de vie (Life Skills) et de leadership biblique."]),
            ('sec', ''), ('h2', 'Comment ouvrir une Microschool'), ('ul', routes), ('cta', [('Comment ouvrir une Microschool', URLS['how'][L], 'secondary')]),
            ('sec', 'alt'), ('h2', pil_h), ('table', ['Montant', 'Utilisation'], rows),
            ('h2', 'Aidez un enfant à commencer à apprendre à temps'), ('table', ['Votre don', "Ce qu'il rend possible"], gift_rows), ('p', 'Vous pouvez aussi choisir un autre montant.'), ('raw', gl(STRIPE_FL, 'florida-pilot')),
            ('sec', ''), ('h2', B.FR['trust_h']), ('ul', B.FR['trust']), ('sec', 'alt'), ('form', 'general')]
    build('home', L, 'Chanak TrainUp Education | Microschools chrétiennes K–12', "Réseau de Microschools chrétiennes K–12 pour les familles et les églises. Pilote communautaire en Floride : objectif 10 000 USD.", home, TD)
    pilot = [('h1', 'Pilote Communautaire en Floride : 10 000 $ et trois mois pour démarrer une microschool accueillie par une église'), ('small', ids),
             ('lead', "Une microschool pilote en Floride accueillera 8 à 12 élèves, avec la possibilité de passer à 20–25 places, dans un délai de 60 à 90 jours (objectif : 1er trimestre / printemps 2027)."),
      ('h2', 'Hors de Floride ? Églises et groupes de familles de tous les États'), ('p', 'Le projet pilote et le budget de cette page concernent la Floride. Les églises, ministères et groupes de familles de n’importe quel État des États-Unis peuvent aussi nous contacter pour étudier l’ouverture d’une microschool. Les exigences légales varient d’un État à l’autre et sont examinées avant tout démarrage. Chanak est un prestataire éducatif agréé dans les programmes de choix scolaire et ESA en Floride, en Arizona, en Alabama, en Utah, au Wyoming, en Caroline du Sud et au New Hampshire ; chaque État décide qui peut participer et quand. Ailleurs, la microschool ne s’appuie pas sur ces fonds.'),
      ('cta', [('Comment ouvrir une microschool', URLS['how'][L], 'secondary'), ('Nous contacter', URLS['contact'][L], 'secondary')]),
             ('h2', 'Fonctionnement'), ('p', "Chaque site fonctionne sous une seule organisation 501(c)(3) reconnue par l'IRS, Chanak TrainUp Education, Inc., par un accord d'affiliation local avec une église ou une entité communautaire qui fournit la salle de classe. Notre école partenaire accréditée (MSA-CESS K–12, FLDOE n° 134620) fournit le programme, les dossiers scolaires centralisés, la formation et la conformité. Les Coordinateurs (sur place) et les Mentors (accompagnement académique et personnel), recrutés localement, sont formés et certifiés par Chanak."),
             ('h2', 'Budget de démarrage — phase 1 (trois premiers mois)'),
             ('table', ['Utilisation des fonds', 'Montant', 'Ce que cela couvre'], [['Bourses passerelles', '4 500 $', "Soutien direct aux élèves de familles à faibles revenus (jusqu'à 185 % du seuil fédéral de pauvreté) pendant l'activation de leurs fonds ESA"], ['Préparation du site hôte et équipement', '2 500 $', "Adaptation de l'espace existant de l'hôte ; équipement de base de la classe (tablettes et kits STEM)"], ['Formation des Coordinateurs et Mentors', '2 000 $', "Formation et certification de deux Coordinateurs et Mentors locaux, vérifications des antécédents et protection de l'enfance comprises"], ['Plateforme, diagnostics et assurance', '1 000 $', "Système d'information scolaire, évaluations diagnostiques et assurance d'exploitation pour 12 semaines"], ['Total', '10 000 $', '']], True),
             ('sec', 'alt'), ('h2', 'Phase 2 (2027–2028)'), ('p', "Nous prévoyons de croître par des affiliations locales jusqu'à 3 ou 4 sites et 40 à 60 places, en nous appuyant sur les sept États où Chanak est un prestataire d'éducation approuvé dans les programmes de choix scolaire et d'ESA : Floride, Arizona, Alabama, Utah, Wyoming, Caroline du Sud et New Hampshire."),
             ('h2', 'Qui nous servons'), ('p', "Notre engagement : au moins un tiers des élèves du pilote proviendront de foyers dont le revenu est inférieur ou égal à 185 % du seuil fédéral de pauvreté ; nous pensons que cette part pourrait atteindre environ la moitié, surtout des familles hispaniques et ouvrières."),
             ('h2', 'Vers la durabilité'), ('p', "À partir du quatrième mois, nous comptons sur les fonds ESA et les contributions des familles pour couvrir le fonctionnement courant, de sorte que la philanthropie ne représente pas plus d'environ 15 % du budget à terme. Ce sont des projections sur lesquelles nous rendrons compte en toute transparence."),
             ('h2', 'Gouvernance'), ('p', "Un conseil de trois membres, dont deux indépendants ; Sceau d'or de transparence Candid 2026."),
             ('h2', 'Donner'), ('raw', gl(STRIPE_FL, 'florida-pilot')),
             ('cta', [('Donner au pilote', STRIPE_FL, 'gold'), ('Ouvrir une microschool', URLS['how'][L], 'secondary'), ('Nous contacter', URLS['contact'][L], 'secondary')]),
             ('sec', ''), ('form', 'florida-pilot')]
    build('pilot', L, 'Pilote Communautaire en Floride | Chanak Foundation', 'Pilote Communautaire en Floride — objectif 10 000 USD, 3 mois de démarrage.', pilot, TD)
    how = [('h1', 'Comment ouvrir une Microschool avec Chanak Foundation'), ('lead', "Deux voies simples. Dans les deux cas, Chanak gère le système de dossiers scolaires, l'administration des bourses et la conformité, pour que vous puissiez vous concentrer sur les enfants."),
           ('h2', 'Voie 1 : Église ou entité hôte (dès 5 familles)'),
           ('ol', ["**Présentez-nous votre groupe.** Une église, un ministère ou une entité communautaire avec au moins 5 familles intéressées par une petite école centrée sur le Christ.", "**Nous examinons votre espace et votre préparation.** Salle de classe sûre, exigences locales, vérifications des antécédents et protection de l'enfance pour les adultes qui travailleront avec les élèves.", "**Signez un accord d'affiliation local.** Votre organisation garde son identité ; l'école fonctionne sous l'unique 501(c)(3) de Chanak.", "**Formez votre équipe.** Chanak forme et certifie votre Coordinateur (sur place) et vos Mentors (accompagnement académique et personnel).", "**Ouvrez.** Les évaluations diagnostiques situent chaque élève et l'apprentissage commence en groupes de 5 à 25 élèves."]),
           ('p', "**Ce que votre organisation n'a pas à assumer :** le système d'information scolaire, la facturation ESA ou des bourses et la tenue des dossiers académiques. Chanak s'en charge de manière centralisée."),
           ('cta', [('Inscrivez votre groupe', URLS['contact'][L], 'gold')]),
           ('sec', 'alt'), ('h2', 'Voie 2 : Familles dans les sept États ESA'),
           ('p', "Les familles de Floride, d'Arizona, d'Alabama, de l'Utah, du Wyoming, de Caroline du Sud et du New Hampshire peuvent nous dire qu'elles souhaiteraient une microschool près de chez elles. Nous mettons en relation les familles intéressées avec des sites hôtes qui ouvrent ou prévoient d'ouvrir, et nous expliquons le fonctionnement de la bourse de leur État."),
           ('cta', [("Dites-nous que vous êtes intéressé(e)", URLS['contact'][L], 'gold')]),
           ('h2', 'Bon à savoir'), ('ul', ["Les microschools ne sont pas des campus indépendants : l'accréditation appartient à l'école partenaire accréditée de Chanak, et chaque site est supervisé par Chanak.", "L'utilisation de l'ESA ne s'applique que dans les États où Chanak est un prestataire approuvé et uniquement pour les services approuvés.", "L'ouverture dépend des exigences locales et de la préparation ; nous ne promettons jamais de date avant que le site ne soit autorisé."]),
           ('sec', ''), ('form', 'florida-pilot')]
    build('how', L, 'Comment ouvrir une Microschool | Chanak Foundation', "Deux voies pour ouvrir une Microschool : église ou partenaire local (dès 5 familles) ou famille dans les 7 États ESA approuvés.", how, TD)
    trows = [['9 500 USD', "Projet technique d'architecte (~6 000 €) et taxes municipales d'activité éducative."], ['12 500 USD', 'Travaux et mise aux normes des installations pour usage scolaire.'], ['12 000 USD', "Loyer annuel et caution à Tarragone (réaffectés intégralement aux bourses si une église locale met un espace à disposition)."], ['7 000 USD', 'Formation de 2 Coordinateurs et Mentors, équipement numérique et licences SIS/MSA-CESS.'], ['9 000 USD', 'Fonds de bourses Année 1 pour les familles locales et les familles missionnaires.']]
    tarr = [('h1', "Projet : Lumière sur l'historique Tarragone (Tarraco) — Éducation chrétienne et soutien aux familles missionnaires (Espagne)"), ('lead', 'Objectif transparent (Année 1) : 50 000 USD (environ 46 000 €)'),
            ('p', "La Catalogne possède une culture riche et ancienne, mais demeure l'un des champs missionnaires les plus nécessiteux d'Europe : selon des estimations missionnaires (Joshua Project), les chrétiens évangéliques ne représentent qu'environ 0,54 % des Catalans autochtones (et 3,6 % de la population globale en Catalogne)."),
            ('p', "La tradition historique et le projet de l'apôtre Paul de se rendre en Espagne (Romains 15:24–28) sont étroitement liés à l'antique Tarraco (actuelle Tarragone). En partenariat avec l'Asociación Cristiana EducaFe en Espagne (où il n'existe pas de fonds publics ESA), Chanak TrainUp Education, Inc. lève 50 000 USD pour ouvrir un centre d'appui éducatif chrétien à Tarragone et accompagner les enfants de missionnaires (MK) :"),
            ('table', ['Montant', 'Utilisation'], trows), ('sec', 'alt'), ('h2', 'Donner'),
            ('p', 'Tous les dons sont perçus par Chanak TrainUp Education, Inc. (501(c)(3), EIN 36-5154011).'), ('raw', gl(STRIPE_TA, 'tarragona')), ('sec', ''), ('form', 'tarragona'),
            ('small', 'Sources : Joshua Project, Catalans en Espagne (année non indiquée) ; ARA, 29 oct. 2025 (3,6 %, données 2023).')]
    build('tarr', L, 'Projet Lumière à Tarragone | Chanak Foundation', "Lumière sur l'historique Tarragone (Tarraco) : éducation chrétienne et soutien aux familles missionnaires. Objectif : 50 000 USD.", tarr, TD)

# ------------------------------------------------------------------ KO / FR: about, transparency, privacy, contact
def info():
    for L in ('ko', 'fr'):
        TD = B.D[L]['todo']; T = B.D[L]
        if L == 'ko':
            about = [('h1', '차낙 파운데이션 소개'), ('lead', 'Chanak TrainUp Education, Inc.는 플로리다에 등록된 IRS 501(c)(3) 공익 비영리 법인(509(a)(2))입니다. 교회와 지역 단체가 인증된 그리스도 중심의 소규모 마이크로 스쿨을 열 수 있도록 돕고, 주정부 교육 장학금이 활성화되기를 기다리는 저소득층 히스패닉 가정에 다리가 되어 드립니다.'),
                     ('h2', '우리의 모델'), ('ul', ['소규모 학습 그룹: 5명에서 25명, 훈련받은 현지 코디네이터와 멘토가 이끕니다.', '완전학습(Mastery Learning): 80% 숙달 기준을 충족해야 다음 단계로 나아갑니다.', '60/20/20: 60% 미국 핵심 학과목, 20% 현지·이중언어 확장, 20% 생활 기술과 성경적 리더십.', '모든 지부는 단일 501(c)(3) 법인 아래에서 운영되며, 교회와 지역 단체와의 현지 제휴 협약으로 설립됩니다.']),
                     ('h2', '소재지'), ('p', '7901 4th St N, Ste 300, St. Petersburg, FL 33702, USA'),
                     ('cta', [('플로리다 커뮤니티 파일럿', URLS['pilot'][L], 'secondary'), ('후원하기', B.URL[L], 'gold')])]
            transp = [('h1', '투명성'), ('ul', T['trust'] + ['플로리다 등록번호 FDACS #CH84302']), ('p', 'Candid 프로필과 재무 정보는 info@chanakfoundation.org로 문의해 주시면 안내해 드립니다.')]
            priv = [('h1', '개인정보 처리방침'), ('h2', '후원'), ('p', '후원 시 Stripe 또는 PayPal이 결제를 처리하며, 저희는 카드 번호를 받거나 저장하지 않습니다. 결제 서비스는 후원에 감사를 전하고 법적·회계적 의무를 이행하는 데 필요한 정보(예: 금액, 날짜, 후원처 참조, 직접 제공하신 연락처)를 저희와 공유합니다.'),
                    ('h2', '소식지'), ('p', '구독하시면 Brevo를 통해 이메일을 보내드리며, 구독 확인(이중 동의) 후에만 발송됩니다. 모든 이메일에서 언제든지 수신을 거부하실 수 있습니다.'),
                    ('h2', '귀하의 권리'), ('p', '저희는 개인정보를 판매하거나 대여하지 않습니다. 거주 지역(예: GDPR이 적용되는 EU/EEA, CCPA/CPRA가 적용되는 캘리포니아)에 따라 정보 열람·정정·삭제·이전을 요청하고, 처리에 반대하며, 동의를 철회할 권리가 있을 수 있습니다. 권리를 행사하시려면 info@chanakfoundation.org로 문의해 주세요.')]
            cont = [('h1', '문의'), ('p', '교회, 단체, 가정, 후원자 여러분의 문의를 환영합니다.'), ('ul', ['이메일: info@chanakfoundation.org', '전화: +1 786 619 9807', '주소: 7901 4th St N, Ste 300, St. Petersburg, FL 33702, USA']), ('cta', [('마이크로 스쿨 설립', URLS['how'][L], 'secondary'), ('후원하기', B.URL[L], 'gold')])]
            ti = {'about': ('소개 | Chanak Foundation', '차낙 파운데이션 소개'), 'transp': ('투명성 | Chanak Foundation', '법인 정보와 투명성'), 'privacy': ('개인정보 처리방침 | Chanak Foundation', '개인정보 처리방침'), 'contact': ('문의 | Chanak Foundation', '교회, 단체, 가정, 후원자 문의')}
        else:
            about = [('h1', 'À propos de Chanak Foundation'), ('lead', "Chanak TrainUp Education, Inc. est une organisation publique IRS 501(c)(3) (509(a)(2)) enregistrée en Floride. Nous aidons les églises et les partenaires communautaires à ouvrir de petites microschools accréditées et centrées sur le Christ, et nous aidons les familles hispaniques à faibles revenus à franchir le délai d'activation de leurs fonds de bourses d'éducation."),
                     ('h2', 'Notre modèle'), ('ul', ["Petits groupes : de 5 à 25 élèves, dirigés par des Coordinateurs et des Mentors locaux formés.", "Apprentissage par maîtrise (Mastery Learning) : un seuil de 80 % avant de progresser.", "60/20/20 : 60 % de formation de base américaine, 20 % d'extension locale et bilingue, 20 % de compétences de vie et de leadership biblique.", "Chaque site opère sous une seule entité 501(c)(3), par un accord d'affiliation local avec une église ou une entité communautaire."]),
                     ('h2', 'Siège'), ('p', '7901 4th St N, Ste 300, St. Petersburg, FL 33702, USA'),
                     ('cta', [('Pilote Communautaire en Floride', URLS['pilot'][L], 'secondary'), ('Donner', B.URL[L], 'gold')])]
            transp = [('h1', 'Transparence'), ('ul', T['trust'] + ["Enregistrement en Floride FDACS n° CH84302"]), ('p', "Le profil Candid et les informations financières sont communiqués sur demande à info@chanakfoundation.org.")]
            priv = [('h1', 'Politique de confidentialité'), ('h2', 'Dons'), ('p', "Lorsque vous faites un don, Stripe ou PayPal traite votre paiement ; nous ne recevons ni ne conservons jamais votre numéro de carte. Le prestataire de paiement nous transmet les informations nécessaires pour vous remercier et respecter nos obligations légales et comptables (par exemple le montant, la date, la référence du fonds et les coordonnées que vous fournissez)."),
                    ('h2', "Lettre d'information"), ('p', "Si vous vous abonnez, nous utilisons Brevo pour vous envoyer des courriels, uniquement après la confirmation de votre abonnement (double adhésion). Vous pouvez vous désabonner à tout moment depuis n'importe quel courriel."),
                    ('h2', 'Vos droits'), ('p', "Nous ne vendons ni ne louons vos informations. Selon votre lieu de résidence (par exemple l'UE/EEE au titre du RGPD, ou la Californie au titre du CCPA/CPRA), vous pouvez avoir le droit d'accéder à vos données, de les rectifier, de les supprimer ou de les exporter, de vous opposer au traitement et de retirer votre consentement. Pour exercer ces droits, écrivez à info@chanakfoundation.org.")]
            cont = [('h1', 'Contact'), ('p', 'Églises, organisations, familles et donateurs : nous serons heureux de vous répondre.'), ('ul', ['Courriel : info@chanakfoundation.org', 'Téléphone : +1 786 619 9807', 'Adresse : 7901 4th St N, Ste 300, St. Petersburg, FL 33702, USA']), ('cta', [('Ouvrir une microschool', URLS['how'][L], 'secondary'), ('Donner', B.URL[L], 'gold')])]
            ti = {'about': ('À propos | Chanak Foundation', 'À propos de Chanak Foundation'), 'transp': ('Transparence | Chanak Foundation', 'Informations légales et transparence'), 'privacy': ('Politique de confidentialité | Chanak Foundation', 'Politique de confidentialité'), 'contact': ('Contact | Chanak Foundation', 'Églises, organisations, familles et donateurs')}
        for page, blocks in (('about', about), ('transp', transp), ('privacy', priv), ('contact', cont)):
            build(page, L, ti[page][0], ti[page][1], blocks, TD)


if __name__ == '__main__':
    en(); es(); ko(); fr(); info()
