(() => {
  'use strict';
  const profile = window.PROFILE;
  if (!profile) return;
  const translations = {
    en: {skip:'Skip to content', welcome:'HELLO, STARGAZER', openingOne:'Colin’s', openingTwo:'magical', openingThree:'place', openingCaption:'Engineering, songs, cats, and photos from wherever I wander.', scroll:'SCROLL TO EXPLORE', profile:'PROFILE', personalProfile:'PERSONAL PROFILE', about:'About Me', education:'Education', experience:'Experience', projects:'Projects', contact:'Contact', motto:'Learn · Build · Reflect', portfolio:'EXPERIENCE & SELECTED WORK', personalWebsite:'PERSONAL WEBSITE', hello:'HELLO, WELCOME.', greeting:"I'm", explore:'Explore my experience', getInTouch:'Get in touch', thisSpace:'ABOUT THIS SPACE', spaceNote:'A place for learning, work, and exploration.', backToTop:'Back to top', viewProject:'View project ↗', pageTitle:'Personal website', description:'Education, experience, and selected projects.', navigation:'Page navigation', skills:'Skills and interests', readMore:'Read more', opening:'Welcome'},
    zh: {skip:'跳转到正文', welcome:'你好，看星星的人', openingOne:'Colin 的', openingTwo:'神秘', openingThree:'天地', openingCaption:'工程、猫咪，还有旅途中拍下的照片', scroll:'向下滚动，开始探索', profile:'个人主页', personalProfile:'个人简介', about:'关于我', education:'教育背景', experience:'工作经历', projects:'项目作品', contact:'联系我', motto:'学习 · 实践 · 记录', portfolio:'经历与作品', personalWebsite:'个人网站', hello:'你好，欢迎。', greeting:'我是', explore:'了解我的经历', getInTouch:'与我联系', thisSpace:'关于这个空间', spaceNote:'在这里，记录我的学习、工作与探索。', backToTop:'回到顶部', viewProject:'查看项目 ↗', pageTitle:'个人主页', description:'教育背景、工作经历与项目作品。', navigation:'页面导航', skills:'技能与兴趣', readMore:'向下阅读', opening:'欢迎'}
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
    document.querySelector('.hero-note a').setAttribute('aria-label', t.readMore);
    document.querySelector('#skills').replaceChildren(...(p.skills || []).map(skill => node('span', skill)));
    const aboutPhoto = document.querySelector('#about-photo');
    if (profile.aboutPhoto) {
      const img = aboutPhoto.querySelector('img');
      if (img.getAttribute('src') !== profile.aboutPhoto) img.src = profile.aboutPhoto;
      img.alt = p.aboutPhotoAlt || p.name || '';
      aboutPhoto.hidden = false;
    } else aboutPhoto.hidden = true;
    ['education', 'experience'].forEach(key => {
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
    document.querySelectorAll('main > section').forEach(el => observer.observe(el));
  }
  // Native scrolling drives the intro. No wheel/touch interception or scroll lock.
  const opening = document.querySelector('#opening');
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let scheduled = false;
  function updateOpening() {
    scheduled = false;
    const distance = Math.max(1, opening.offsetHeight - window.innerHeight);
    const progress = Math.min(1, Math.max(0, -opening.getBoundingClientRect().top / distance));
    opening.style.setProperty('--intro-progress', reducedMotion.matches ? 0 : progress);
  }
  function scheduleOpening() { if (!scheduled) { scheduled = true; requestAnimationFrame(updateOpening); } }
  addEventListener('scroll', scheduleOpening, {passive:true});
  addEventListener('resize', scheduleOpening);
  reducedMotion.addEventListener('change', scheduleOpening);
  updateOpening();

  // Night-sky opening: twinkling stars and the occasional shooting star.
  // Static when the visitor prefers reduced motion; paused when off screen.
  const canvas = document.querySelector('.starfield');
  if (canvas && canvas.getContext) {
    const ctx = canvas.getContext('2d');
    const tints = ['#ffffff', '#ffffff', '#ffffff', '#dfe8ff', '#cfdcff', '#fff1d6'];
    let stars = [], w = 0, h = 0, raf = 0, running = false, onScreen = true;
    let meteor = null, nextMeteor = 2500;
    const still = () => reducedMotion.matches;
    function seed() {
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      const box = canvas.getBoundingClientRect();
      w = box.width; h = box.height;
      canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const count = Math.min(650, Math.round(w * h / 2300));
      stars = Array.from({length: count}, () => {
        const bright = Math.random() < 0.07;
        return {
          x: Math.random() * w, y: Math.random() * h,
          r: bright ? 1.2 + Math.random() * 1.1 : 0.3 + Math.random() * 0.9,
          a: bright ? 0.9 : 0.25 + Math.random() * 0.6,
          speed: 0.4 + Math.random() * 1.6, phase: Math.random() * Math.PI * 2,
          tint: tints[Math.floor(Math.random() * tints.length)], bright
        };
      });
    }
    function drawMeteor(t) {
      if (!meteor && t > nextMeteor) {
        meteor = {x: w * (0.35 + Math.random() * 0.6), y: h * Math.random() * 0.35, start: t,
                  life: 900 + Math.random() * 500, len: 110 + Math.random() * 90};
      }
      if (!meteor) return;
      const k = (t - meteor.start) / meteor.life;
      if (k >= 1) { meteor = null; nextMeteor = t + 4000 + Math.random() * 7000; return; }
      const dist = k * 420, ang = Math.PI * 0.82;
      const hx = meteor.x + Math.cos(ang) * dist, hy = meteor.y + Math.sin(ang) * dist;
      const tx = hx - Math.cos(ang) * meteor.len, ty = hy - Math.sin(ang) * meteor.len;
      const g = ctx.createLinearGradient(hx, hy, tx, ty);
      const fade = Math.sin(k * Math.PI);
      g.addColorStop(0, 'rgba(255,255,255,' + (0.9 * fade) + ')');
      g.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.globalAlpha = 1; ctx.strokeStyle = g; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(hx, hy); ctx.lineTo(tx, ty); ctx.stroke();
    }
    function draw(t) {
      ctx.clearRect(0, 0, w, h);
      for (const s of stars) {
        const twinkle = still() ? 1 : 0.6 + 0.4 * Math.sin(t / 1000 * s.speed + s.phase);
        ctx.globalAlpha = s.a * twinkle;
        ctx.fillStyle = s.tint;
        ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2); ctx.fill();
        if (s.bright) {  // soft halo that fades to nothing
          const halo = ctx.createRadialGradient(s.x, s.y, 0, s.x, s.y, s.r * 5);
          halo.addColorStop(0, 'rgba(225,232,255,0.35)');
          halo.addColorStop(1, 'rgba(225,232,255,0)');
          ctx.globalAlpha = twinkle; ctx.fillStyle = halo;
          ctx.beginPath(); ctx.arc(s.x, s.y, s.r * 5, 0, Math.PI * 2); ctx.fill();
        }
      }
      if (!still()) drawMeteor(t);
      ctx.globalAlpha = 1;
    }
    function frame(t) { draw(t); raf = running ? requestAnimationFrame(frame) : 0; }
    function sync() {
      const shouldRun = onScreen && !document.hidden && !still();
      if (shouldRun && !running) { running = true; raf = requestAnimationFrame(frame); }
      else if (!shouldRun) { running = false; cancelAnimationFrame(raf); draw(performance.now()); }
    }
    seed(); draw(0);
    let resizeTimer = 0;
    addEventListener('resize', () => { clearTimeout(resizeTimer); resizeTimer = setTimeout(() => { seed(); draw(performance.now()); }, 150); });
    document.addEventListener('visibilitychange', sync);
    reducedMotion.addEventListener('change', sync);
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(entries => { onScreen = entries[0].isIntersecting; sync(); }).observe(opening);
    }
    sync();
  }
})();
