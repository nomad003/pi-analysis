/* Runs in <head> before paint: theme + language from ?query, localStorage, then system. */
(function () {
  var q = new URLSearchParams(location.search), d = document.documentElement, ls = {};
  try { ls = window.localStorage || {}; } catch (e) {}
  var stored = ls.theme || ls['pi-theme'];
  var t = q.get('theme') || stored || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  var l = q.get('lang') || ls['pi-lang'] || 'zh';
  if (d.dataset.defaultTheme && q.get('theme') !== 'light' && q.get('theme') !== 'dark' && stored !== 'light' && stored !== 'dark') t = d.dataset.defaultTheme;
  t = t === 'dark' ? 'dark' : 'light';
  d.setAttribute('data-theme', t);
  d.dataset.theme = t;
  d.style.colorScheme = t;
  d.dataset.lang = l === 'en' ? 'en' : 'zh';
  d.lang = d.dataset.lang === 'en' ? 'en' : 'zh-CN';
  var meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute('content', t === 'dark' ? '#101012' : '#F7F6F3');
})();
