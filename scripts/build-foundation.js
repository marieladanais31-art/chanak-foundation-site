'use strict';

const fs = require('node:fs');
const path = require('node:path');
const copy = require('./foundation-copy');
const projectCopy = require('./foundation-projects');
const output = path.join(__dirname, '..', 'public');
const domain = 'https://chanakfoundation.org';
const locales = ['en','es','ko','fr'];
const names = {en:'English',es:'Español',ko:'한국어',fr:'Français'};
const legal = 'Chanak TrainUp Education, Inc.';
const address = '7901 4th St N, Ste 300, St. Petersburg, FL 33702';
const ids = 'Florida Non-Profit #N25000012528 · IRS 501(c)(3) Public Charity 509(a)(2) · EIN: 36-5154011 · UEI: T1X3XNBUKSE5 · FDACS #CH84302 · 2026 Candid Gold Seal';
const notice = 'A COPY OF THE OFFICIAL REGISTRATION AND FINANCIAL INFORMATION MAY BE OBTAINED FROM THE DIVISION OF CONSUMER SERVICES BY CALLING TOLL-FREE WITHIN THE STATE AT 1-800-HELP-FLA (1-800-435-7352) OR BY VISITING WWW.FLORIDACONSUMERHELP.COM. REGISTRATION DOES NOT IMPLY ENDORSEMENT, APPROVAL, OR RECOMMENDATION BY THE STATE.';
const rows = {florida:[4500,2500,2000,1000],tarragona:[9500,12500,12000,7000,9000]};
const payment = {florida:'https://buy.stripe.com/8x2eVe7NffNHgA060267S0m',tarragona:'https://buy.stripe.com/8x28wQ3wZ30VcjK3RU67S0f'};
const slugs = {
  home:['','','',''],about:'about',mission:'mission',programs:'programs',impact:'impact',transparency:'transparency',privacy:'privacy',contact:'contact',donate:'donate',terms:'terms',funding:'education-funding',florida:'microschools-pilot',tarragona:'projects/tarragona',
  confirmed:['subscription-confirmed','suscripcion-confirmada','subscription-confirmed','abonnement-confirme'],thanks:['thank-you','gracias','thank-you','merci'],
};
const routes = Object.fromEntries(locales.map((lang,index)=>[lang,Object.fromEntries(Object.entries(slugs).map(([key,value])=>[key,'/'+[lang==='en'?'':lang,Array.isArray(value)?value[index]:value].filter(Boolean).join('/')]))]));
const escape = (str) => String(str).replace(/[&<>"']/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const usd = value => `$${value.toLocaleString('en-US')} USD`;
const link = (href,label,style='') => `<a${style?` class="${style}"`:''} href="${escape(href)}">${escape(label)}</a>`;
const p = str => `<p>${escape(str)}</p>`;
const html = (str, name) => fs.writeFileSync(name, str+'\n');
const group = (title, body, css='panel') => `<section class="${css}"><h2>${escape(title)}</h2>${body}</section>`;
const actions = (...links) => `<div class="actions">${links.join('')}</div>`;
const kind = key => Object.hasOwn(rows,key);
const totals = Object.fromEntries(Object.entries(rows).map(([key,amounts])=>[key,amounts.reduce((a,b)=>a+b,0)]));

function render(lang, key) {
  const t=copy[lang], pc=projectCopy[lang], r=routes[lang];
  const title=key==='home'?pc.homeTitle:t.titles[key];
  const legalBlock = `<strong>${legal}</strong>${p(ids)}${p(address)}${p(t.board)}`;
  const noticeBlock = `<p class="notice" lang="en">${notice}</p>${p(t.deduction)}`;
  const apply = link(kind(key)?`${r.contact}#${key}`:r.contact,t.apply,'button secondary');
  const scholarshipLink = link(kind(key)?payment[key]:r.donate,pc.scholarships,'button');
  const steps = (heading, values) => group(heading, `<ol class="steps">${values.map(([label,detail])=>`<li><h3>${escape(label)}</h3>${p(detail)}</li>`).join('')}</ol>`, 'project-section');
  const indicators = group(pc.tracking, `<ul class="indicator-list">${pc.indicators.map(i=>`<li>${escape(i)}</li>`).join('')}</ul>`, 'panel');
  const audiences = group(pc.audiences, `<div class="audience-grid">${pc.audiencesList.map(([label,detail])=>`<article><h3>${escape(label)}</h3>${p(detail)}</article>`).join('')}</div>${actions(apply,scholarshipLink)}`, 'project-section');
  const projectLinks = ['florida','tarragona'].map(project=>link(r[project],t.titles[project]));
  const fund = key==='florida'?'florida-pilot':key==='tarragona'?'tarragona':'general';
  const newsletter = `<section class="panel newsletter" id="newsletter"><h2>${escape(t.subscribe)}</h2><form action="/api/subscribe" method="post" data-fund="${fund}" data-pending="${escape(t.pending)}" data-failure="${escape(t.failure)}" data-disabled="${escape(t.disabled)}"><label>${escape(t.name)}<input name="name" autocomplete="name" required minlength="2" maxlength="120"></label><label>${escape(t.email)}<input name="email" autocomplete="email" type="email" required maxlength="254"></label><label class="trap" aria-hidden="true">Website<input name="website_hp" tabindex="-1" autocomplete="off"></label><input type="hidden" name="locale" value="${lang}"><input type="hidden" name="fund" value="${fund}"><label class="check"><input type="checkbox" name="consent" required><span>${escape(t.consent)} ${link(r.privacy,t.titles.privacy)}</span></label><button class="button" type="submit" disabled>${escape(t.subscribe)}</button><p class="feedback" role="status" aria-live="polite"></p></form></section>`;
  const projectFacts = project => `<div class="project-facts"><strong>${usd(totals[project])}</strong><span>${escape(project==='florida'?t.threeMonths:t.yearOne)}</span><span>${escape(pc.underway)}</span></div>`;
  const cards = `<section class="project-section" id="projects"><h2>${escape(pc.projectsTitle)}</h2><div class="projects">${['florida','tarragona'].map(project=>`<article class="panel project-card project-${project}"><h3>${link(r[project],t.titles[project])}</h3>${projectFacts(project)}${p(t[project])}</article>`).join('')}</div></section>`;
  let body='';
  if (kind(key)) {
    const labels=key==='florida'?t.flBudget:t.taBudget;
    const table=`<div class="table-scroll"><table><caption>${escape(t.budget)}</caption><thead><tr><th scope="col">${escape(t.item)}</th><th scope="col">USD</th></tr></thead><tbody>${rows[key].map((n,i)=>`<tr><th scope="row">${escape(labels[i])}</th><td>${usd(n)}</td></tr>`).join('')}</tbody><tfoot><tr><th scope="row">${escape(t.total)}</th><td>${usd(totals[key])}</td></tr></tfoot></table></div>`;
    body=steps(pc.plan,key==='florida'?pc.flSteps:pc.taSteps)+`<section class="panel" id="budget">${table}${p(t[key==='florida'?'floridaModel':'tarragonaModel'])}${actions(scholarshipLink,apply)}${p(t.recipient)}${noticeBlock}</section>`+indicators+newsletter;
  } else {
    const bodies={
      home:cards+steps(pc.purpose,pc.common)+audiences+newsletter,
      programs:cards+steps(pc.purpose,pc.common)+audiences+newsletter,
      about:group(t.legalLabel,legalBlock+p(t.certification)+`<dl><dt>Mariela Andrade</dt><dd>${escape(t.mariela)}</dd><dt>Elías Vidal</dt><dd>${escape(t.elias)}</dd></dl>`)+actions(...projectLinks),
      mission:steps(pc.purpose,pc.common)+cards,impact:indicators+cards,
      transparency:group(t.legalLabel,legalBlock+p(t.recipient)+noticeBlock)+cards,
      privacy:`<section class="panel">${t.privacyText.map(p).join('')}${p('info@chanakfoundation.org')}</section>`,
      contact:`<div class="projects">${['florida','tarragona'].map(pr=>`<article class="panel" id="${pr}"><h2>${escape(t.titles[pr])}</h2>${p(t.application)}${link(`mailto:info@chanakfoundation.org?subject=${encodeURIComponent('Application / Postulación — '+t.titles[pr])}`,t.apply,'button secondary')}</article>`).join('')}</div>${audiences}${newsletter}`,
      donate:`<div class="projects">${['florida','tarragona'].map(pr=>`<article class="panel"><h2>${link(r[pr],t.titles[pr])}</h2>${p(t[pr])}${link(payment[pr],t.donate,'button')}</article>`).join('')}</div><section class="panel">${p(t.recipient)}${noticeBlock}</section>${newsletter}`,
      terms:`<section class="panel">${p(t.recipient)}${p(t.deduction)}${link(r.privacy,t.titles.privacy)}</section>`,
      funding:actions(link(r.florida,t.titles.florida),apply)+newsletter,
      confirmed:actions(link(r.home,'Chanak Foundation')),
      thanks:`<section class="panel">${p(t.noPayment)}${p(t.recipient)}${noticeBlock}</section>${actions(link(r.home,'Chanak Foundation'))}`,
    };
    body=bodies[key];
  }
  const privateRoute=key==='confirmed'||key==='thanks';
  const description=key==='home'?pc.overview:kind(key)?t[key]:t.texts[key];
  const navKeys=['florida','tarragona','programs','transparency','contact','donate'];
  const langLinks=locales.map(code=>`<a href="${routes[code][key]}" lang="${code}" hreflang="${code}"${code===lang?' aria-current="true"':''}>${names[code]}</a>`).join('');
  const nav=navKeys.map(k=>`<a href="${r[k]}"${k===key?' aria-current="page"':''}>${escape(k==='donate'?t.donate:k==='programs'?t.projects:t.titles[k])}</a>`).join('');
  return `<!doctype html>
<html lang="${lang}">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="${escape(description)}">
  ${privateRoute?'<meta name="robots" content="noindex">':''}
  <title>${escape(title)} | Chanak Foundation</title>
  <link rel="canonical" href="${domain}${r[key]}">
  ${locales.map(l=>`<link rel="alternate" hreflang="${l}" href="${domain}${routes[l][key]}">`).join('\n  ')}
  <link rel="alternate" hreflang="x-default" href="${domain}${routes.en[key]}">
  <link rel="icon" href="/assets/chanak_logo_embedded.svg">
  <link rel="stylesheet" href="/assets/foundation.css?v=2">
  <script src="/assets/foundation.js?v=1" defer></script>
</head>
<body data-page="${key}">
<a class="skip" href="#content">${escape(t.skip)}</a>
<header class="site-header"><div class="wrap header"><a href="${r.home}" aria-label="Chanak Foundation"><img width="184" height="60" src="/assets/chanak_foundation_logo_transparent.png" alt="Chanak Foundation"></a><button type="button" class="menu-toggle" aria-expanded="false" aria-controls="main-nav" hidden>${escape(t.menu)}</button><nav class="main-nav" id="main-nav" aria-label="${escape(t.menu)}">${nav}</nav><nav class="language" aria-label="${escape(t.language)}">${langLinks}</nav></div></header>
<main id="content"><section class="hero${key==='home'?' hero-opening':kind(key)?' hero-project':''}"><div class="wrap"><p class="eyebrow">${escape(key==='home'?pc.opening:'Chanak Foundation')}</p><h1>${escape(title)}</h1>${p(description)}${kind(key)?projectFacts(key)+actions(scholarshipLink,apply):key==='home'?actions(scholarshipLink,apply):''}</div></section><div class="wrap content">${body}</div></main>
<footer class="site-footer"><div class="wrap footer"><div>${legalBlock}</div><nav aria-label="${escape(t.legalLabel)}">${['about','privacy','transparency','terms','contact'].map(k=>link(r[k],t.titles[k])).join('')}<button class="text-button" type="button" data-privacy-open>${escape(t.privacyOptions)}</button></nav></div></footer>
<dialog id="privacy-choices" aria-label="${escape(t.privacyOptions)}"><p>${escape(t.privacyPrompt)}</p><form method="dialog" class="actions"><button class="button secondary" data-choice="declined">${escape(t.decline)}</button><button class="button" data-choice="granted">${escape(t.accept)}</button></form></dialog>
</body></html>`;
}

fs.mkdirSync(path.join(output,'assets'),{recursive:true});
for(const name of ['foundation.css','foundation.js','chanak_logo_embedded.svg','chanak_foundation_logo_transparent.png']) fs.copyFileSync(path.join(__dirname,'..','assets',name),path.join(output,'assets',name));
for(const lang of locales) {
  for(const [key,route] of Object.entries(routes[lang])) {
    const dir=path.join(output,route.slice(1)); fs.mkdirSync(dir,{recursive:true}); html(render(lang,key),path.join(dir,'index.html'));
  }
}
const schema='http://www.sitemaps.org/schemas/sitemap/0.9';
const urls=locales.flatMap(lang=>Object.entries(routes[lang]).filter(([key])=>key!=='thanks'&&key!=='confirmed').map(([,url])=>`  <url><loc>${domain}${url}</loc></url>`));
html(`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="${schema}">\n${urls.join('\n')}\n</urlset>`,path.join(output,'sitemap.xml'));
html(`User-agent: *\nAllow: /\nSitemap: ${domain}/sitemap.xml`,path.join(output,'robots.txt'));
console.log(`Built ${Object.keys(slugs).length*locales.length} Foundation pages.`);
