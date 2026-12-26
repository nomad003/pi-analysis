(function () {
  const d = document.documentElement;
  const save = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  const zh = () => d.dataset.lang !== 'en';

  function syncButtons() {
    document.querySelectorAll('[data-set-lang]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.setLang === d.dataset.lang)));
    document.querySelectorAll('[data-i18n-title]').forEach((b) => { const [z, e] = b.dataset.i18nTitle.split('|'); b.title = zh() ? z : e; b.setAttribute('aria-label', b.title); });
    document.title = zh() ? document.body.dataset.titleZh : document.body.dataset.titleEn;
    const themeBtn = document.getElementById('theme-btn');
    if (themeBtn) {
      const dark = d.dataset.theme === 'dark';
      themeBtn.setAttribute('aria-pressed', String(dark));
      themeBtn.setAttribute('aria-label', dark ? (zh() ? '切换到浅色' : 'Switch to light') : (zh() ? '切换到深色' : 'Switch to dark'));
    }
  }
  document.querySelectorAll('[data-set-lang]').forEach((b) => b.addEventListener('click', () => {
    d.dataset.lang = b.dataset.setLang; d.lang = b.dataset.setLang === 'en' ? 'en' : 'zh-CN'; save('pi-lang', d.dataset.lang); syncButtons(); fitDiagrams();
  }));
  const themeBtn = document.getElementById('theme-btn');
  if (themeBtn) themeBtn.addEventListener('click', () => {
    d.dataset.theme = d.dataset.theme === 'dark' ? 'light' : 'dark';
    d.style.colorScheme = d.dataset.theme;
    save('theme', d.dataset.theme);
    save('pi-theme', d.dataset.theme);
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', d.dataset.theme === 'dark' ? '#101012' : '#F7F6F3');
    syncButtons();
  });

  /* mobile TOC drawer */
  const tocBtn = document.getElementById('toc-btn');
  if (tocBtn) tocBtn.addEventListener('click', () => document.body.classList.toggle('toc-open'));
  document.addEventListener('click', (e) => {
    if (document.body.classList.contains('toc-open') && !e.target.closest('.toc') && !e.target.closest('#toc-btn')) document.body.classList.remove('toc-open');
  });
  document.querySelectorAll('.toc a').forEach((a) => a.addEventListener('click', () => document.body.classList.remove('toc-open')));

  /* scrollspy + reading progress */
  const links = [...document.querySelectorAll('.toc a[href^="#"]')];
  const targets = links.map((a) => document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
  const bar = document.querySelector('.progress');
  let ticking = false;
  function spy() {
    ticking = false;
    const y = window.scrollY + 120;
    let cur = targets[0];
    if (!cur) return;
    for (const t of targets) if (t.offsetTop <= y) cur = t;
    if (window.innerHeight + window.scrollY >= document.body.scrollHeight - 4) cur = targets[targets.length - 1];
    links.forEach((a) => a.classList.toggle('active', a.getAttribute('href') === '#' + cur.id));
    const h = document.body.scrollHeight - window.innerHeight;
    bar.style.width = (h > 0 ? (window.scrollY / h) * 100 : 0) + '%';
  }
  window.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(spy); } }, { passive: true });
  spy();

  /* diagram sizing: keep text legible on narrow screens, scroll instead of shrinking forever */
  function fitDiagrams() {
    document.querySelectorAll('.diagram-body').forEach((body) => {
      const m = body.querySelector('.dg'); const svg = m && m.querySelector('svg.pd'); if (!svg) return;
      const w = +m.dataset.w, cw = body.clientWidth - parseFloat(getComputedStyle(body).paddingLeft) * 2;
      const minScale = window.innerWidth < 700 ? 0.78 : 0.8;
      svg.style.maxWidth = w + 'px';
      if (w * minScale > cw) { svg.style.width = Math.round(w * minScale) + 'px'; svg.style.maxWidth = 'none'; body.classList.add('scrolls'); }
      else { svg.style.width = '100%'; body.classList.remove('scrolls'); }
    });
  }
  let rt; window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(fitDiagrams, 120); });

  /* click to enlarge */
  document.querySelectorAll('figure.diagram').forEach((fig) => {
    const open = () => PiDG.open(fig.querySelector('.dg'), fig.querySelector(zh() ? '.cap .zh' : '.cap .en')?.textContent || '');
    fig.querySelector('.expand').addEventListener('click', open);
    let moved = false;
    const body = fig.querySelector('.diagram-body');
    body.addEventListener('pointerdown', () => { moved = false; });
    body.addEventListener('scroll', () => { moved = true; }, { passive: true });
    body.addEventListener('click', () => { if (!moved && !window.getSelection().toString()) open(); });
  });

  /* package switcher */
  const sw = document.querySelector('.pkgsw');
  if (sw) {
    document.addEventListener('click', (e) => { if (sw.open && !e.target.closest('.pkgsw')) sw.open = false; });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && sw.open) { sw.open = false; sw.querySelector('summary').focus(); } });
  }
  const vw = document.querySelector('.versw');
  if (vw) {
    document.addEventListener('click', (e) => { if (vw.open && !e.target.closest('.versw')) vw.open = false; });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && vw.open) { vw.open = false; vw.querySelector('summary').focus(); } });
  }
  /* v1 deep links (index.html#loop …) now live on package pages */
  const moved = document.body.dataset.moved ? JSON.parse(document.body.dataset.moved) : null;
  if (moved && location.hash && moved[location.hash.slice(1)]) location.replace(moved[location.hash.slice(1)]);

  syncButtons();
  PiDG.prep(); fitDiagrams();
})();
