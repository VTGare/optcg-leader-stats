// The dash API the page calls: filters, calcs, draw callbacks and CSV loading.
// Filters live in the URL query, so any view can be linked.
{
  const DEFAULTS = {scene: 'all', tiers: 'tc', format: '', phase: '', pool: 'same'};
  const SOURCES = {events: 'data/events.csv', entries: 'data/entries.csv'};
  const raw = {};
  const status = {};
  const calcs = {};
  const cache = {};
  const draws = [];
  const listeners = [];
  let params = {...DEFAULTS};

  const q = new URLSearchParams(location.search);
  for (const k of Object.keys(DEFAULTS)) if (q.has(k)) params[k] = q.get(k);

  function syncUrl() {
    const out = new URLSearchParams();
    for (const [k, v] of Object.entries(params)) if (v && v !== DEFAULTS[k]) out.set(k, v);
    const s = out.toString();
    history.replaceState(null, '', s ? '?' + s : location.pathname);
  }

  function redraw(only) {
    for (const k of Object.keys(cache)) delete cache[k];
    for (const [id, f] of draws) {
      if (only && id !== only) continue;
      for (const el of document.querySelectorAll(`[data-draw="${id}"]`)) {
        try {
          if (typeof f === 'function') f(el);
          else { el._dash = el._dash || f.mount(el); f.update(el, el._dash); }
        } catch (err) { console.error(id, err); }
      }
    }
    if (!only) for (const f of listeners) f();
  }

  window.dash = {
    params: () => ({...params}),
    setParams(p) {
      for (const [k, v] of Object.entries(p)) params[k] = v == null ? DEFAULTS[k] ?? '' : v;
      syncUrl();
      redraw();
    },
    calc(id, c) { calcs[id] = c; },
    onData(f) { listeners.push(f); },
    draw(id, f) {
      if (!f) { redraw(id); return; }
      draws.push([id, f]);
    },
    data(id) {
      if (id in SOURCES) return {status: status[id] || 'loading', data: raw[id] || []};
      const c = calcs[id];
      if (!c) return {status: 'error', data: []};
      const st = c.inputs.map((i) => status[i] || 'loading');
      if (st.includes('error')) return {status: 'error', data: []};
      if (st.some((s) => s !== 'ok')) return {status: 'loading', data: []};
      if (!(id in cache)) {
        try { cache[id] = {status: 'ok', data: c.fn(...c.inputs.map((i) => raw[i]))}; }
        catch (err) { console.error(id, err); cache[id] = {status: 'error', data: []}; }
      }
      return cache[id];
    },
  };

  window.addEventListener('load', () => {
    redraw();
    let pending = Object.keys(SOURCES).length;
    for (const [id, url] of Object.entries(SOURCES)) {
      d3.csv(url).then((rows) => { raw[id] = rows; status[id] = 'ok'; })
        .catch((err) => { console.error(url, err); status[id] = 'error'; })
        .finally(() => { if (--pending === 0) redraw(); });
    }
    let t;
    window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(() => redraw('formatchart'), 150); });
  });
}
