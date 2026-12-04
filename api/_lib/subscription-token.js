'use strict';

const crypto = require('node:crypto');

function sign(value, key) {
  return crypto.createHmac('sha256', key).update(`foundation-doi:${value}`).digest('base64url');
}

function issue(key, now = Date.now()) {
  const value = `${Math.floor(now / 1000)}.${crypto.randomBytes(12).toString('base64url')}`;
  return `${value}.${sign(value, key)}`;
}

function verify(token, key, now = Date.now()) {
  if (!key || typeof token !== 'string' || !/^\d{10}\.[\w-]{16}\.[\w-]{43}$/.test(token)) return null;
  const [stamp, nonce, signature] = token.split('.');
  const age = Math.floor(now / 1000) - Number(stamp);
  if (age < 0 || age > 14 * 86400) return null;
  return crypto.timingSafeEqual(Buffer.from(signature), Buffer.from(sign(`${stamp}.${nonce}`, key))) ? nonce : null;
}

module.exports = { issue, verify };
