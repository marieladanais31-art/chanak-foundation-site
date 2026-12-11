'use strict';

const fs = require('node:fs');
const path = require('node:path');
const copy = require('./foundation-copy');
const projectCopy = require('./foundation-projects');
const storyCopy = require('./foundation-story');
const programCopy = require('./foundation-programs');
const pilotCopy = require('./foundation-pilot');
const donorCopy = require('./foundation-donor');
const stateCopy = require('./foundation-states');
const homeCopy = require('./foundation-home');
const impactCopy = require('./foundation-impact');
const placesCopy = require('./foundation-places');
const withTitles = (copy) => { for (const [code, extra] of Object.entries(impactCopy)) if (copy[code]) Object.assign(copy[code].titles, extra.titles); };
withTitles(copy);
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
const photos = {
  team: { name: 'team-chanak-800.webp', height: 600 },
  mariela: { name: 'mariela-speaking-800.webp', height: 533 },
  church: { name: 'team-church-spain-800.webp', height: 523 },
  panama: { name: 'pa-community-meeting-800.webp', height: 600 },
  programs: { name: 'program-teamwork-circle-800.webp', height: 1067 },
};
const slugs = {
  home:['','','',''],about:'about',mission:'mission',programs:'programs',impact:'impact',transparency:'transparency',privacy:'privacy',contact:'contact',donate:'donate',terms:'terms',funding:'education-funding',florida:'microschools-pilot',tarragona:'projects/tarragona',
  panama:'projects/panama',youth:'youth-readiness',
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
  const t=copy[lang], pc=projectCopy[lang], story=storyCopy[lang], programs=programCopy[lang], r=routes[lang];
  const pilot=pilotCopy[lang];
  const program=key==='panama'||key==='youth'?programs[key]:null;
  const title=program?.title??(key==='home'?story.headline:key==='about'?story.title:t.titles[key]);
  const legalBlock = `<strong>${legal}</strong>${p(ids)}${p(address)}${p(t.board)}`;
  const noticeBlock = `<p class="notice" lang="en">${notice}</p>${p(t.deduction)}`;
  const apply = link(key==='florida'?'#familias-esa':kind(key)?`${r.contact}#${key}`:r.contact,t.apply,'button secondary');
  const scholarshipLink = link(kind(key)?payment[key]:r.donate,pc.scholarships,'button');
  const steps = (heading, values) => group(heading, `<ol class="steps">${values.map(([label,detail])=>`<li><h3>${escape(label)}</h3>${p(detail)}</li>`).join('')}</ol>`, 'project-section');
  const indicators = group(pc.tracking, `<ul class="indicator-list">${pc.indicators.map(i=>`<li>${escape(i)}</li>`).join('')}</ul>`, 'panel');
  const audiences = group(pc.audiences, `<div class="audience-grid">${pc.audiencesList.map(([label,detail])=>`<article><h3>${escape(label)}</h3>${p(detail)}</article>`).join('')}</div>${actions(apply,scholarshipLink)}`, 'project-section');
  const photo = (id, priority=false) => {
    const {name,height}=photos[id];
    const caption=id==='panama'?programs.archive:id==='programs'?programs.activity:story[id];
    return `<figure class="story-photo"><img src="/assets/${name}" width="800" height="${height}" alt="" decoding="async" ${priority?'fetchpriority="high"':'loading="lazy"'}><figcaption>${escape(caption)}</figcaption></figure>`;
  };
  const storySection = (heading, text, image, extra='') => `<section class="story-section"><div class="story-text"><h2>${escape(heading)}</h2>${p(text)}${extra}</div>${photo(image)}</section>`;
  const faithSection = storySection(story.faithTitle,story.faith,'church',`<blockquote>${p(story.verse)}</blockquote>`);
  const timeline = group(story.timelineTitle,`<ol class="timeline">${story.milestones.map(([year,label,detail])=>`<li><time datetime="${year}">${year}</time><div><h3>${escape(label)}</h3>${p(detail)}</div></li>`).join('')}</ol>`,'project-section timeline-section');
  const leaders = `<section class="story-section"><div class="story-text"><h2>${escape(story.leadership)}</h2><dl><dt>Mariela Andrade</dt><dd lang="en">${escape(t.mariela)}</dd><dt>Elías Vidal</dt><dd lang="en">${escape(t.elias)}</dd></dl></div>${photo('mariela')}</section>`;
  const fund = key==='florida'?'florida-pilot':key==='tarragona'?'tarragona':'general';
  const newsletter = `<section class="panel newsletter" id="newsletter"><h2>${escape(t.subscribe)}</h2><form action="/api/subscribe" method="post" data-fund="${fund}" data-pending="${escape(t.pending)}" data-failure="${escape(t.failure)}" data-disabled="${escape(t.disabled)}"><label>${escape(t.name)}<input name="name" autocomplete="name" required minlength="2" maxlength="120"></label><label>${escape(t.email)}<input name="email" autocomplete="email" type="email" required maxlength="254"></label><label class="trap" aria-hidden="true">Website<input name="website_hp" tabindex="-1" autocomplete="off"></label><input type="hidden" name="locale" value="${lang}"><input type="hidden" name="fund" value="${fund}"><label class="check"><input type="checkbox" name="consent" required><span>${escape(t.consent)} ${link(r.privacy,t.titles.privacy)}</span></label><button class="button" type="submit" disabled>${escape(t.subscribe)}</button><p class="feedback" role="status" aria-live="polite"></p></form></section>`;
  const projectFacts = project => `<div class="project-facts"><strong>${usd(totals[project])}</strong><span>${escape(project==='florida'?t.threeMonths:t.yearOne)}</span><span>${escape(pc.underway)}</span></div>`;
  const programCard = (id) => {
    const {title,summary,status}=programs[id];
    return `<article class="panel project-card project-${id}"><h3>${link(r[id],title)}</h3><div class="project-facts"><span>${escape(status)}</span></div>${p(summary)}</article>`;
  };
  const cards = `<section class="project-section" id="projects"><h2>${escape(pc.projectsTitle)}</h2><div class="projects microschool-projects">${['florida','tarragona'].map(project=>`<article class="panel project-card project-${project}"><h3>${link(r[project],t.titles[project])}</h3>${projectFacts(project)}${p(t[project])}</article>`).join('')}${programCard('panama')}</div></section>`;
  const youthSection = `<section class="project-section youth-section" id="youth"><h2>${escape(programs.trackTitle)}</h2>${programCard('youth')}</section>`;
  const emailProgram = (id) => link(`mailto:info@chanakfoundation.org?subject=${encodeURIComponent(programs[id].title)}`,programs.contact,'button secondary');
  const programContact = (id) => `<article class="panel" id="${id}"><h2>${link(r[id],programs[id].title)}</h2>${p(programs[id].invitation)}${emailProgram(id)}</article>`;
  const interestForm = (audience, id, heading, intro) => `<section class="panel newsletter" id="${id}"><h2>${escape(heading)}</h2>${p(intro)}<form action="/api/submit-orientation" method="post" data-interest="${audience}" data-received="${escape(pilot.received)}" data-failure="${escape(pilot.failure)}"><label>${escape(t.name)}<input name="guardian_name" autocomplete="name" required minlength="2" maxlength="100"></label><label>${escape(t.email)}<input name="guardian_email" autocomplete="email" type="email" required maxlength="120"></label><label class="trap" aria-hidden="true">Website<input name="website_hp" tabindex="-1" autocomplete="off"></label><input type="hidden" name="locale" value="${lang}"><label class="check"><input type="checkbox" name="consent_given" required><span>${escape(pilot.consent)} ${link(r.privacy,t.titles.privacy)}</span></label><button class="button" type="submit">${escape(pilot.submit)}</button><p class="feedback" role="status" aria-live="polite"></p></form>${link(`mailto:info@chanakfoundation.org?subject=${encodeURIComponent(heading+' · Florida Community Pilot')}`,pilot.email)}</section>`;
  const pilotInterest = `<div class="projects">${interestForm('families','familias-esa',pilot.families,pilot.familyIntro)}${interestForm('hosts','iglesias',pilot.hosts,pilot.hostIntro)}</div>`;
  const pic = (name,w,h,caption,alt='',css='') => `<figure class="dn-photo${css}"><img src="/assets/${name}" width="${w}" height="${h}" alt="${escape(alt)}">${caption?`<figcaption>${escape(caption)}</figcaption>`:''}</figure>`;
  const dnCards = items => `<div class="dn-grid">${items.map(([h,d])=>`<article class="dn-card"><h3>${escape(h)}</h3>${p(d)}</article>`).join('')}</div>`;
  const dnFacts = items => `<div class="dn-facts">${items.map(([a,b])=>`<div><strong>${escape(a)}</strong><span>${escape(b)}</span></div>`).join('')}</div>`;
  const dnSection = (title,content,id='') => `<section class="dn-section"${id?` id="${id}"`:''}><h2>${escape(title)}</h2>${content}</section>`;
  const donor = () => {
    const d=donorCopy[lang];
    if (key==='florida') {
      const f=d.fl;
      const hero=`<section class="dn-hero"><div class="wrap"><div class="dn-split"><div><p class="dn-eyebrow">${escape(f.eyebrow)}</p><h1>${escape(f.headline)}</h1>${p(f.lead)}${actions(link(payment.florida,f.give,'button'),link('#familias-esa',pilot.families,'button secondary'),link('#iglesias',pilot.hosts,'button secondary'))}</div>${pic('fl-aula.webp',1600,892,d.illustrative,'',' dn-cover')}</div>${dnFacts(f.facts)}</div></section>`;
      const states=group(pilot.statesTitle,p(pilot.statesText)+actions(link('#iglesias',pilot.statesCta,'button secondary')),'panel');
      const budget=dnSection(f.choose,`<div class="dn-grid">${rows.florida.map((n,i)=>`<article class="dn-card"><strong class="dn-amount">${usd(n)}</strong>${p(t.flBudget[i])}</article>`).join('')}</div><p><strong>${escape(t.total)}: ${usd(totals.florida)}</strong></p>${p(t.floridaModel)}${actions(scholarshipLink,apply)}${p(t.recipient)}${noticeBlock}`,'budget');
      const photos3=['fl-manos-lego.jpg','fl-manos-huerto.jpg','fl-mesa-aula.jpg'];
      const sizes=[[550,350],[630,420],[1000,600]];
      const learning=dnSection(f.learning,dnCards(d.model)+`<div class="dn-grid dn-gallery">${photos3.map((n,i)=>pic(n,...sizes[i],f.captions[i])).join('')}</div>${p(f.photoNote)}`);
      return {hero, body:states+budget+learning+`<div id="actividades">${steps(pc.plan,pc.flSteps)}</div>`+indicators+pilotInterest+newsletter};
    }
    const a=d.ta;
    const mail=`mailto:info@chanakfoundation.org?subject=${encodeURIComponent(a.pastorAsk+' · Tarragona')}`;
    const hero=`<section class="dn-hero"><div class="wrap"><div class="dn-center"><p class="dn-eyebrow">${escape(a.eyebrow)}</p><h1>${escape(a.headline)}</h1>${p(a.lead)}${actions(link(payment.tarragona,a.give,'button'),link('#pastores',a.pastorCta,'button secondary'))}</div>${pic('tarragona-grupo.jpg',1560,444,a.group,a.group,' dn-wide')}${dnFacts(a.facts)}</div></section>`;
    const budget=dnSection(a.budget,`<dl class="dn-rows">${rows.tarragona.map((n,i)=>`<div><dt>${escape(t.taBudget[i])}</dt><dd>${usd(n)}</dd></div>`).join('')}</dl>${p(t.tarragonaModel)}${actions(scholarshipLink,apply)}${p(t.recipient)}${noticeBlock}`,'budget');
    const pastors=`<section class="dn-band dn-split" id="pastores"><div><h2>${escape(a.pastorTitle)}</h2>${p(a.pastorText)}${link(mail,a.pastorAsk,'button')}</div>${pic('team-church-spain-800.webp',800,523,story.church)}</section>`;
    const calendar=dnSection(a.calendar,`<div class="dn-grid">${a.steps.map(([w,h,x])=>`<div class="dn-step"><strong>${escape(w)}</strong><h3>${escape(h)}</h3>${p(x)}</div>`).join('')}</div>`,'actividades');
    const closing=`<section class="dn-closing"><h2>${escape(a.closing)}</h2>${actions(link(payment.tarragona,a.give,'button'))}</section>`;
    return {hero, body:dnSection(a.twoTitle,dnCards(a.two))+dnSection(d.fl.learning,dnCards(d.model))+budget+pastors+calendar+storySection(story.tarragonaTitle,story.tarragona,'mariela')+indicators+closing+newsletter};
  };
  const fundingBody = () => {
    const f=stateCopy.text[lang];
    const cards=`<div class="dn-grid">${stateCopy.states.map(([id,programName,label])=>`<article class="dn-card" data-state-card="${id}"><h2>${escape(label[lang])}</h2><p><strong>${escape(programName)}</strong></p>${p(f.note)}${id==='florida'?actions(link(payment.florida,homeCopy[lang].fl.give,'button')):placesCopy.places.some(x=>x[0]===id)?actions(placeButton(id)):''}${id==='florida'?link(r.florida,t.titles.florida):''}</article>`).join('')}</div>`;
    const select=`<label>${escape(f.state)}<select name="state_code" required><option value="">${escape(f.choose)}</option>${stateCopy.states.map(([id,,label])=>`<option value="${id}">${escape(label[lang])}</option>`).join('')}</select></label>`;
    const form=interestForm('families','orientacion',f.form,f.formIntro)
      .replace('<label class="check">',select+'<label class="check">')
      .replace(encodeURIComponent(' · Florida Community Pilot'),'').replace(escape(pilot.consent),escape(f.consent));
    return form+cards+`<p data-all-states hidden>${link(r.funding,f.all)}</p>`;
  };
  const h=homeCopy[lang], im=impactCopy[lang];
  const fundCard=(id,c,image)=>`<article class="dn-fund">${image}<div><h3>${escape(c.name)}</h3><p class="dn-goal">${escape(c.goal)}</p>${p(c.text)}<ul>${c.items.map(x=>`<li>${escape(x)}</li>`).join('')}</ul>${actions(link(payment[id],c.give,'button dn-big'))}${link(r[id],c.more)}</div></article>`;
  const funds=()=>`<section class="dn-section" id="donar"><h2>${escape(h.choose)}</h2><div class="dn-funds">${fundCard('florida',h.fl,pic('fl-aula.webp',1600,892,donorCopy[lang].illustrative))}${fundCard('tarragona',h.ta,pic('tarragona-grupo.jpg',1560,444,h.caption,h.caption))}</div>${p(t.recipient)}${noticeBlock}</section>`;
  const faq=()=>`<section class="dn-section" id="faq"><h2>${escape(im.faqTitle)}</h2><div class="dn-faq">${im.faq.map(([q,a])=>`<details><summary>${escape(q)}</summary>${p(a)}</details>`).join('')}</div></section>`;
  const mail=subject=>`mailto:info@chanakfoundation.org?subject=${encodeURIComponent(subject)}`;
  const today=`<section class="dn-section"><h2>${escape(im.todayTitle)}</h2><div class="dn-today">${im.today.map(([a,b])=>`<div><strong>${escape(a)}</strong><span>${escape(b)}</span></div>`).join('')}</div>${p(im.todayNote)}</section>`;
  const verifyUrls=['https://apps.irs.gov/app/eos/','https://search.sunbiz.org/Inquiry/CorporationSearch/ByName','https://csapp.fdacs.gov/CSPublicApp/CheckACharity/CheckACharity.aspx','https://www.guidestar.org/profile/36-5154011'];
  const verify=`<section class="panel"><h2>${escape(im.verifyTitle)}</h2><ul class="indicator-list">${im.verify.map((x,i)=>`<li>${link(verifyUrls[i],x)}</li>`).join('')}</ul>${p(im.docs)}${actions(link(mail('Documents / Documentos'),im.docsCta,'button secondary'))}</section>`;
  const reach=`<section class="panel"><h2>${escape(im.reach)}</h2>${p(im.reachText)}${actions(link(mail('Chanak Foundation'),'info@chanakfoundation.org','button'))}</section>`;
  const giveBand=`<section class="dn-closing"><h2>${escape(h.closing)}</h2>${p(h.closingText)}${actions(link(payment.florida,h.fl.give,'button'),link(payment.tarragona,h.ta.give,'button'))}</section>`;
  const giveSection=giveBand+p(t.recipient)+noticeBlock;
  const pl=placesCopy.text[lang];
  const placeCard=([id,state,label])=>`<article class="dn-card" id="donar-${id}"><h3>${escape(label[lang])}</h3>${p(pl.status[state])}${actions(link(placesCopy.link,`${pl.give} ${label[lang]}`,'button'))}</article>`;
  const places=`<section class="dn-section" id="destinos"><h2>${escape(pl.title)}</h2>${p(pl.intro)}<div class="dn-grid">${placesCopy.places.map(placeCard).join('')}</div></section>`;
  const placeButton=id=>{const [,,label]=placesCopy.places.find(x=>x[0]===id); return link(placesCopy.link,`${pl.give} ${label[lang]}`,'button');};
  const home = () => {
    const hero=`<section class="dn-hero"><div class="wrap"><div class="dn-split"><div><p class="dn-eyebrow">${escape(h.eyebrow)}</p><h1>${escape(h.headline)}</h1>${p(h.lead)}${actions(link('#donar',h.give,'button dn-big'),link(r.florida+'#iglesias',h.host,'button secondary'))}</div>${pic('fl-manos-lego.jpg',550,350,h.photo,h.photo,' dn-cover')}</div><ul class="dn-trust">${h.trust.map(x=>`<li>${escape(x)}</li>`).join('')}</ul></div></section>`;
    const learning=`<section class="dn-section"><h2>${escape(h.learn)}</h2>${dnCards(donorCopy[lang].model)}</section>`;
    const story_=storySection(story.title,story.summary,'mariela',link(r.about,story.nav,'story-link'));
    const other=`<section class="dn-section" id="projects"><h2>${escape(h.other)}</h2><div class="projects">${programCard('panama')}${programCard('youth')}</div></section>`;
    const closing=`<section class="dn-closing"><h2>${escape(h.closing)}</h2>${p(h.closingText)}${actions(link(payment.florida,h.fl.give,'button'),link(payment.tarragona,h.ta.give,'button'))}</section>`;
    const bar=`<a class="dn-bar" href="#donar">${escape(h.give)}</a>`;
    const why=`<section class="dn-section dn-why"><h2>${escape(im.why)}</h2>${p(im.whyText)}</section>`;
    const how=`<section class="dn-section"><h2>${escape(im.how)}</h2><div class="dn-grid">${im.steps.map(([a,b],i)=>`<div class="dn-step"><strong>${i+1}</strong><h3>${escape(a)}</h3>${p(b)}</div>`).join('')}</div></section>`;
    const targets=['#donar',r.florida+'#iglesias',mail('Funder pack / Dossier')];
    const ways=`<section class="dn-section"><h2>${escape(im.ways)}</h2><div class="dn-grid">${im.wayList.map(([a,b,c],i)=>`<article class="dn-card"><h3>${escape(a)}</h3>${p(b)}${actions(link(targets[i],c,i?'button secondary':'button'))}</article>`).join('')}</div></section>`;
    return {hero, body:why+how+funds()+places+learning+indicators+ways+story_+faq()+other+closing+newsletter+bar};
  };
  let body='', donorHero='';
  if (key==='home') {
    ({hero:donorHero, body}=home());
  } else if (kind(key)) {
    ({hero:donorHero, body}=donor());
  } else if (program) {
    body=group(program.heading,p(program.detail))+`<div id="actividades">${steps(key==='youth'?programs.youthPlan:pc.plan,program.plan)}</div>`+group(pc.tracking,p(program.outcomes))
      +group(pc.audiences,p(program.invitation)+emailProgram(key))+newsletter;
  } else {
    const bodies={
      programs:cards+youthSection+steps(pc.purpose,pc.common)+audiences+newsletter+giveSection,
      about:timeline+leaders+faithSection+group(t.legalLabel,legalBlock+p(t.certification))+cards+giveSection,
      mission:faithSection+steps(pc.purpose,pc.common)+cards+giveSection,impact:today+indicators+cards+giveSection,
      transparency:group(t.legalLabel,legalBlock+p(t.recipient)+noticeBlock)+verify+cards+giveBand,
      privacy:`<section class="panel">${t.privacyText.map(p).join('')}${p('info@chanakfoundation.org')}</section>`,
      contact:reach+`<div class="projects">${['florida','tarragona'].map(pr=>`<article class="panel" id="${pr}"><h2>${escape(t.titles[pr])}</h2>${p(t.application)}${link(`mailto:info@chanakfoundation.org?subject=${encodeURIComponent('Application / Postulación — '+t.titles[pr])}`,t.apply,'button secondary')}</article>`).join('')}${programContact('panama')}${programContact('youth')}</div>${audiences}${newsletter}`,
      donate:funds()+places+indicators+faq()+newsletter,
      terms:`<section class="panel">${p(t.recipient)}${p(t.deduction)}${link(r.privacy,t.titles.privacy)}</section>`,
      funding:fundingBody()+p(pl.intro)+p(t.recipient)+noticeBlock+newsletter,
      confirmed:actions(link(r.home,'Chanak Foundation')),
      thanks:`<section class="panel">${p(t.noPayment)}${p(t.recipient)}${noticeBlock}</section>${actions(link(r.home,'Chanak Foundation'))}`,
    };
    body=bodies[key];
  }
  const privateRoute=key==='confirmed'||key==='thanks';
  if(key==='panama') body+=`<section class="panel">${p(pl.intro)}${actions(placeButton('panama'))}${p(t.recipient)}${noticeBlock}</section>`;
  const description=program?.summary??(key==='home'?story.intro:key==='about'?story.summary:kind(key)?t[key]:key==='funding'?stateCopy.text[lang].intro:t.texts[key]);
  const heroPhoto={home:'team',about:'team',programs:'programs',panama:'panama'}[key];
  const heroActions=key==='florida'?projectFacts(key)+actions(link('#familias-esa',pilot.families,'button'),link('#iglesias',pilot.hosts,'button secondary'),link('#actividades',pilot.activities))
    :kind(key)?projectFacts(key)+actions(scholarshipLink,apply)
    :key==='home'?actions(scholarshipLink,apply)
    :key==='programs'?actions(link('#projects',pc.projectsTitle,'button'),link('#youth',programs.trackTitle,'button secondary'))
    :key==='panama'?actions(placeButton('panama'),emailProgram(key)):program?actions(emailProgram(key)):'';
  const navKeys=['about','mission','programs','impact','transparency','contact','donate'];
  const activeNav=program||kind(key)?'programs':key;
  const langLinks=locales.map(code=>`<a href="${routes[code][key]}" lang="${code}" hreflang="${code}"${code===lang?' aria-current="true"':''}>${names[code]}</a>`).join('');
  const nav=navKeys.map(k=>`<a href="${r[k]}"${k===activeNav?` aria-current="${k===key?'page':'true'}"`:''}>${escape(k==='donate'?t.donate:programs.nav[k])}</a>`).join('');
  return `<!doctype html>
<html lang="${lang}">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="${escape(key==='home'?homeCopy[lang].lead:description)}">
  ${privateRoute?'<meta name="robots" content="noindex">':''}
  <title>${escape(key==='home'?homeCopy[lang].title:title)} | Chanak Foundation</title>
  <meta property="og:type" content="website"><meta property="og:site_name" content="Chanak Foundation"><meta property="og:title" content="${escape(key==='home'?homeCopy[lang].title:title)}"><meta property="og:description" content="${escape(key==='home'?homeCopy[lang].lead:description)}"><meta property="og:url" content="${domain}${r[key]}"><meta property="og:image" content="${domain}/assets/og-home.jpg"><meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">${JSON.stringify({'@context':'https://schema.org','@type':'NGO',name:'Chanak Foundation',legalName:'Chanak TrainUp Education, Inc.',url:domain,logo:domain+'/assets/chanak_foundation_logo_transparent.png',email:'info@chanakfoundation.org',taxID:'36-5154011',nonprofitStatus:'https://schema.org/Nonprofit501c3',address:{'@type':'PostalAddress',streetAddress:'7901 4th St N, Ste 300',addressLocality:'St. Petersburg',addressRegion:'FL',postalCode:'33702',addressCountry:'US'}})}</script>
  <link rel="canonical" href="${domain}${r[key]}">
  ${locales.map(l=>`<link rel="alternate" hreflang="${l}" href="${domain}${routes[l][key]}">`).join('\n  ')}
  <link rel="alternate" hreflang="x-default" href="${domain}${routes.en[key]}">
  <link rel="icon" href="/assets/chanak_logo_embedded.svg">
  <link rel="stylesheet" href="/assets/foundation.css?v=11">
  <script src="/assets/foundation.js?v=4" defer></script>
</head>
<body data-page="${key}">
<a class="skip" href="#content">${escape(t.skip)}</a>
<header class="site-header"><div class="wrap header"><a href="${r.home}" aria-label="Chanak Foundation"><img width="184" height="60" src="/assets/chanak_foundation_logo_transparent.png" alt="Chanak Foundation"></a><a class="button header-give" href="${r.donate}">${escape(t.donate)}</a><button type="button" class="menu-toggle" aria-expanded="false" aria-controls="main-nav" hidden>${escape(t.menu)}</button><nav class="main-nav" id="main-nav" aria-label="${escape(t.menu)}">${nav}</nav><nav class="language" aria-label="${escape(t.language)}">${langLinks}</nav></div></header>
<main id="content">${donorHero||`<section class="hero${key==='home'?' hero-opening':kind(key)||program?' hero-project':''}"><div class="wrap${heroPhoto?' hero-split':''}"><div><p class="eyebrow">${escape(program?.status??(key==='home'?pc.opening:'Chanak Foundation'))}</p><h1>${escape(title)}</h1>${p(description)}${heroActions}</div>${heroPhoto?photo(heroPhoto,true):''}</div></section>`}<div class="wrap content">${body}</div></main>
<footer class="site-footer"><div class="wrap footer"><div>${legalBlock}</div><nav aria-label="${escape(t.legalLabel)}">${['about','mission','programs','privacy','transparency','terms','contact'].map(k=>link(r[k],k==='about'?story.nav:t.titles[k])).join('')}<button class="text-button" type="button" data-privacy-open>${escape(t.privacyOptions)}</button></nav></div></footer>
<dialog id="privacy-choices" aria-label="${escape(t.privacyOptions)}"><p>${escape(t.privacyPrompt)}</p><form method="dialog" class="actions"><button class="button secondary" data-choice="declined">${escape(t.decline)}</button><button class="button" data-choice="granted">${escape(t.accept)}</button></form></dialog>
</body></html>`;
}

fs.mkdirSync(path.join(output,'assets'),{recursive:true});
for(const name of ['foundation.css','foundation.js','chanak_logo_embedded.svg','chanak_foundation_logo_transparent.png',...Object.values(photos).map(photo=>photo.name),'fl-aula.webp','fl-manos-lego.jpg','fl-manos-huerto.jpg','fl-mesa-aula.jpg','tarragona-grupo.jpg','og-home.jpg']) fs.copyFileSync(path.join(__dirname,'..','assets',name),path.join(output,'assets',name));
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
