/* Room visualizer. Each piece has a picture every 30 degrees; scale comes from its real size and where it stands on the floor. */
(() => {
  const D = window.FLROOM, $ = s => document.querySelector(s), EYE = 1.4, HORIZON = .412, STEPS = 12;
  const stage = $('.stage'), bg = $('.stage .bg'), controls = $('.controls'), picked = $('.picked'), hint = $('.stage-hint'), size = $('.size input'), sizeOut = $('.size output'), note = $('.room-note'), err = $('.room-error');
  let placed = [], sel = null, own = false, uid = 0;
  const pad = n => String(n).padStart(2, '0');
  const src = p => `${D.base}${p.opt.cut}_${pad(p.a)}.webp`;

  /* ---- room ---- */
  function setRoom(url, mine, btn) {
    const img = new Image();
    img.onload = () => {
      own = mine; bg.src = url; err.hidden = true;
      stage.style.setProperty('--ar', img.naturalWidth / img.naturalHeight);
      document.querySelectorAll('.room-tabs button').forEach(b => b.setAttribute('aria-pressed', b === btn));
      note.textContent = mine ? 'Sizes in your own photo are a close guide. Use the size slider to match something you know, such as a door.' : 'Sizes in this room are true to the product measurements.';
      requestAnimationFrame(drawAll);
    };
    img.onerror = () => { err.hidden = false; err.textContent = "That file could not be opened as a photo. Choose a JPG or PNG, or use one of our rooms."; };
    img.src = url;
  }
  D.rooms.forEach((r, i) => {
    const b = document.createElement('button'); b.type = 'button'; b.innerHTML = `<img src="${r.src}" alt=""><span>${r.name}</span>`;
    b.onclick = () => setRoom(r.src, false, b); $('.room-tabs').append(b); if (!i) setTimeout(() => setRoom(r.src, false, b));
  });
  function takeFile(f) {
    if (!f) return;
    if (!f.type.startsWith('image/')) { err.hidden = false; err.textContent = 'That file is not a photo. Choose a JPG or PNG.'; return; }
    setRoom(URL.createObjectURL(f), true, null);
  }
  document.querySelectorAll('.up').forEach(u => u.addEventListener('change', () => { takeFile(u.files[0]); u.value = ''; }));
  stage.addEventListener('dragover', e => e.preventDefault());
  stage.addEventListener('drop', e => { e.preventDefault(); takeFile(e.dataTransfer.files[0]); });

  /* ---- furniture ---- */
  function scale(p) { const m = D.meta[p.opt.cut]; return Math.max(.04, p.y - HORIZON) * stage.clientHeight / EYE * (p.s / 100) / m.ppm; }
  function draw(p) {
    const m = D.meta[p.opt.cut], k = scale(p), [tx, ty, tw, th] = m.t, st = p.el.firstChild.style;
    p.box = [p.x * stage.clientWidth - m.ax * k, p.y * stage.clientHeight - m.ay * k, m.w * k, m.h * k];
    p.el.style.width = tw * k + 'px'; p.el.style.height = th * k + 'px';
    p.el.style.left = p.box[0] + tx * k + 'px'; p.el.style.top = p.box[1] + ty * k + 'px';
    st.left = -tx * k + 'px'; st.top = -ty * k + 'px'; st.width = p.box[2] + 'px'; st.height = p.box[3] + 'px';
    p.el.style.zIndex = 10 + Math.round(p.y * 1000);
    const want = src(p), im = p.el.firstChild; if (im.getAttribute('src') !== want) im.src = want;
    p.el.classList.toggle('sel', p === sel);
  }
  const drawAll = () => placed.forEach(draw);
  new ResizeObserver(drawAll).observe(stage);

  function add(item, opt) {
    const n = placed.length, p = { id: ++uid, item, opt: opt || item.options[0], x: [.5, .3, .7, .4, .6][n % 5], y: [.8, .88, .88, .76, .76][n % 5], a: 0, s: 100 };
    p.el = document.createElement('div'); p.el.className = 'piece'; p.el.tabIndex = 0; p.el.setAttribute('role', 'group'); p.el.setAttribute('aria-label', item.name + '. Arrow keys move it, R turns it, Delete removes it.');
    const im = document.createElement('img'); im.alt = item.name; im.draggable = false; p.el.append(im);
    const grip = document.createElement('i'); grip.className = 'grip'; grip.title = 'Drag to resize'; p.el.append(grip);
    stage.append(p.el); placed.push(p);
    for (let i = 0; i < STEPS; i++) new Image().src = `${D.base}${p.opt.cut}_${pad(i)}.webp`;
    p.el.addEventListener('pointerdown', e => {
      e.preventDefault(); select(p); p.el.setPointerCapture(e.pointerId);
      const r = stage.getBoundingClientRect(), big = e.target === grip, sx = e.clientX, sy = e.clientY, x0 = p.x, y0 = p.y, s0 = p.s, cx = r.left + p.x * r.width, cy = r.top + p.y * r.height, d0 = Math.hypot(sx - cx, sy - cy) || 1;
      const mv = ev => {
        if (big) p.s = clamp(s0 * Math.hypot(ev.clientX - cx, ev.clientY - cy) / d0, 50, 200);
        else { p.x = clamp(x0 + (ev.clientX - sx) / r.width, .02, .98); p.y = clamp(y0 + (ev.clientY - sy) / r.height, HORIZON + (own ? .2 : .27), 1.02); }
        draw(p); ui();
      };
      const up = () => { p.el.removeEventListener('pointermove', mv); p.el.removeEventListener('pointerup', up); p.el.removeEventListener('pointercancel', up); };
      p.el.addEventListener('pointermove', mv); p.el.addEventListener('pointerup', up); p.el.addEventListener('pointercancel', up);
    });
    p.el.addEventListener('focus', () => select(p));
    p.el.addEventListener('keydown', e => {
      const k = e.key, st = e.shiftKey ? .04 : .01;
      if (k === 'ArrowLeft') p.x -= st; else if (k === 'ArrowRight') p.x += st; else if (k === 'ArrowUp') p.y -= st; else if (k === 'ArrowDown') p.y += st;
      else if (k === 'r' || k === 'R') turn(e.shiftKey ? -1 : 1); else if (k === 'Delete' || k === 'Backspace') return remove(); else return;
      e.preventDefault(); p.x = clamp(p.x, .02, .98); p.y = clamp(p.y, HORIZON + (own ? .2 : .27), 1.02); draw(p);
    });
    select(p); draw(p); $('.room-side').scrollTop = 0; return p;
  }
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  function select(p) { sel = p; drawAll(); ui(); }
  function turn(d) { if (sel) { sel.a = (sel.a + d + STEPS) % STEPS; draw(sel); } }
  function remove() { if (!sel) return; sel.el.remove(); placed = placed.filter(p => p !== sel); select(placed[placed.length - 1] || null); }

  function ui() {
    controls.hidden = !sel; picked.hidden = !sel; hint.hidden = placed.length > 0;
    document.querySelectorAll('.picker button').forEach(b => b.setAttribute('aria-pressed', placed.some(p => p.item.sku === b.dataset.sku)));
    if (!sel) return;
    size.value = sel.s; sizeOut.textContent = Math.round(sel.s) + '%';
    picked.querySelector('h2').textContent = sel.item.name + (sel.opt.label ? ', ' + sel.opt.label.toLowerCase() : '');
    picked.querySelector('.p-price').textContent = sel.item.priceText; picked.querySelector('.p-dims').textContent = sel.item.dims;
    picked.querySelector('.p-link').href = sel.item.url;
    const all = $('[data-do=all]'); all.hidden = placed.length < 2; all.textContent = `Add all ${placed.length} to cart`;
    const dots = $('.sel-dots');
    if (dots.dataset.for !== sel.id + sel.opt.cut) {
      dots.dataset.for = sel.id + sel.opt.cut; dots.innerHTML = '';
      if (sel.item.options.length > 1) sel.item.options.forEach(o => { const b = document.createElement('button'); b.type = 'button'; b.className = 'dot'; b.style.setProperty('--c', o.hex); b.setAttribute('aria-label', o.label); b.title = o.label; b.setAttribute('aria-pressed', o === sel.opt); b.onclick = () => { sel.opt = o; draw(sel); ui(); }; dots.append(b); });
    }
  }
  size.addEventListener('input', () => { if (sel) { sel.s = +size.value; draw(sel); ui(); } });
  document.addEventListener('click', async e => {
    const b = e.target.closest('[data-do]'); if (!b) return; const a = b.dataset.do;
    if (a === 'left') turn(1); if (a === 'right') turn(-1); if (a === 'remove') remove();
    if (a === 'reset' && sel) { sel.s = 100; draw(sel); ui(); }
    if (a === 'add' || a === 'all') {
      const list = a === 'add' ? [sel] : placed; b.disabled = true;
      try { for (const p of list) await flAdd(p.opt.id); flToast(list.length > 1 ? `${list.length} pieces added to your cart.` : `${sel.item.name} added to your cart.`); }
      catch (x) { flToast(x.message || 'Could not reach the store. Try again.', false); }
      b.disabled = false;
    }
    if (a === 'save') save();
  });
  function save() {
    const W = Math.min(bg.naturalWidth, 2400), H = Math.round(W * stage.clientHeight / stage.clientWidth), q = W / stage.clientWidth, c = document.createElement('canvas'), x = c.getContext('2d');
    c.width = W; c.height = H; x.drawImage(bg, 0, 0, W, H);
    [...placed].sort((m, n) => m.y - n.y).forEach(p => x.drawImage(p.el.firstChild, ...p.box.map(v => v * q)));
    c.toBlob(b => { const l = document.createElement('a'); l.href = URL.createObjectURL(b); l.download = 'furnilink-room.jpg'; l.click(); }, 'image/jpeg', .92);
  }

  /* ---- picker ---- */
  D.items.forEach(it => {
    const li = document.createElement('li'), b = document.createElement('button'); b.type = 'button'; b.dataset.sku = it.sku;
    b.innerHTML = `<img src="${it.options[0].img}" alt=""><span><strong>${it.name}</strong>${it.priceText}</span>`;
    b.onclick = () => add(it); li.append(b); $('.picker').append(li);
  });
  const q = new URLSearchParams(location.search), want = D.items.find(i => i.sku === q.get('item'));
  if (want) add(want, want.options.find(o => o.label === q.get('colour')));
  ui();
  if (navigator.maxTouchPoints > 0) document.body.classList.add('touch');
})();