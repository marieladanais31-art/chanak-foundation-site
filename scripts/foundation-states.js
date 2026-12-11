'use strict';

// Programas por estado donde Chanak es proveedor aprobado (página education-funding).
const states = [
  ['florida', 'Step Up For Students (FES / PEP)', { en: 'Florida', es: 'Florida', ko: '플로리다', fr: 'Floride' }],
  ['arizona', 'Empowerment Scholarship Account (ESA)', { en: 'Arizona', es: 'Arizona', ko: '애리조나', fr: 'Arizona' }],
  ['alabama', 'CHOOSE Act', { en: 'Alabama', es: 'Alabama', ko: '앨라배마', fr: 'Alabama' }],
  ['utah', 'Utah Fits All Scholarship', { en: 'Utah', es: 'Utah', ko: '유타', fr: 'Utah' }],
  ['wyoming', 'Steamboat Legacy Scholarship', { en: 'Wyoming', es: 'Wyoming', ko: '와이오밍', fr: 'Wyoming' }],
  ['south-carolina', 'Education Scholarship Trust Fund (ESTF)', { en: 'South Carolina', es: 'Carolina del Sur', ko: '사우스캐롤라이나', fr: 'Caroline du Sud' }],
  ['new-hampshire', 'Education Freedom Account (EFA)', { en: 'New Hampshire', es: 'New Hampshire', ko: '뉴햄프셔', fr: 'New Hampshire' }],
];

const text = {
  en: { intro: 'Free guidance for families about state school-choice and ESA programs. Choose your state and tell us how we can help. U.S. ESA funds are not used in Spain.', note: 'Chanak is an approved education provider in this program. The state decides who is eligible, when to apply and which expenses are covered.', form: 'Ask for free guidance', formIntro: 'Leave your name and email and the Foundation will write to you. Please do not include student information.', state: 'Your state', choose: 'Choose a state', all: 'See all states', consent: 'I agree to be contacted by Chanak Foundation about education funding.' },
  es: { intro: 'Orientación gratuita para familias sobre programas estatales de elección escolar y ESA. Elija su estado y cuéntenos cómo ayudarle. En España no se usan fondos ESA de EE. UU.', note: 'Chanak es proveedor educativo aprobado en este programa. El estado decide quién puede participar, cuándo solicitar y qué gastos cubre.', form: 'Pida orientación gratuita', formIntro: 'Deje su nombre y correo y la Fundación le escribirá. Por favor, no incluya datos del estudiante.', state: 'Su estado', choose: 'Elija un estado', all: 'Ver todos los estados', consent: 'Acepto que Chanak Foundation me contacte sobre fondos educativos.' },
  ko: { intro: '주 학교 선택 및 ESA 프로그램에 대한 가정 대상 무료 안내입니다. 거주하는 주를 선택하고 필요한 도움을 알려주세요. 미국 ESA 자금은 스페인에서 사용하지 않습니다.', note: 'Chanak은 이 프로그램의 승인된 교육 제공 기관입니다. 참여 자격, 신청 시기, 지원 항목은 해당 주가 결정합니다.', form: '무료 안내 요청', formIntro: '이름과 이메일을 남기시면 재단에서 연락드립니다. 학생 정보는 적지 마세요.', state: '거주하는 주', choose: '주 선택', all: '모든 주 보기', consent: '교육 장학금에 관해 Chanak Foundation으로부터 연락을 받는 데 동의합니다.' },
  fr: { intro: 'Informations gratuites pour les familles sur les programmes d’État de libre choix scolaire et les ESA. Choisissez votre État et dites-nous comment vous aider. Les fonds ESA américains ne sont pas utilisés en Espagne.', note: 'Chanak est un prestataire éducatif agréé dans ce programme. L’État décide qui est éligible, quand postuler et quelles dépenses sont couvertes.', form: 'Demander des informations gratuites', formIntro: 'Laissez votre nom et votre e-mail et la Fondation vous écrira. N’indiquez pas de données sur l’élève.', state: 'Votre État', choose: 'Choisir un État', all: 'Voir tous les États', consent: 'J’accepte que Chanak Foundation me contacte au sujet des aides éducatives.' },
};

module.exports = { states, text };
