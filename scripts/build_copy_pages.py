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
URLS = {
  'home':  {'en': '/', 'es': '/es/', 'ko': '/ko/', 'fr': '/fr/'},
  'pilot': {l: p + 'microschools-pilot/' for l, p in [('en', '/'), ('es', '/es/'), ('ko', '/ko/'), ('fr', '/fr/')]},
  'how':   {l: p + 'how-to-open/' for l, p in [('en', '/'), ('es', '/es/'), ('ko', '/ko/'), ('fr', '/fr/')]},
  'tarr':  {l: p + 'projects/tarragona/' for l, p in [('en', '/'), ('es', '/es/'), ('ko', '/ko/'), ('fr', '/fr/')]},
}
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
    doc += '<script src="/assets/donate.js?v=1" defer></script>\n</body>\n</html>\n'
    p = out_path(urlmap[lang]); os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    open(p, 'w', encoding='utf-8').write(doc); print('wrote', p)

TODO_T = '<!-- TODO-TRANSLATION: sections not supplied in this language are omitted. TODO-NATIVE-REVIEW: native reader must review before publishing. -->'
TODO_R = '<!-- TODO-NATIVE-REVIEW: native reader must review before publishing. -->'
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
              '**Accredited learning.** Mastery-based K–12 learning from Chanak International Academy (MSA-CESS Accredited, FLDOE #134620), with an 80% mastery standard before students advance.',
              '**Host partners.** Churches and community entities provide the classroom; Chanak provides the curriculum, training, student records and compliance.',
              '**Our 60/20/20 model.** 60% U.S. core academics, 20% local and bilingual extension, 20% Life Skills and biblical leadership.']),
      ('sec', ''), ('h2', 'Florida Community Pilot'),
      ('p', 'We are opening one pilot microschool in Florida for 8 to 12 students, with room to grow to 20–25 seats, within 60 to 90 days (target: Q1 / Spring 2027). A $10,000 seed budget covers the first three months.'),
      ('cta', [('See the full pilot plan', URLS['pilot'][L], 'secondary')]),
      ('h2', 'Where your gift goes'),
      ('p', 'For the $10,000 pilot budget: $4,500 bridge scholarships, $2,500 classroom readiness and equipment, $2,000 Coordinator and Mentor training and safeguarding, $1,000 learning platform, diagnostics and operating coverage.'),
      ('sec', 'alt'), ('h2', 'Give'),
      ('table', ['Gift', 'Helps fund'], [[f'<a href="{D(L,"florida-pilot",a)}">{money(L,a)}</a>', d] for a, d in [(50, 'Learning platform and diagnostic assessments'), (150, "A family's bridge scholarship while ESA funds activate"), (500, 'Classroom equipment: tablets and STEM kits'), (1500, 'Coordinator and Mentor training, background checks and safeguarding'), (2500, 'Readiness of a host site and its classroom'), (5000, 'Bridge scholarships for several eligible families')]]),
      ('p', 'Or choose any amount.'), ('cta', [('Give today', D(L, 'florida-pilot'), 'gold')]),
      ('sec', ''), ('h2', 'Trust and transparency'), ('ul', B.EN['trust']),
      ('sec', 'alt'), ('form', 'general')]
    build('home', L, 'Chanak Foundation | Christ-centered microschools in Florida', 'Chanak Foundation helps churches and community partners open small, accredited, Christ-centered microschools, and bridges the gap for low-income families while education scholarship funds activate.', home)
    pilot = [('h1', 'Florida Community Pilot: a $10,000, three-month start for a church-hosted microschool'),
      ('lead', 'One pilot microschool in Florida will serve 8 to 12 students, with room to grow to 20–25 seats, starting within 60 to 90 days (target: Q1 / Spring 2027).'),
      ('h2', 'How it works'),
      ('p', 'Every site operates under one IRS-recognized 501(c)(3), Chanak TrainUp Education, Inc., through a local affiliation agreement with a church or community entity that provides the classroom. Chanak International Academy (MSA-CESS Accredited K–12, FLDOE #134620) provides the curriculum, central student records, training and compliance. Locally recruited Coordinators (on site) and Mentors (academic and personal support) are trained and certified by Chanak.'),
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
      ('cta', [('Give to the pilot', D(L, 'florida-pilot'), 'gold'), ('Host a microschool', URLS['how'][L], 'secondary'), ('Contact us', '/contact.html', 'secondary')])]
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
      ('cta', [('Register your group', '#stay-in-touch', 'gold')]),
      ('sec', 'alt'), ('h2', 'Route 2: Families in the seven ESA states'),
      ('p', 'Families in Florida, Arizona, Alabama, Utah, Wyoming, South Carolina and New Hampshire can tell us they would like a microschool near them. We connect interested families with host sites that are opening or planning to open, and explain how their state scholarship works.'),
      ('cta', [('Tell us you are interested', '#stay-in-touch', 'gold')]),
      ('h2', 'Good to know'),
      ('ul', ['Microschools are not independent campuses: accreditation belongs to Chanak International Academy, and every site is supervised by Chanak.', 'ESA use applies only in states where Chanak is an approved provider and only for approved services.', 'Opening depends on local requirements and readiness; we never promise a date before the site is cleared.']),
      ('sec', ''), ('form', 'florida-pilot')]
    build('how', L, 'How to Open a Microschool | Chanak Foundation', 'Two routes to open a Christ-centered microschool with Chanak Foundation: as a church or host entity (from 5 families) or as a family in the seven ESA states.', how)
    tarr = [('h1', 'Project Luz in Tarragona: an accredited Christ-centered school for families and missionary children'),
      ('lead', 'In partnership with Asociación Cristiana EducaFe (Spain), Chanak Foundation is raising $50,000 (about €46,000) for the first full year of a small, accredited K–12 microschool in Tarragona for 8 to 12 students.'),
      ('h2', 'Why Tarragona'),
      ('p', 'Tarragona was Tarraco, capital of the Roman province of Hispania Tarraconensis. Paul wrote to the church in Rome of his plan to travel to Spain (Romans 15:24–28). Today Catalonia is a proud, culturally rich community in which evangelical Christians are few: about 3.6% of the population of Catalonia (2023), and only 0.54% of the Catalan people group according to Joshua Project. It is estimated that only about 25% of the population has read the Bible. Families who want a Christ-centered education for their children have almost no options. Missionary families serving in the region also need accredited K–12 education for their children without leaving the field.'),
      ('h2', 'What the school offers'),
      ('p', 'Chanak International Academy (MSA-CESS Accredited K–12; Florida DOE #134620) provides the curriculum, records and training; Coordinators and Mentors are trained and certified by Chanak. In Spain there are no ESA funds, so this project depends on gifts and on a scholarship fund for local families and missionary children (MKs). Opening depends on the municipal licences and the educational authorization that Spanish law requires.'),
      ('sec', 'alt'), ('h2', 'Year-1 goal: $50,000'),
      ('table', ['Use of funds', 'Amount'], [["Architect's technical project (about €6,000) and City Hall fees and licences", '$9,500'], ['Building work and adaptation of the premises for teaching use', '$12,500'], ['One year\'s rent of premises in Tarragona and deposit (if a local church donates space, this amount goes entirely to scholarships)', '$12,000'], ['Training of 2 Coordinators and Mentors, digital equipment, and SIS and MSA-CESS licences', '$7,000'], ['Year-1 scholarship fund for local families and missionary children', '$9,000'], ['Total', '$50,000']], True),
      ('h2', 'Give'),
      ('raw', '<p class="cta-row">' + ' '.join(f'<a class="btn btn-secondary" href="{D(L,"tarragona",a)}">{money(L,a)}</a>' for a in [50, 250, 1000, 2500, 5000, 10000]) + f' <a class="btn btn-gold" href="{D(L,"tarragona")}">Other amount</a></p>'),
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
              '**Aprendizaje acreditado.** Aprendizaje por dominio de K–12 de Chanak International Academy (acreditada por MSA-CESS, FLDOE #134620), con un estándar de dominio del 80 % antes de avanzar.',
              '**Socios anfitriones.** Iglesias y entidades comunitarias aportan el aula; Chanak aporta el currículo, la formación, los registros de los estudiantes y el cumplimiento normativo.',
              '**Modelo 60/20/20.** 60 % académico estadounidense, 20 % extensión local y bilingüe, 20 % Life Skills y liderazgo bíblico.']),
      ('sec', ''), ('h2', 'Piloto Comunitario en Florida'),
      ('p', 'Abriremos una microschool piloto en Florida para 8 a 12 estudiantes, con capacidad de crecer a 20–25 plazas, en 60 a 90 días (objetivo: primer trimestre / primavera de 2027). Un presupuesto semilla de $10,000 cubre los tres primeros meses.'),
      ('cta', [('Ver el plan completo del piloto', URLS['pilot'][L], 'secondary')]),
      ('sec', 'alt'), ('h2', 'Donación'),
      ('table', ['Donación', 'Ayuda a financiar'], [[f'<a href="{D(L,"florida-pilot",a)}">{money(L,a)}</a>', d] for a, d in [(50, 'Plataforma de aprendizaje y evaluaciones diagnósticas'), (150, 'La beca puente de una familia mientras se activan sus fondos ESA'), (500, 'Equipamiento del aula: tabletas y kits STEM'), (1500, 'Formación de Coordinadores y Mentores, verificación de antecedentes y protección infantil'), (2500, 'Preparación de una sede anfitriona y su aula'), (5000, 'Becas puente para varias familias elegibles')]]),
      ('p', 'También puede elegir otra cantidad.'), ('cta', [('Donar hoy', D(L, 'florida-pilot'), 'gold')]),
      ('sec', ''), ('h2', 'Confianza y transparencia'), ('ul', B.ES['trust']),
      ('sec', 'alt'), ('form', 'general')]
    build('home', L, 'Chanak Foundation | Microschools cristianas en Florida', 'Chanak Foundation ayuda a iglesias y entidades comunitarias a abrir microschools acreditadas y centradas en Cristo, y ayuda a familias de bajos ingresos mientras se activan sus fondos de becas.', home)
    pilot = [('h1', 'Piloto Comunitario en Florida: $10,000 y tres meses para empezar una microschool en una iglesia'),
      ('lead', 'Una microschool piloto en Florida atenderá a 8 a 12 estudiantes, con capacidad de crecer a 20–25 plazas, en 60 a 90 días (objetivo: primer trimestre / primavera de 2027). Todas las sedes operan bajo una única organización 501(c)(3), Chanak TrainUp Education, Inc., mediante un acuerdo local de afiliación con una iglesia o entidad comunitaria que aporta el aula.'),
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
      ('cta', [('Donar al piloto', D(L, 'florida-pilot'), 'gold'), ('Abrir una microschool', URLS['how'][L], 'secondary'), ('Contáctenos', '/contact.html', 'secondary')])]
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
      ('cta', [('Registre su grupo', '#stay-in-touch', 'gold')]),
      ('sec', 'alt'), ('h2', 'Ruta 2: Familias en los siete estados ESA'),
      ('p', 'Las familias de Florida, Arizona, Alabama, Utah, Wyoming, Carolina del Sur y New Hampshire pueden decirnos que desean una microschool cerca de ellas. Conectamos a las familias interesadas con sedes anfitrionas que están por abrir y les explicamos cómo funciona su beca estatal.'),
      ('cta', [('Díganos que le interesa', '#stay-in-touch', 'gold')]),
      ('h2', 'Conviene saber'),
      ('ul', ['Las microschools no son campus independientes: la acreditación pertenece a Chanak International Academy y cada sede está supervisada por Chanak.', 'El uso de ESA aplica solo en los estados donde Chanak es proveedor aprobado y solo para servicios aprobados.', 'La apertura depende de los requisitos locales; nunca prometemos fecha antes de que la sede esté autorizada.']),
      ('sec', ''), ('form', 'florida-pilot')]
    build('how', L, 'Cómo abrir una Microschool | Chanak Foundation', 'Dos rutas para abrir una microschool centrada en Cristo con Chanak Foundation: como iglesia o entidad anfitriona (desde 5 familias) o como familia en los siete estados ESA.', how)
    tarr = [('h1', 'Proyecto Luz en Tarragona: una escuela acreditada y centrada en Cristo para familias e hijos de misioneros'),
      ('lead', 'En alianza con la Asociación Cristiana EducaFe (España), Chanak Foundation reúne $50.000 USD (unos 46.000 €) para el primer año completo de una microschool K–12 acreditada en Tarragona, para 8 a 12 estudiantes.'),
      ('h2', 'Por qué Tarragona'),
      ('p', 'Tarragona fue Tarraco, capital de la provincia romana de la Hispania Tarraconense. Pablo escribió a la iglesia de Roma que pensaba viajar a España (Romanos 15:24–28). Hoy Cataluña es una comunidad orgullosa y de rica cultura en la que los cristianos evangélicos son pocos: alrededor del 3,6 % de la población de Cataluña (2023) y solo el 0,54 % del pueblo catalán según Joshua Project. Se estima que solo alrededor del 25 % de la población ha leído la Biblia. Las familias que desean una educación centrada en Cristo para sus hijos casi no tienen opciones. Las familias misioneras que sirven en la región también necesitan una educación K–12 acreditada para sus hijos sin tener que dejar el campo.'),
      ('h2', 'Qué ofrece la escuela'),
      ('p', 'Chanak International Academy (K–12 acreditada por MSA-CESS; FLDOE #134620) aporta el currículo, los registros y la formación; los Coordinadores y Mentores son formados y certificados por Chanak. En España no existen fondos ESA, por lo que este proyecto depende de donaciones y de un fondo de becas para familias locales e hijos de misioneros (MK). La apertura depende de las licencias municipales y de la autorización educativa que exige la ley española.'),
      ('sec', 'alt'), ('h2', 'Meta del año 1: $50.000'),
      ('table', ['Destino de los fondos', 'Importe'], [['Proyecto técnico de arquitecto (unos 6.000 €) y tasas y licencias municipales', '$9.500'], ['Obras y adecuación del local para uso docente', '$12.500'], ['Alquiler anual del local en Tarragona y fianza (si una iglesia local cede el espacio, este importe pasa íntegramente a becas)', '$12.000'], ['Formación de 2 Coordinadores y Mentores, equipamiento digital y licencias SIS y MSA-CESS', '$7.000'], ['Fondo de becas del año 1 para familias locales e hijos de misioneros', '$9.000'], ['Total', '$50.000']], True),
      ('h2', 'Dona'),
      ('raw', '<p class="cta-row">' + ' '.join(f'<a class="btn btn-secondary" href="{D(L,"tarragona",a)}">{money(L,a)}</a>' for a in [50, 250, 1000, 2500, 5000, 10000]) + f' <a class="btn btn-gold" href="{D(L,"tarragona")}">Otra cantidad</a></p>'),
      ('p', 'Las donaciones se hacen a Chanak TrainUp Education, Inc. (501(c)(3), EIN 36-5154011), que dirige los fondos de este proyecto junto con la Asociación Cristiana EducaFe mediante un acuerdo escrito.'),
      ('sec', ''), ('form', 'tarragona'),
      ('small', 'Fuentes: Joshua Project, Catalonian en España (sin año indicado); ARA, 29 oct. 2025 (3,6 %, datos de 2023).')]
    build('tarr', L, 'Proyecto Luz en Tarragona | Chanak Foundation', 'Chanak Foundation y la Asociación Cristiana EducaFe reúnen $50.000 para el primer año de una microschool K–12 acreditada y centrada en Cristo en Tarragona, España.', tarr)

