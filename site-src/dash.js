// The dash API the page calls: filters, calcs, draw callbacks and CSV loading.
// Filters live in the URL query, so any view can be linked.
{
  const DEFAULTS = {scene: 'all', tiers: 'tc', room: 'all', format: '', phase: '', pool: 'same', leader: ''};
  const SOURCES = {events: 'data/events.csv', entries: 'data/entries.csv', field: 'data/field.csv'};
  const raw = {};
  const status = {};
  const calcs = {};
  const cache = {};
  const draws = [];
  const listeners = [];
  let params = {...DEFAULTS};

  function readUrl() {
    const q = new URLSearchParams(location.search);
    params = {...DEFAULTS};
    for (const k of Object.keys(DEFAULTS)) if (q.has(k)) params[k] = q.get(k);
  }
  readUrl();

  function query(p) {
    const out = new URLSearchParams();
    for (const [k, v] of Object.entries(p)) if (v && v !== DEFAULTS[k]) out.set(k, v);
    const s = out.toString();
    return s ? '?' + s : location.pathname;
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
    defaults: () => ({...DEFAULTS}),
    // Each change is a history entry, so Back undoes a filter or closes the leader view.
    setParams(p) {
      const onlyLeader = Object.keys(p).every((k) => k === 'leader');
      const head = !onlyLeader && window.scrollY > 40 ? document.querySelector('.op-head') : null;
      let anchor = null, relTop = 0;
      if (head) {
        const headH = head.offsetHeight;
        const secs = [...document.querySelectorAll('.op > section[id], .op > details[id]')];
        for (const s of secs) {
          if (s.getBoundingClientRect().top <= headH + 40) anchor = s;
        }
        if (anchor) relTop = anchor.getBoundingClientRect().top - headH;
      }
      for (const [k, v] of Object.entries(p)) params[k] = v == null ? DEFAULTS[k] ?? '' : v;
      const url = query(params);
      if (url !== location.pathname + location.search) history.pushState(null, '', url);
      redraw();
      if (anchor) {
        const newHeadH = head.offsetHeight;
        document.documentElement.style.setProperty('--head-h', newHeadH + 'px');
        const anchorTop = anchor.getBoundingClientRect().top + window.scrollY;
        const maxOff = Math.max(0, anchor.offsetHeight - (window.innerHeight - newHeadH) * 0.5);
        const targetY = relTop < -24 && -relTop > maxOff
          ? anchorTop - newHeadH - 16
          : anchorTop - newHeadH - relTop;
        window.scrollTo({top: Math.max(0, Math.round(targetY)), behavior: 'instant'});
      }
    },
    link(p) {
      const next = {...params};
      for (const [k, v] of Object.entries(p)) next[k] = v == null ? DEFAULTS[k] ?? '' : v;
      return query(next);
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
    window.addEventListener('popstate', () => { readUrl(); redraw(); });
    let t;
    window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(() => redraw('formatchart'), 150); });
  });
}
