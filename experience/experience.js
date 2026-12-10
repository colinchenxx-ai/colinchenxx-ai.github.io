/* Experience page: renders window.PROFILE.en/zh.experience from ../content.js.
 * To add or change an entry, edit content.js only; this file never needs to change. */
(() => {
  'use strict';
  const profile = window.PROFILE;
  if (!profile) return;
  const translations = {
    en: {skip:'Skip to content', about:'About Me', education:'Education', experience:'Experience', projects:'Projects', contact:'Contact',
      eyebrow:'INTERNSHIPS & LAB WORK', title:'Experience', lede:'Internships and lab work, in more detail',
      toContent:'Scroll to content', empty:'Nothing here yet', backHome:'Back to homepage', navigation:'Site navigation',
      artCredit:'Painting: Van Gogh, The Starry Night (1889). Public domain.', description:'internships and lab work, in detail.'},
    zh: {skip:'跳转到正文', about:'关于我', education:'教育背景', experience:'工作经历', projects:'项目作品', contact:'联系我',
      eyebrow:'实习与实验室经历', title:'工作经历', lede:'实习与实验室工作的详细记录',
      toContent:'向下阅读', empty:'暂时还没有内容', backHome:'返回主页', navigation:'网站导航',
      artCredit:'画作：梵高《星月夜》（1889），公共领域作品。', description:'实习与实验室工作的详细记录。'}
  };
  const node = (tag, text, className) => {
    const el = document.createElement(tag);
    if (text != null) el.textContent = text;
    if (className) el.className = className;
    return el;
  };
  // Photo paths in content.js are written from the site root ("images/…"); this page is one folder down.
  const asset = src => /^(?:[a-z][a-z0-9+.-]*:|\/)/i.test(src) ? src : '../' + src;

  // "Label: text" → bold label, then the text.
  function addPoint(list, text) {
    const li = node('li');
    const m = text.match(/^([^:：]{1,48})([:：])\s*([\s\S]+)$/);
    if (m) li.append(node('b', m[1] + m[2]), (m[2] === ':' ? ' ' : '') + m[3]);
    else li.textContent = text;
    list.append(li);
  }
  // Lines starting with • become a list; other lines become paragraphs.
  function describe(text) {
    const out = [];
    let list = null;
    String(text || '').split('\n').forEach(raw => {
      const line = raw.trim();
      if (!line) { list = null; return; }
      const bullet = line.match(/^(?:[•●▪]|[-*]\s)\s*([\s\S]+)$/);
      if (bullet) {
        if (!list) { list = node('ul', null, 'xp-points'); out.push(list); }
        addPoint(list, bullet[1]);
      } else { list = null; out.push(node('p', line, 'xp-text')); }
    });
    return out;
  }
  function entry(item, i) {
    const article = node('article', null, 'xp card');
    article.id = 'exp-' + (i + 1);
    const head = node('header', null, 'xp-head');
    if (item.period) head.append(node('p', item.period, 'period'));
    head.append(node('h2', item.title || ''));
    if (item.subtitle) head.append(node('p', item.subtitle, 'subtitle'));
    const tags = (item.tags || []).filter(Boolean);
    if (tags.length) {
      const box = node('div', null, 'tags');
      tags.forEach(tag => box.append(node('span', tag)));
      head.append(box);
    }
    article.append(head);
    const main = node('div', null, 'xp-main');
    main.append(...describe(item.description));
    const photos = (item.photos || []).filter(ph => ph && ph.src);
    if (!main.children.length && !photos.length) return article;
    const body = node('div', null, 'xp-body');
    body.append(main);
    if (photos.length) {
      const col = node('div', null, 'xp-photos');
      photos.forEach(ph => {
        const fig = node('figure');
        const ratio = Number(ph.ratio) > 0 ? Number(ph.ratio) : 4 / 3;
        const a = node('a'); a.href = asset(ph.src); a.target = '_blank'; a.rel = 'noopener';
        const img = node('img'); img.src = asset(ph.src); img.alt = ph.caption || ''; img.loading = 'lazy'; img.decoding = 'async';
        img.style.aspectRatio = String(ratio);
        a.append(img); fig.append(a);
        if (ph.caption) fig.append(node('figcaption', ph.caption));
        col.append(fig);
      });
      body.append(col);
    } else body.classList.add('no-photos');
    article.append(body);
    return article;
  }
  function render(language) {
    const lang = language === 'zh' ? 'zh' : 'en';
    const p = profile[lang] || {};
    const t = translations[lang];
    document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en';
    document.querySelectorAll('[data-i18n]').forEach(el => { el.textContent = t[el.dataset.i18n]; });
    document.querySelectorAll('[data-content]').forEach(el => { el.textContent = p[el.dataset.content] || ''; });
    document.querySelectorAll('[data-lang]').forEach(el => el.setAttribute('aria-pressed', String(el.dataset.lang === lang)));
    document.querySelector('.down').setAttribute('aria-label', t.toContent);
    document.querySelector('nav').setAttribute('aria-label', t.navigation);
    document.title = t.title + ' · ' + (p.name || 'Colin');
    document.querySelector('meta[name="description"]').content = (p.name || 'Colin') + ' — ' + t.description;
    const list = document.querySelector('#xp-list');
    list.replaceChildren(...(p.experience || []).map(entry));
    document.querySelector('#xp-empty').hidden = list.children.length > 0;
  }
  let language = 'en';
  try { if (localStorage.getItem('profile-language') === 'zh') language = 'zh'; } catch { /* Storage may be disabled. */ }
  render(language);
  document.querySelector('#year').textContent = new Date().getFullYear();
  document.querySelectorAll('[data-lang]').forEach(button => button.addEventListener('click', () => {
    render(button.dataset.lang);
    try { localStorage.setItem('profile-language', button.dataset.lang); } catch { /* Language still works without storage. */ }
  }));
  // Links from the homepage point at #exp-1, #exp-2 …, which only exist after rendering.
  if (location.hash) {
    const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (target) requestAnimationFrame(() => target.scrollIntoView());
  }
})();