# ------------------------------------------------------------------ KOREAN (owner-supplied text only)
def ko():
    L = 'ko'
    ids = '비영리 법인 IRS 501(c)(3) | EIN: 36-5154011 | FDACS #CH84302 | Candid Gold 2026'
    intro = '차낙 트레인업 에듀케이션(Chanak TrainUp Education, Inc.)은 MSA-CESS K–12 인증(FLDOE #134620) 교육 기반 아래, 지역 교회 및 공동체와의 협약을 통해 검증된 기독교 마이크로 스쿨(Microschool) 설립과 장학 사업을 지원합니다. 모든 지부는 단일 501(c)(3) 비영리 법인 체계 안에서 운영되며, 현지에서 훈련된 코디네이터(Coordinators)와 멘토(Mentors)가 학생 한 명 한 명을 성경적 가치관과 완전학습(Mastery Learning 80% 기준, 60/20/20 교육과정)으로 지도합니다.'
    routes = ['**지역 교회 및 협력 기관 (최소 5가정 이상):** 안전한 공간과 코디네이터를 준비하면, 차낙이 교육과정, SIS 학사 시스템, 멘토 지원 및 주정부 교육 장학금(ESA) 행정 전반을 60~90일 내에 지원합니다.',
              '**미국 7개 승인 주(State) 가정:** 플로리다, 애리조나, 앨라배마, 유타, 와이오밍, 사우스캐롤라이나, 뉴햄프셔의 ESA 교육 바우처 프로그램 연계 안내를 받으실 수 있습니다.']
    pil_h = '플로리다 커뮤니티 파일럿 (Florida Community Pilot) — 목표 모금액: $10,000 USD'
    pil_p = '3개월 초기 정착 및 저소득층 가정(연방 빈곤선 185% 이하 약 50%) 지원을 위한 종자 기금입니다(이후 주정부 ESA 기금으로 자립 운영):'
    pil_rows = [['$4,500 USD', '저소득층 학생을 위한 브릿지 장학금 (ESA 승인 기간 학습 지원)'], ['$2,500 USD', '협력 교회/기관 내 기존 교실 환경 개선 및 STEM/디지털 학습 장비'], ['$2,000 USD', '현지 코디네이터 2명 및 멘토 전문 교육·신원조회(Safeguarding)'], ['$1,000 USD', 'SIS 학사 플랫폼, 진단 평가 및 운영 보험']]
    give = '후원하기 (Donate to Chanak TrainUp Education, Inc.)'
    amts = [50, 150, 500, 1500, 2500, 5000]
    gl = '<p class="cta-row">' + ' '.join(f'<a class="btn btn-secondary" href="{D(L,"florida-pilot",a)}">{money(L,a)}</a>' for a in amts) + f' <a class="btn btn-gold" href="{D(L,"florida-pilot")}">직접 입력</a></p>'
    home = [('h1', '가정과 지역 교회를 세우는 기독교 K–12 마이크로 스쿨 네트워크'), ('small', '차낙 트레인업 에듀케이션 (Chanak TrainUp Education, Inc.) · ' + ids), ('lead', intro),
            ('cta', [(give, B.URL[L], 'gold'), ('플로리다 커뮤니티 파일럿', URLS['pilot'][L], 'secondary')]),
            ('sec', 'alt'), ('h2', '마이크로 스쿨 설립 2가지 경로'), ('ol', routes), ('cta', [('마이크로 스쿨 설립 2가지 경로', URLS['how'][L], 'secondary')]),
            ('sec', ''), ('h2', pil_h), ('p', pil_p), ('table', ['금액', '용도'], pil_rows), ('h2', give), ('raw', gl),
            ('sec', 'alt'), ('form', 'general')]
    build('home', L, '차낙 트레인업 에듀케이션 | Chanak Foundation', '가정과 지역 교회를 세우는 기독교 K–12 마이크로 스쿨 네트워크. 플로리다 커뮤니티 파일럿 목표 모금액 $10,000.', home, TODO_T)
    pilot = [('h1', pil_h), ('small', ids), ('lead', pil_p), ('table', ['금액', '용도'], pil_rows), ('h2', give), ('raw', gl), ('sec', 'alt'), ('form', 'florida-pilot')]
    build('pilot', L, '플로리다 커뮤니티 파일럿 | Chanak Foundation', '플로리다 커뮤니티 파일럿 — 목표 모금액 $10,000 USD. 3개월 초기 정착 및 저소득층 가정 지원.', pilot, TODO_T)
    how = [('h1', '마이크로 스쿨 설립 2가지 경로'), ('lead', intro), ('ol', routes), ('sec', 'alt'), ('form', 'florida-pilot')]
    build('how', L, '마이크로 스쿨 설립 | Chanak Foundation', '지역 교회 및 협력 기관(최소 5가정) 또는 미국 7개 승인 주 가정을 위한 마이크로 스쿨 설립 2가지 경로.', how, TODO_T)
    rows = [['$9,500 USD', '건축 기술 설계 프로젝트(약 6,000유로) 및 시청 교육용 인허가 비용'], ['$12,500 USD', '교육 시설 법적 기준에 맞춘 교실 리모델링 및 안전 설비 공사'], ['$12,000 USD', '타라고나 1년차 공간 임대 및 보증금 (현지 교회가 공간을 무상 제공할 경우 전액 학생 장학금으로 전환)'], ['$7,000 USD', '현지 코디네이터 2명 및 멘토 교육, 디지털 학습 장비, SIS/MSA-CESS 라이선스'], ['$9,000 USD', '현지 가정 및 선교사 자녀(MK) 1년차 장학 기금']]
    tg = '<p class="cta-row">' + ' '.join(f'<a class="btn btn-secondary" href="{D(L,"tarragona",a)}">{money(L,a)}</a>' for a in [50, 250, 1000, 2500, 5000, 10000]) + f' <a class="btn btn-gold" href="{D(L,"tarragona")}">직접 입력</a></p>'
    tarr = [('h1', '역사적인 타라고나(타라코)의 빛 — 기독교 교육 및 선교사 자녀(MK) 지원'), ('lead', 'Light in Historic Tarragona (Tarraco), Spain — 목표 모금액: $50,000 USD (약 46,000유로)'),
            ('p', '스페인 카탈루냐는 깊고 풍요로운 문화와 역사를 지닌 공동체이지만, 오늘날 유럽에서 가장 영적 필요가 큰 선교지 중 하나입니다. 선교 통계(Joshua Project 등)에 따르면 카탈루냐 토착민 중 복음주의 기독교인은 약 0.54%에 불과하며(카탈루냐 전체 인구 기준 약 3.6%), 성경을 한 번이라도 읽어본 비율도 약 25% 수준으로 추정됩니다.'),
            ('p', '로마서 15장 24절과 28절에서 사도 바울이 서바나(스페인) 방문을 계획했던 역사적 기록과 초기 교회의 전승은 고대 로마의 중심지였던 타라코(현 타라고나)를 가리킵니다. 차낙 트레인업 에듀케이션(Chanak TrainUp Education, Inc.)은 스페인 현지 협력 기관인 기독교 협회 에두카페(Asociación Cristiana EducaFe)와 함께 타라고나에 기독교 교육 공동체를 세우고, 현지 가정과 유럽 내 한인 선교사 자녀(MK)들에게 MSA-CESS 인증 미국 K–12 교육 과정을 제공하고자 합니다(스페인에는 미국식 ESA 정부 지원 제도가 없어 초기 설립 및 장학 후원이 필수적입니다).'),
            ('sec', 'alt'), ('h2', '타라고나 1년차 설립 투명 예산 — 총 $50,000 USD'), ('table', ['금액', '용도'], rows),
            ('h2', '후원 참여'), ('p', '미국 501(c)(3) 세금 공제 가능 · 수취 법인: Chanak TrainUp Education, Inc.'), ('raw', tg), ('sec', ''), ('form', 'tarragona')]
    build('tarr', L, '타라고나의 빛 프로젝트 | Chanak Foundation', '역사적인 타라고나(타라코)의 빛 — 기독교 교육 및 선교사 자녀(MK) 지원. 목표 모금액 $50,000 USD.', tarr, TODO_R)

