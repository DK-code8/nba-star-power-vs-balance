/* Page behaviour: data loading, numbers in the text, glossary pop-ups, guess-first questions,
   scroll-triggered charts, the chapter 5 scrollytelling, the chapter 11 toggle, progress bar and theme. */

(async () => {
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  const get = (obj, path) => path.split('.').reduce((o, k) => (o == null ? o : o[k]), obj);
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- theme (works without data) ---------- */
  try {
    const saved = localStorage.getItem('theme');
    if (saved) document.documentElement.dataset.theme = saved;
  } catch (e) { /* storage unavailable: follow the system theme */ }
  $('#theme-toggle').addEventListener('click', () => {
    const dark = document.documentElement.dataset.theme
      ? document.documentElement.dataset.theme === 'dark'
      : window.matchMedia('(prefers-color-scheme: dark)').matches;
    const next = dark ? 'light' : 'dark';
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem('theme', next); } catch (e) { /* ignore */ }
  });

  /* ---------- flip cards ---------- */
  $$('.card').forEach(card => card.addEventListener('click', () => card.classList.toggle('flipped')));

  /* ---------- basketball sketches in the margins ---------- */
  $$('.kicker').forEach(k => k.insertAdjacentHTML('afterbegin',
    '<svg class="kicker-ball" viewBox="0 0 100 100" aria-hidden="true"><use href="#sym-ball"/></svg>'));

  const SKETCHES = [
    ['sym-hoop', 170, 180], ['sym-dribble', 140, 200], ['sym-court', 200, 190],
    ['sym-shoot', 140, 220], ['sym-play', 180, 150], ['sym-ball', 100, 100],
  ];
  const TILTS = [-7, 5, -3, 8, -5, 3];
  const placeSketches = () => {
    const layer = $('#doodles');
    const docH = document.documentElement.scrollHeight;
    layer.style.height = `${docH}px`;
    layer.innerHTML = '';
    const vw = document.documentElement.clientWidth;
    const gutter = (vw - 760) / 2;
    const maxW = Math.min(180, gutter - 56);
    if (vw < 1100 || maxW < 100) return;
    // keep clear of the wide chapter (its chart fills the margins)
    const blocked = $$('.chapter.wide').map(el => {
      const top = el.getBoundingClientRect().top + window.scrollY;
      return [top - 80, top + el.offsetHeight + 80];
    });
    const start = $('.hero').offsetHeight + 180;
    let n = 0;
    for (let y = start; y < docH - 320; y += 480) {
      const [id, w, h] = SKETCHES[n % SKETCHES.length];
      const width = id === 'sym-ball' ? maxW * 0.55 : maxW;
      const height = (width * h) / w;
      if (blocked.some(([a, b]) => y + height > a && y < b)) continue;
      const side = n % 2 === 0 ? 'left' : 'right';
      const offset = (gutter - width) / 2 + (n % 3 === 0 ? -12 : 10);
      layer.insertAdjacentHTML('beforeend',
        `<svg class="doodle" viewBox="0 0 ${w} ${h}" width="${width}" height="${height}" ` +
        `style="top:${y}px;${side}:${Math.max(16, offset)}px;transform:rotate(${TILTS[n % TILTS.length]}deg)">` +
        `<use href="#${id}"/></svg>`);
      n += 1;
    }
  };
  let sketchTimer;
  new ResizeObserver(() => { clearTimeout(sketchTimer); sketchTimer = setTimeout(placeSketches, 120); }).observe(document.body);
  placeSketches();

  /* ---------- reveal on scroll ---------- */
  const revealer = new IntersectionObserver(entries => entries.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in-view'); revealer.unobserve(e.target); }
  }), { threshold: 0.15 });
  $$('.reveal').forEach(el => revealer.observe(el));

  /* ---------- progress bar and "now reading" ---------- */
  const chapters = $$('.chapter');
  const onScroll = () => {
    const doc = document.documentElement;
    $('#progress').style.width = `${(doc.scrollTop / (doc.scrollHeight - doc.clientHeight)) * 100}%`;
    const current = chapters.filter(c => c.getBoundingClientRect().top < window.innerHeight * 0.4).pop();
    $('#now-reading').textContent = current ? current.dataset.title : '';
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---------- data ---------- */
  let site, glossary;
  try {
    [site, glossary] = await Promise.all([fetch('data/site.json').then(r => r.json()), fetch('data/glossary.json').then(r => r.json())]);
  } catch (err) {
    console.error('Could not load site data', err);
    return;
  }

  /* ---------- numbers in the text ---------- */
  const formats = {
    pct: v => `${Math.round(v * 100)}%`,
    num0: v => `${Math.round(v)}`,
    abs1: v => Math.abs(v).toFixed(1),
  };
  $$('[data-fill]').forEach(el => {
    const v = get(site, el.dataset.fill);
    if (v != null) el.textContent = (formats[el.dataset.format] || String)(v);
  });
  const winOut = site.absences.win_rate_played + site.absences.overall.win_prob;
  $('#ch11-win-out').textContent = formats.pct(winOut);
  $('#built-note').textContent = `Data last updated ${site.built}.`;

  // Chapter 13 note, written from the data so it stays true when the odds are rebuilt
  const odds = site.title_odds.teams;
  const span = t => [t.odds, t.no_star, t.no_superteams];
  const steady = [...odds].sort((a, b) => Math.min(...span(b)) - Math.min(...span(a)))[0];
  const swing = odds.slice(0, 5).filter(t => t !== steady).sort((a, b) => (Math.max(...span(b)) - Math.min(...span(b))) - (Math.max(...span(a)) - Math.min(...span(a))))[0];
  const lo = t => Math.round(Math.min(...span(t)) * 100), hi = t => Math.round(Math.max(...span(t)) * 100);
  $('#ch13-note').innerHTML = `The <strong>${Charts.esc(steady.team)}</strong> are the steadiest favourite, at ${lo(steady)}–${hi(steady)}% in every version of the model. ` +
    `The <strong>${Charts.esc(swing.team)}</strong> could be anywhere between ${lo(swing)}% and ${hi(swing)}%, depending on how much their scoring star counts` +
    (swing.top_scorer ? ` (${Charts.esc(swing.top_scorer)}, ${swing.top_scorer_ppg} points per game)` : '') +
    '. These odds will change as the season goes on.';

  /* ---------- glossary pop-ups ---------- */
  const terms = Object.fromEntries(glossary.map(t => [t.key, t]));
  let popover = null;
  const closePopover = () => { if (popover) { popover.remove(); popover = null; } };
  $$('.term').forEach(btn => {
    const t = terms[btn.dataset.term];
    if (!t) { console.warn('Missing glossary term', btn.dataset.term); return; }
    btn.setAttribute('aria-haspopup', 'dialog');
    btn.addEventListener('click', e => {
      e.stopPropagation();
      const same = popover && popover.dataset.term === t.key;
      closePopover();
      if (same) return;
      popover = document.createElement('div');
      popover.className = 'popover';
      popover.dataset.term = t.key;
      popover.setAttribute('role', 'dialog');
      popover.innerHTML = `<strong>${Charts.esc(t.term)}</strong>${Charts.esc(t.definition).replace(/\*(.+?)\*/g, '<em>$1</em>')}`;
      document.body.appendChild(popover);
      const r = btn.getBoundingClientRect();
      const w = popover.offsetWidth;
      const left = Math.min(Math.max(8, r.left + window.scrollX), window.scrollX + document.documentElement.clientWidth - w - 8);
      popover.style.left = `${left}px`;
      popover.style.top = `${r.bottom + window.scrollY + 8}px`;
    });
  });
  document.addEventListener('click', e => { if (popover && !popover.contains(e.target)) closePopover(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closePopover(); });

  /* ---------- charts: drawn when they first come into view, redrawn on resize ---------- */
  let ch11Out = false;
  const renderers = {
    'ch1-chart': (el, a) => Charts.ch1(el, site, a),
    'ch4-grid': (el, a) => Charts.ch4(el, site, a),
    'ch6-wins': (el, a) => Charts.ch6Wins(el, site, a),
    'ch6-balance': (el, a) => Charts.ch6Balance(el, site, a),
    'ch7-regular': () => Charts.ch7($('#ch7-regular'), $('#ch7-playoffs'), site),
    'ch8-timeline': (el, a) => Charts.ch8(el, site, a),
    'ch9-strip': (el, a) => Charts.ch9(el, site, a),
    'ch10-eras': (el, a) => Charts.ch10(el, site, a),
    'ch11-bars': (el, a) => Charts.ch11(el, site, ch11Out, a),
    'ch13-odds': (el, a) => Charts.ch13(el, site, a),
  };
  const drawn = new Set();
  const draw = (id, animate) => {
    const el = document.getElementById(id);
    if (!el || !el.offsetParent) return;
    renderers[id](el, animate && !reduceMotion);
    drawn.add(id);
  };
  const chartWatcher = new IntersectionObserver(entries => entries.forEach(e => {
    if (e.isIntersecting && !drawn.has(e.target.id)) { draw(e.target.id, true); }
  }), { threshold: 0.25 });
  Object.keys(renderers).forEach(id => { const el = document.getElementById(id); if (el) chartWatcher.observe(el); });

  // Chapter 5: the scatter follows the reader's step
  let step = 0;
  const scatter = $('#ch5-scatter');
  const drawScatter = () => Charts.ch5(scatter, site, step);
  const subs = ['Each dot is a team-season', 'Teams with a top-10 scorer light up', 'Only teams with similar talent'];
  const stepWatcher = new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return;
    step = +e.target.dataset.step;
    $$('.scrolly .step').forEach(s => s.classList.toggle('active', s === e.target));
    $('#ch5-sub').textContent = subs[step];
    drawScatter();
  }), { rootMargin: '-45% 0px -45% 0px' });
  $$('.scrolly .step').forEach(s => stepWatcher.observe(s));
  drawScatter();

  // Chapter 11 toggle
  $$('#ch11 .toggle button').forEach(b => b.addEventListener('click', () => {
    ch11Out = b.dataset.star === 'out';
    $$('#ch11 .toggle button').forEach(x => x.classList.toggle('on', x === b));
    draw('ch11-bars', true);
  }));

  // Redraw drawn charts at the new width (no animation)
  let resizeTimer;
  let lastWidth = window.innerWidth;
  window.addEventListener('resize', () => {
    if (window.innerWidth === lastWidth) return; // ignore mobile address-bar height changes
    lastWidth = window.innerWidth;
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => { drawn.forEach(id => draw(id, false)); drawScatter(); }, 150);
  });

  /* ---------- counters ---------- */
  const counterWatcher = new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return;
    counterWatcher.unobserve(e.target);
    $$('[data-count]', e.target).forEach(el => {
      const target = get(site, el.dataset.count);
      if (reduceMotion) { el.textContent = target.toLocaleString('en-US'); return; }
      const start = performance.now(), dur = 1400;
      const tick = now => {
        const p = Math.min(1, (now - start) / dur);
        el.textContent = Math.round(target * (1 - Math.pow(1 - p, 3))).toLocaleString('en-US');
        if (p < 1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    });
  }), { threshold: 0.4 });
  counterWatcher.observe($('#counters'));

  /* ---------- guess first ---------- */
  const replies = {
    ch4: { right: 'Right: three in four.', wrong: 'Not quite: it\'s three in four.' },
    ch6: { right: 'Right: the star team does better.', wrong: 'Most people guess that. The data says the star team does better.' },
    ch8: { right: 'Right: only six.', wrong: 'Only six, and all from the same three franchises.' },
  };
  $$('.guess').forEach(box => {
    const chapter = box.closest('.chapter').id;
    const after = box.parentElement.querySelector('.after-guess');
    const finish = picked => {
      $$('button', box).forEach(b => {
        if (b.dataset.skip !== undefined) { b.remove(); return; }
        b.disabled = true;
        if (b.dataset.value === box.dataset.answer) b.classList.add('right');
        else if (b === picked) b.classList.add('wrong');
      });
      const reply = replies[chapter];
      if (picked && reply) $('.feedback', box).textContent = picked.dataset.value === box.dataset.answer ? reply.right : reply.wrong;
      after.classList.add('shown');
      // charts inside the revealed block draw once they are visible
      $$('.chart', after).forEach(el => { if (renderers[el.id] && !drawn.has(el.id)) { chartWatcher.unobserve(el); chartWatcher.observe(el); } });
    };
    $$('button', box).forEach(b => b.addEventListener('click', () => finish(b.dataset.skip !== undefined ? null : b)));
  });

  /* ---------- explore ---------- */
  const exploreWatcher = new IntersectionObserver(entries => {
    if (entries.some(e => e.isIntersecting)) { exploreWatcher.disconnect(); Explore.init(site); }
  }, { rootMargin: '400px 0px' });
  exploreWatcher.observe($('#ch14'));
})();
