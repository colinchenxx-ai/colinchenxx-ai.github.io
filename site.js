(() => {
  'use strict';
  const profile = window.PROFILE;
  if (!profile) return;
  const translations = {
    en: {skip:'Skip to content', welcome:'HELLO, STARGAZER', openingOne:'Colin’s', openingTwo:'magical', openingThree:'place', openingCaption:'Engineering, songs, cats, and photos from wherever I wander.', scroll:'SCROLL TO EXPLORE', profile:'PROFILE', personalProfile:'PERSONAL PROFILE', about:'About Me', education:'Education', experience:'Experience', projects:'Projects', contact:'Contact', motto:'Learn · Build · Reflect', portfolio:'EXPERIENCE & SELECTED WORK', personalWebsite:'PERSONAL WEBSITE', hello:'HELLO, WELCOME.', greeting:'I’m', explore:'Explore my experience', getInTouch:'Get in touch', thisSpace:'ABOUT THIS SPACE', spaceNote:'A place for learning, work, and exploration.', backToTop:'Back to top', artCredit:'Painting: Van Gogh, The Starry Night (1889). Public domain.', windowTitle:'Experience & Work', viewProject:'View project ↗', viewDetails:'View details ›', pageTitle:'Personal website', description:'Education, experience, and selected projects.', navigation:'Page navigation', skills:'Skills and interests', readMore:'Read more', opening:'Welcome'},
    zh: {skip:'跳转到正文', welcome:'你好，追星者', openingOne:'Colin 的', openingTwo:'神秘', openingThree:'天地', openingCaption:'工程、猫咪，还有旅途中拍下的照片', scroll:'向下滚动，开始探索', profile:'个人主页', personalProfile:'个人简介', about:'关于我', education:'教育背景', experience:'工作经历', projects:'项目作品', contact:'联系我', motto:'学习 · 实践 · 记录', portfolio:'经历与作品', personalWebsite:'个人网站', hello:'你好，欢迎。', greeting:'我是', explore:'了解我的经历', getInTouch:'与我联系', thisSpace:'关于这个空间', spaceNote:'在这里，记录我的学习、工作与探索。', backToTop:'回到顶部', artCredit:'画作：梵高《星月夜》（1889），公共领域作品。', windowTitle:'经历与作品', viewProject:'查看项目 ↗', viewDetails:'查看详情 ›', pageTitle:'个人主页', description:'教育背景、工作经历与项目作品。', navigation:'页面导航', skills:'技能与兴趣', readMore:'向下阅读', opening:'欢迎'}
  };
  const node = (tag, text, className) => {
    const el = document.createElement(tag);
    if (text != null) el.textContent = text;
    if (className) el.className = className;
    return el;
  };
  const webUrl = value => {
    try { const url = new URL(value); return ['https:', 'http:'].includes(url.protocol) ? url.href : null; }
    catch { return null; }
  };
  const link = (label, href) => {
    const a = node('a', label); a.href = href;
    if (href.startsWith('http')) { a.target = '_blank'; a.rel = 'noopener noreferrer'; }
    return a;
  };
  const navLinks = [...document.querySelectorAll('nav a')];
  function render(language) {
    const lang = language === 'zh' ? 'zh' : 'en';
    const p = profile[lang];
    const t = translations[lang];
    document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en';
    document.querySelectorAll('[data-i18n]').forEach(el => { el.textContent = t[el.dataset.i18n]; });
    document.querySelectorAll('[data-content]').forEach(el => { el.textContent = p[el.dataset.content] || ''; });
    document.querySelectorAll('[data-lang]').forEach(el => el.setAttribute('aria-pressed', String(el.dataset.lang === lang)));
    document.title = (p.name || 'colinchenxx-ai') + ' · ' + t.pageTitle;
    document.querySelector('meta[name="description"]').content = (p.name || 'colinchenxx-ai') + ' — ' + t.description;
    document.querySelector('nav').setAttribute('aria-label', t.navigation);
    document.querySelector('#skills').setAttribute('aria-label', t.skills);
    document.querySelector('#opening').setAttribute('aria-label', t.opening);
    document.querySelector('#skills').replaceChildren(...(p.skills || []).map(skill => node('span', skill)));
    const facts = document.querySelector('#about-facts');
    facts.replaceChildren(...(p.aboutFacts || []).map(f => {
      const row = node('div', null, 'fact');
      row.append(node('dt', f.label));
      if (f.value) row.append(node('dd', f.value));
      return row;
    }));
    facts.hidden = !facts.children.length;
    const aboutPhoto = document.querySelector('#about-photo');
    if (profile.aboutPhoto) {
      const img = aboutPhoto.querySelector('img');
      if (img.getAttribute('src') !== profile.aboutPhoto) img.src = profile.aboutPhoto;
      img.alt = p.aboutPhotoAlt || p.name || '';
      aboutPhoto.hidden = false;
    } else aboutPhoto.hidden = true;
    ['education'].forEach(key => {
      const container = document.querySelector('#' + key + '-list');
      container.replaceChildren();
      (p[key] || []).forEach(item => {
        const article = node('article', null, 'timeline-item');
        article.append(node('p', item.period, 'period'), node('h3', item.title), node('p', item.subtitle, 'subtitle'), node('p', item.description, 'description'));
        // Optional photo row: equal heights, widths follow each photo's ratio, no cropping.
        const photos = (item.photos || []).filter(ph => ph && ph.src);
        if (photos.length) {
          const row = node('div', null, 'photo-row');
          photos.forEach(ph => {
            const fig = node('figure');
            const ratio = Number(ph.ratio) > 0 ? Number(ph.ratio) : 4 / 3;
            fig.style.flex = ratio + ' 1 0';
            const img = node('img'); img.src = ph.src; img.alt = ph.caption || ''; img.loading = 'lazy'; img.decoding = 'async';
            img.style.aspectRatio = String(ratio);
            fig.append(img);
            if (ph.caption) fig.append(node('figcaption', ph.caption));
            row.append(fig);
          });
          article.append(row);
        }
        container.append(article);
      });
      document.querySelector('#' + key).hidden = !container.children.length;
    });
    // Experience: a short card per entry here; the full write-up lives on experience/ (#exp-1, #exp-2 …).
    const experience = document.querySelector('#experience-list');
    experience.replaceChildren(...(p.experience || []).map((item, i) => {
      const href = 'experience/#exp-' + (i + 1);
      const article = node('article', null, 'timeline-item xp-card');
      const text = node('div', null, 'xp-card-text');
      text.append(node('p', item.period, 'period'), node('h3', item.title), node('p', item.subtitle, 'subtitle'));
      const summary = item.summary || String(item.description || '').split('\n')
        .map(line => line.replace(/^\s*(?:[•●▪]|[-*]\s)\s*/, '').trim()).find(Boolean);
      if (summary) text.append(node('p', summary, 'description'));
      const more = link(t.viewDetails, href); more.className = 'more';
      text.append(more);
      article.append(text);
      const photo = (item.photos || []).find(ph => ph && ph.src);
      if (photo) {
        article.classList.add('has-thumb');
        const thumb = node('a', null, 'xp-thumb'); thumb.href = href; thumb.tabIndex = -1; thumb.setAttribute('aria-hidden', 'true');
        const img = node('img'); img.src = photo.src; img.alt = ''; img.loading = 'lazy'; img.decoding = 'async';
        thumb.append(img); article.append(thumb);
      }
      return article;
    }));
    document.querySelector('#experience').hidden = !experience.children.length;
    const projects = document.querySelector('#project-list');
    projects.replaceChildren();
    (p.projects || []).forEach((item, i) => {
      const article = node('article', null, 'project');
      article.append(node('div', String(i + 1).padStart(2, '0'), 'project-number'), node('p', item.category, 'eyebrow'), node('h3', item.title), node('p', item.description, 'description'));
      const url = webUrl(item.url);
      if (url) article.append(link(t.viewProject, url));
      projects.append(article);
    });
    document.querySelector('#projects').hidden = !projects.children.length;
    const contacts = document.querySelector('#contact-links');
    contacts.replaceChildren();
    if (typeof profile.email === 'string' && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(profile.email)) contacts.append(link(profile.email + ' ↗', 'mailto:' + encodeURIComponent(profile.email)));
    const github = webUrl(profile.github);
    if (github) contacts.append(link('GitHub ↗', github));
    navLinks.forEach(a => { a.hidden = Boolean(document.querySelector(a.hash)?.hidden); });
  }
  let language = 'en';
  try { if (localStorage.getItem('profile-language') === 'zh') language = 'zh'; } catch { /* Storage may be disabled. */ }
  render(language);
  document.querySelector('#year').textContent = new Date().getFullYear();
  document.querySelectorAll('[data-lang]').forEach(button => button.addEventListener('click', () => {
    render(button.dataset.lang);
    try { localStorage.setItem('profile-language', button.dataset.lang); } catch { /* Language still works without storage. */ }
  }));
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => { if (entry.isIntersecting) navLinks.forEach(a => {
        if (a.hash === '#' + entry.target.id) a.setAttribute('aria-current', 'location');
        else a.removeAttribute('aria-current');
      }); });
    }, { rootMargin: '-10% 0px -55% 0px', threshold: 0 });
    document.querySelectorAll('main section[id]').forEach(el => observer.observe(el));
  }
  // Top bar: transparent over the opening, frosted glass once the content starts.
  const opening = document.querySelector('#opening');
  const bar = document.querySelector('#nav');
  let scheduled = false;
  function updateBar() {
    scheduled = false;
    bar.classList.toggle('solid', opening.getBoundingClientRect().bottom <= bar.offsetHeight + 4);
  }
  function scheduleBar() { if (!scheduled) { scheduled = true; requestAnimationFrame(updateBar); } }
  addEventListener('scroll', scheduleBar, {passive:true});
  addEventListener('resize', scheduleBar);
  updateBar();
})();