# ------------------------------------------------------------------ FRENCH (owner-supplied text only)
def fr():
    L = 'fr'
    ids = 'Organisation à but non lucratif IRS 501(c)(3) | EIN : 36-5154011 | FDACS #CH84302 | Candid Gold 2026'
    intro = "Chanak TrainUp Education, Inc. soutient le développement de Microschools chrétiennes accréditées (MSA-CESS K–12, FLDOE #134620) à travers des accords d'affiliation locale avec des églises et des partenaires communautaires. Chaque site opère sous notre unique entité 501(c)(3), avec des Coordinateurs (Coordinators) sur place et des Mentors assurant le suivi académique (Mastery Learning 80 %, modèle 60/20/20)."
    routes = ["**Voie 1 — Église ou partenaire local (dès 5 familles) :** vous apportez un espace sûr et des Coordinateurs locaux formés ; Chanak fournit le cadre accrédité, la plateforme SIS, les Mentors et la gestion des bourses ESA.",
              "**Voie 2 — Familles dans les 7 États ESA approuvés :** Floride, Arizona, Alabama, Utah, Wyoming, Caroline du Sud et New Hampshire."]
    pil_h = 'Pilote Communautaire en Floride (Florida Community Pilot) — Objectif : 10 000 USD (3 mois de démarrage)'
    rows = [['4 500 USD', "Bourses passerelles directes pour les élèves issus de foyers à faibles revenus (≤185 % FPL) durant l'activation des fonds ESA."], ['2 500 USD', "Adaptation des locaux existants de l'entité hôte et équipement pédagogique de base."], ['2 000 USD', "Formation et certification de 2 Coordinateurs locaux et Mentors (vérifications et protection de l'enfance incluses)."], ['1 000 USD', 'Plateforme SIS, évaluations diagnostiques et assurance opérationnelle.']]
    gl = '<p class="cta-row">' + ' '.join(f'<a class="btn btn-secondary" href="{D(L,"florida-pilot",a)}">{money(L,a)}</a>' for a in [50, 150, 500, 1500, 2500, 5000]) + f' <a class="btn btn-gold" href="{D(L,"florida-pilot")}">Autre montant</a></p>'
    home = [('h1', 'Réseau de Microschools Chrétiennes K–12 pour les Familles et les Églises'), ('small', 'Chanak TrainUp Education, Inc. · ' + ids), ('lead', intro),
            ('cta', [('Donner', B.URL[L], 'gold'), ('Pilote Communautaire en Floride', URLS['pilot'][L], 'secondary')]),
            ('sec', 'alt'), ('h2', 'Comment ouvrir une Microschool'), ('ul', routes), ('cta', [('Comment ouvrir une Microschool', URLS['how'][L], 'secondary')]),
            ('sec', ''), ('h2', pil_h), ('table', ['Montant', 'Utilisation'], rows), ('raw', gl), ('sec', 'alt'), ('form', 'general')]
    build('home', L, 'Chanak TrainUp Education | Microschools chrétiennes K–12', "Réseau de Microschools chrétiennes K–12 pour les familles et les églises. Pilote communautaire en Floride : objectif 10 000 USD.", home, TODO_T)
    pilot = [('h1', pil_h), ('small', ids), ('lead', intro), ('table', ['Montant', 'Utilisation'], rows), ('raw', gl), ('sec', 'alt'), ('form', 'florida-pilot')]
    build('pilot', L, 'Pilote Communautaire en Floride | Chanak Foundation', 'Pilote Communautaire en Floride — objectif 10 000 USD, 3 mois de démarrage.', pilot, TODO_T)
    how = [('h1', 'Comment ouvrir une Microschool'), ('lead', intro), ('ul', routes), ('sec', 'alt'), ('form', 'florida-pilot')]
    build('how', L, 'Comment ouvrir une Microschool | Chanak Foundation', "Deux voies pour ouvrir une Microschool : église ou partenaire local (dès 5 familles) ou famille dans les 7 États ESA approuvés.", how, TODO_T)
    trows = [['9 500 USD', "Projet technique d'architecte (~6 000 €) et taxes municipales d'activité éducative."], ['12 500 USD', 'Travaux et mise aux normes des installations pour usage scolaire.'], ['12 000 USD', "Loyer annuel et caution à Tarragone (réaffectés intégralement aux bourses si une église locale met un espace à disposition)."], ['7 000 USD', 'Formation de 2 Coordinateurs et Mentors, équipement numérique et licences SIS/MSA-CESS.'], ['9 000 USD', 'Fonds de bourses Année 1 pour les familles locales et les familles missionnaires.']]
    tg = '<p class="cta-row">' + ' '.join(f'<a class="btn btn-secondary" href="{D(L,"tarragona",a)}">{money(L,a)}</a>' for a in [50, 250, 1000, 2500, 5000, 10000]) + f' <a class="btn btn-gold" href="{D(L,"tarragona")}">Autre montant</a></p>'
    tarr = [('h1', "Projet : Lumière sur l'historique Tarragone (Tarraco) — Éducation chrétienne et soutien aux familles missionnaires (Espagne)"), ('lead', 'Objectif transparent (Année 1) : 50 000 USD (environ 46 000 €)'),
            ('p', "La Catalogne possède une culture riche et ancienne, mais demeure l'un des champs missionnaires les plus nécessiteux d'Europe : selon des estimations missionnaires (Joshua Project), les chrétiens évangéliques ne représentent qu'environ 0,54 % des Catalans autochtones (et 3,6 % de la population globale en Catalogne), tandis qu'on estime que seulement environ 25 % de la population a déjà lu la Bible."),
            ('p', "La tradition historique et le projet de l'apôtre Paul de se rendre en Espagne (Romains 15:24–28) sont étroitement liés à l'antique Tarraco (actuelle Tarragone). En partenariat avec l'Asociación Cristiana EducaFe en Espagne (où il n'existe pas de fonds publics ESA), Chanak TrainUp Education, Inc. lève 50 000 USD pour ouvrir un centre d'appui éducatif chrétien à Tarragone et accompagner les enfants de missionnaires (MK) :"),
            ('table', ['Montant', 'Utilisation'], trows), ('sec', 'alt'),
            ('p', 'Tous les dons sont perçus par Chanak TrainUp Education, Inc. (501(c)(3), EIN 36-5154011).'), ('raw', tg), ('sec', ''), ('form', 'tarragona')]
    build('tarr', L, 'Projet Lumière à Tarragone | Chanak Foundation', "Lumière sur l'historique Tarragone (Tarraco) : éducation chrétienne et soutien aux familles missionnaires. Objectif : 50 000 USD.", tarr, TODO_R)

if __name__ == '__main__':
    en(); es(); ko(); fr()
