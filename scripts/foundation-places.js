'use strict';

// Destinos nuevos: un solo enlace de Stripe donde el donante elige el lugar.
module.exports = {
  link: 'https://buy.stripe.com/5kQ14oaZrdFzfvW2NQ67S0P',
  // [id, estado, nombres por idioma]
  places: [
    ['panama', 'open', { en: 'Panama', es: 'Panamá', ko: '파나마', fr: 'Panama' }],
    ['madrid', 'explore', { en: 'Madrid, Spain', es: 'Madrid', ko: '스페인 마드리드', fr: 'Madrid, Espagne' }],
    ['alicante', 'explore', { en: 'Alicante, Spain', es: 'Alicante', ko: '스페인 알리칸테', fr: 'Alicante, Espagne' }],
    ['india', 'review', { en: 'India', es: 'India', ko: '인도', fr: 'Inde' }],
    ['arizona', 'explore', { en: 'Arizona', es: 'Arizona', ko: '애리조나', fr: 'Arizona' }],
    ['alabama', 'explore', { en: 'Alabama', es: 'Alabama', ko: '앨라배마', fr: 'Alabama' }],
    ['utah', 'explore', { en: 'Utah', es: 'Utah', ko: '유타', fr: 'Utah' }],
    ['wyoming', 'explore', { en: 'Wyoming', es: 'Wyoming', ko: '와이오밍', fr: 'Wyoming' }],
    ['south-carolina', 'explore', { en: 'South Carolina', es: 'Carolina del Sur', ko: '사우스캐롤라이나', fr: 'Caroline du Sud' }],
    ['new-hampshire', 'explore', { en: 'New Hampshire', es: 'New Hampshire', ko: '뉴햄프셔', fr: 'New Hampshire' }],
  ],
  text: {
    en: { title: 'Help us start in a new place', intro: 'These places do not have a published budget or an opening date yet. On the payment page, choose your location. If a project there cannot go ahead, your gift supports another Chanak Microschool.', give: 'Donate to', status: { open: 'In design · seeking partners', explore: 'Looking for a church and families', review: 'Under evaluation' } },
    es: { title: 'Ayúdenos a empezar en un lugar nuevo', intro: 'Estos lugares todavía no tienen presupuesto publicado ni fecha de apertura. En la página de pago, elija su destino. Si el proyecto allí no puede seguir adelante, su donativo apoyará otra Microschool de Chanak.', give: 'Donar a', status: { open: 'En diseño · buscamos aliados', explore: 'Buscamos iglesia y familias', review: 'En evaluación' } },
    ko: { title: '새로운 지역에서 시작하도록 도와주세요', intro: '아래 지역은 아직 공개된 예산이나 개교 일정이 없습니다. 결제 페이지에서 지역을 선택하세요. 해당 지역의 사업이 진행되지 못하면 후원금은 다른 Chanak Microschool에 사용됩니다.', give: '후원하기:', status: { open: '설계 중 · 협력 기관 모집', explore: '교회와 가정을 찾고 있습니다', review: '검토 중' } },
    fr: { title: 'Aidez-nous à démarrer ailleurs', intro: 'Ces lieux n’ont pas encore de budget publié ni de date d’ouverture. Sur la page de paiement, choisissez votre destination. Si le projet ne peut pas avancer, votre don soutiendra une autre Microschool Chanak.', give: 'Donner :', status: { open: 'En conception · partenaires recherchés', explore: 'Nous cherchons une Église et des familles', review: 'À l’étude' } },
  },
};
