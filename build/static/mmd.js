/* Shared Mermaid theme + renderer + lightbox for index.html and slides.html. */
(function () {
  const FONT = '"Inter", "Pi CJK", "PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei", system-ui, sans-serif';
  // [fill, stroke, text] per layer. One palette, used by every diagram, chip and chart.
  const PALETTE = {
    light: {
      modes: ['#f6ead4', '#b87d28', '#6e4a12'], coding: ['#f5e2cc', '#c45a2d', '#8f3b18'],
      ext: ['#e3ecec', '#3e6b6d', '#244648'], agent: ['#efe6dc', '#6a4e3d', '#4a382c'],
      ai: ['#e4ece6', '#526e5c', '#2f4a39'], tui: ['#f3e4e6', '#8c4a56', '#5c2c36'],
      infra: ['#ece3d3', '#7d7061', '#5e5347'], err: ['#f6e4e0', '#a33b32', '#7a2a24'],
      term: ['#211c17', '#211c17', '#f4ede1'], dec: ['#fbf8f1', '#cbbca6', '#211c17'],
    },
    dark: {
      modes: ['#2c2418', '#d4a15a', '#f0d7a8'], coding: ['#382419', '#e07b4f', '#f6b89a'],
      ext: ['#1c2a2a', '#7aa3a4', '#c5dcdc'], agent: ['#2a221c', '#c4a48a', '#e4d2c2'],
      ai: ['#1d2e24', '#6ea383', '#c5dccb'], tui: ['#2e1e22', '#d08a96', '#f0c8ce'],
      infra: ['#26201c', '#9a8c7c', '#b8aa99'], err: ['#2e1a18', '#e08a80', '#f0c4be'],
      term: ['#f3ece2', '#f3ece2', '#14110f'], dec: ['#1d1815', '#483d35', '#f3ece2'],
    },
  };
  const VARS = {
    light: {
      background: '#fbf8f1', primaryColor: '#ece3d3', primaryBorderColor: '#cbbca6', primaryTextColor: '#211c17',
      secondaryColor: '#f4ede1', tertiaryColor: '#fbf8f1', mainBkg: '#ece3d3', nodeBorder: '#cbbca6',
      lineColor: '#7d7061', textColor: '#5e5347', titleColor: '#6f6254',
      clusterBkg: '#f4ede1', clusterBorder: '#e0d5c3', edgeLabelBackground: '#fbf8f1',
      actorBkg: '#fbf8f1', actorBorder: '#cbbca6', actorTextColor: '#211c17', actorLineColor: '#e0d5c3',
      signalColor: '#7d7061', signalTextColor: '#211c17', labelBoxBkgColor: '#f4ede1', labelBoxBorderColor: '#cbbca6',
      labelTextColor: '#211c17', loopTextColor: '#5e5347', noteBkgColor: '#f6ead4', noteBorderColor: '#b87d28',
      noteTextColor: '#6e4a12', activationBkgColor: '#f5e2cc', activationBorderColor: '#c45a2d',
      sequenceNumberColor: '#ffffff', classText: '#211c17',
    },
    dark: {
      background: '#14110f', primaryColor: '#26201c', primaryBorderColor: '#483d35', primaryTextColor: '#f3ece2',
      secondaryColor: '#1d1815', tertiaryColor: '#14110f', mainBkg: '#26201c', nodeBorder: '#483d35',
      lineColor: '#9a8c7c', textColor: '#b8aa99', titleColor: '#9a8c7c',
      clusterBkg: '#1d1815', clusterBorder: '#342c26', edgeLabelBackground: '#14110f',
      actorBkg: '#1d1815', actorBorder: '#483d35', actorTextColor: '#f3ece2', actorLineColor: '#342c26',
      signalColor: '#9a8c7c', signalTextColor: '#f3ece2', labelBoxBkgColor: '#1d1815', labelBoxBorderColor: '#483d35',
      labelTextColor: '#f3ece2', loopTextColor: '#b8aa99', noteBkgColor: '#2c2418', noteBorderColor: '#d4a15a',
      noteTextColor: '#f0d7a8', activationBkgColor: '#382419', activationBorderColor: '#e07b4f',
      sequenceNumberColor: '#14110f', classText: '#f3ece2',
    },
  };

  const theme = () => (document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light');
  const hexA = (hex, a) => {
    const n = parseInt(hex.slice(1), 16);
    return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`;
  };

  function themed(src, t) {
    const pal = PALETTE[t];
    const head = (src.match(/^\s*(flowchart|graph|sequenceDiagram|classDiagram)/m) || [])[1];
    if (head === 'flowchart' || head === 'graph') {
      const defs = Object.entries(pal).map(([k, [f, s, c]]) =>
        `  classDef ${k} fill:${f},stroke:${s},color:${c},stroke-width:${k === 'term' || k === 'dec' ? 1.5 : 1.4}px`);
      return src + '\n' + defs.join('\n');
    }
    if (head === 'sequenceDiagram') {
      return src.replace(/^(\s*)box (\w+) (.*)$/gm, (m, sp, k, label) =>
        pal[k] ? `${sp}box ${hexA(pal[k][1], t === 'dark' ? 0.07 : 0.055)} ${label}` : m);
    }
    return src;
  }

  // Class diagrams: Mermaid's classDiagram ignores classDef fills, so colour nodes by their cssClass here.
  function classCss(id, t) {
    return Object.entries(PALETTE[t]).map(([k, [f, s, c]]) =>
      `#${id} g.node.${k} path:first-child,#${id} g.node.${k} rect{fill:${f}!important;stroke:${s}!important}` +
      `#${id} g.node.${k} path{stroke:${s}!important}` +
      `#${id} g.node.${k} .nodeLabel,#${id} g.node.${k} span,#${id} g.node.${k} p{color:${c}!important;fill:${c}!important}`).join('');
  }

  function init() {
    const t = theme();
    mermaid.initialize({
      startOnLoad: false, theme: 'base', securityLevel: 'strict', fontFamily: FONT,
      themeVariables: Object.assign({ fontFamily: FONT, fontSize: window.PI_MMD_FONT_SIZE || '14px' }, VARS[t]),
      flowchart: { curve: 'basis', htmlLabels: true, padding: 14, nodeSpacing: 34, rankSpacing: 46, diagramPadding: 12, useMaxWidth: true },
      sequence: { useMaxWidth: true, mirrorActors: false, width: 128, height: 46, actorMargin: 22, boxMargin: 8, boxTextMargin: 6, messageMargin: 30, noteMargin: 10, actorFontWeight: 600, messageFontSize: 13.5, noteFontSize: 13 },
      class: { useMaxWidth: true, padding: 10 },
    });
  }

  let seq = 0;
  const state = (window.__mmd = window.__mmd || { done: false, errors: [], rendered: 0 });

  async function renderInto(el) {
    const key = el.dataset.mmd;
    const src = (window.PI_DIAGRAMS || {})[key];
    if (!src) { state.errors.push(key + ': missing source'); return; }
    const id = 'mmd-' + key.replace(/\W/g, '') + '-' + (++seq);
    try {
      const { svg } = await mermaid.render(id, themed(src, theme()));
      el.innerHTML = svg;
      const s = el.querySelector('svg');
      if (/^\s*classDiagram/m.test(src)) {
        const st = document.createElementNS('http://www.w3.org/2000/svg', 'style');
        st.textContent = classCss(s.id, theme());
        s.appendChild(st);
      }
      const vb = s.viewBox.baseVal;
      el.dataset.w = Math.round(vb.width); el.dataset.h = Math.round(vb.height);
      el.classList.add('is-rendered');
      state.rendered++;
    } catch (e) {
      state.errors.push(key + ': ' + (e && e.message ? e.message : e));
      el.innerHTML = '<div class="mmd-error">Diagram failed to render: ' + key + '</div>';
      document.getElementById('d' + id)?.remove();
    }
  }

  async function renderAll(root) {
    state.done = false; state.errors = []; state.rendered = 0;
    try { await document.fonts.ready; } catch (e) {}
    init();
    for (const el of (root || document).querySelectorAll('[data-mmd]')) await renderInto(el);
    state.done = true;
    document.dispatchEvent(new CustomEvent('mmd:rendered'));
  }

  /* ---------- Lightbox: wheel / pinch zoom, drag pan, keyboard ---------- */
  let lb, canvas, pct, view = { x: 0, y: 0, k: 1 }, natural = { w: 1, h: 1 };
  function ensureLightbox() {
    if (lb) return;
    lb = document.createElement('div');
    lb.className = 'lb'; lb.hidden = true;
    lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true');
    lb.innerHTML = '<div class="lb-bar"><div class="lb-title"></div><div class="lb-tools">' +
      '<button type="button" data-z="out" aria-label="Zoom out">−</button><span class="lb-pct">100%</span>' +
      '<button type="button" data-z="in" aria-label="Zoom in">+</button><button type="button" data-z="fit">Fit</button>' +
      '<button type="button" data-z="close" aria-label="Close">✕</button></div></div>' +
      '<div class="lb-stage"><div class="lb-canvas"></div></div><div class="lb-hint"></div>';
    document.body.appendChild(lb);
    canvas = lb.querySelector('.lb-canvas'); pct = lb.querySelector('.lb-pct');
    const stage = lb.querySelector('.lb-stage');
    lb.querySelector('.lb-tools').addEventListener('click', (e) => {
      const z = e.target.closest('button')?.dataset.z; if (!z) return;
      if (z === 'close') close(); else if (z === 'fit') fit(); else zoomAt(z === 'in' ? 1.25 : 0.8);
    });
    stage.addEventListener('wheel', (e) => {
      e.preventDefault();
      const r = stage.getBoundingClientRect();
      zoomAt(Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.0018)), e.clientX - r.left, e.clientY - r.top);
    }, { passive: false });
    const pts = new Map(); let last = null, pinch = null;
    stage.addEventListener('pointerdown', (e) => { stage.setPointerCapture(e.pointerId); pts.set(e.pointerId, e); last = e; stage.classList.add('drag'); });
    stage.addEventListener('pointermove', (e) => {
      if (!pts.has(e.pointerId)) return;
      pts.set(e.pointerId, e);
      if (pts.size === 2) {
        const [a, b] = [...pts.values()];
        const d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
        const r = stage.getBoundingClientRect();
        const cx = (a.clientX + b.clientX) / 2 - r.left, cy = (a.clientY + b.clientY) / 2 - r.top;
        if (pinch) zoomAt(d / pinch, cx, cy);
        pinch = d; return;
      }
      if (last) { view.x += e.clientX - last.clientX; view.y += e.clientY - last.clientY; apply(); }
      last = e;
    });
    const up = (e) => { pts.delete(e.pointerId); pinch = null; last = pts.size ? [...pts.values()][0] : null; if (!pts.size) stage.classList.remove('drag'); };
    stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);
    stage.addEventListener('dblclick', (e) => { const r = stage.getBoundingClientRect(); zoomAt(1.6, e.clientX - r.left, e.clientY - r.top); });
    document.addEventListener('keydown', (e) => {
      if (lb.hidden) return;
      if (e.key === 'Escape') { close(); e.stopPropagation(); }
      else if (e.key === '+' || e.key === '=') zoomAt(1.25);
      else if (e.key === '-') zoomAt(0.8);
      else if (e.key === '0') fit();
    }, true);
  }
  function apply() {
    canvas.style.transform = `translate(${view.x}px,${view.y}px) scale(${view.k})`;
    pct.textContent = Math.round(view.k * 100) + '%';
  }
  function zoomAt(f, cx, cy) {
    const st = lb.querySelector('.lb-stage').getBoundingClientRect();
    if (cx === undefined) { cx = st.width / 2; cy = st.height / 2; }
    const k = Math.min(8, Math.max(0.1, view.k * f)); f = k / view.k;
    view.x = cx - (cx - view.x) * f; view.y = cy - (cy - view.y) * f; view.k = k; apply();
  }
  function fit() {
    const st = lb.querySelector('.lb-stage').getBoundingClientRect();
    const k = Math.min((st.width - 48) / natural.w, (st.height - 48) / natural.h, 2.2);
    view = { k, x: (st.width - natural.w * k) / 2, y: (st.height - natural.h * k) / 2 }; apply();
  }
  let lastFocus = null;
  function open(host, title) {
    const svg = host.querySelector('svg'); if (!svg) return;
    ensureLightbox(); lastFocus = document.activeElement;
    const c = svg.cloneNode(true);
    natural = { w: +host.dataset.w || svg.viewBox.baseVal.width, h: +host.dataset.h || svg.viewBox.baseVal.height };
    c.removeAttribute('style'); c.setAttribute('width', natural.w); c.setAttribute('height', natural.h);
    canvas.innerHTML = ''; canvas.appendChild(c);
    canvas.style.width = natural.w + 'px'; canvas.style.height = natural.h + 'px';
    lb.querySelector('.lb-title').textContent = title || '';
    const zh = document.documentElement.dataset.lang !== 'en';
    lb.querySelector('.lb-hint').textContent = zh ? '滚轮 / 双指缩放 · 拖拽平移 · 双击放大 · 0 适配 · Esc 关闭' : 'Scroll / pinch to zoom · drag to pan · double-click to zoom · 0 to fit · Esc to close';
    lb.hidden = false; document.documentElement.classList.add('lb-open');
    requestAnimationFrame(fit);
    lb.querySelector('[data-z="close"]').focus();
  }
  function close() { lb.hidden = true; document.documentElement.classList.remove('lb-open'); canvas.innerHTML = ''; lastFocus?.focus?.(); }

  window.PiMermaid = { renderAll, open, PALETTE, theme };
})();
