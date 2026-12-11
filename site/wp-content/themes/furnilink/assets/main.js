(function ($) {
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  // Menu
  const mb = document.querySelector('.menu-btn');
  mb && mb.addEventListener('click', () => { const on = document.body.classList.toggle('menu-on'); mb.setAttribute('aria-expanded', on); mb.textContent = on ? 'Close' : 'Menu'; });

  // Message with a cart link after something is added
  const toast = document.querySelector('.toast'); let tt;
  window.flToast = (msg, cart = true) => {
    toast.textContent = msg + ' ';
    if (cart) { const a = document.createElement('a'); a.href = FL.cart; a.textContent = 'View cart'; toast.append(a); }
    toast.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => toast.classList.remove('on'), 5000);
  };
  window.flAdd = async (id, qty = 1) => {
    const r = await fetch(FL.ajax, { method: 'POST', credentials: 'same-origin', body: new URLSearchParams({ product_id: id, quantity: qty }) });
    const d = await r.json();
    if (d.error) throw new Error('This piece could not be added. It may be out of stock.');
    $(document.body).trigger('added_to_cart', [d.fragments, d.cart_hash, $()]);
    return d;
  };
  document.addEventListener('click', async e => {
    const dot = e.target.closest('.card .dot');
    if (dot) {
      const card = dot.closest('.card'), img = card.querySelector('.card-photo');
      $$('.dot', card).forEach(d => d.setAttribute('aria-pressed', d === dot));
      img.removeAttribute('srcset'); img.src = dot.dataset.img;
      card.querySelector('[data-add]').dataset.add = dot.dataset.id;
      const a = card.querySelector('[data-place]'), u = new URL(a.href); u.searchParams.set('colour', dot.getAttribute('aria-label')); a.href = u;
    }
    const b = e.target.closest('[data-add]');
    if (b) {
      b.disabled = true; const label = b.textContent; b.textContent = 'Adding…';
      try { await flAdd(b.dataset.add); flToast(b.dataset.name + ' added to your cart.'); }
      catch (x) { flToast(x.message || 'Could not reach the store. Try again.', false); }
      b.disabled = false; b.textContent = label;
    }
  });

  // Hero: the empty room wipes to the furnished one, then the visitor can drag it
  const cmp = document.querySelector('.compare');
  if (cmp) {
    const r = cmp.querySelector('input'), set = v => cmp.style.setProperty('--p', v + '%');
    let touched = false;
    r.addEventListener('input', () => { touched = true; set(r.value); });
    const rest = 41, still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (still) { r.value = rest; set(rest); }
    else {
      const go = () => { const t0 = performance.now() + 700; (function f(t) { if (touched) return; const k = Math.min(1, Math.max(0, (t - t0) / 1800)), q = 1 - Math.pow(1 - k, 4); r.value = 100 - (100 - rest) * q; set(r.value); if (k < 1) requestAnimationFrame(f); })(t0 - 700); };
      const imgs = $$('img', cmp); Promise.all(imgs.map(i => i.decode ? i.decode().catch(() => {}) : 0)).then(go);
    }
  }

  // Product page: colour swatches drive WooCommerce's own select
  const hex = { Oat: '#d8cbb6', Moss: '#5d6650', Charcoal: '#45464a', Black: '#24211f', Cognac: '#a35f34' };
  $$('.variations select').forEach(sel => {
    const box = document.createElement('div'); box.className = 'dots big'; box.setAttribute('role', 'group'); box.setAttribute('aria-label', 'Colour');
    const sync = () => { $$('.dot', box).forEach(d => d.setAttribute('aria-pressed', d.dataset.v === sel.value)); const n = box.querySelector('[aria-pressed=true]'); name.textContent = n ? n.getAttribute('aria-label') : ''; const a = document.querySelector('.place-card'); if (a && sel.value) { const u = new URL(a.href); u.searchParams.set('colour', sel.value); a.href = u; } };
    const name = document.createElement('span'); name.className = 'dot-name';
    [...sel.options].filter(o => o.value).forEach(o => { const d = document.createElement('button'); d.type = 'button'; d.className = 'dot'; d.dataset.v = o.value; d.style.setProperty('--c', hex[o.text] || '#999'); d.setAttribute('aria-label', o.text); d.addEventListener('click', () => { $(sel).val(o.value).trigger('change'); sync(); }); box.append(d); });
    box.append(name); sel.after(box); sel.classList.add('screen-reader-text'); sel.tabIndex = -1; sync(); $(sel).on('change', sync);
  });

  // Plus and minus on every quantity field; the cart updates itself
  const dress = () => $$('.quantity').forEach(q => {
    const i = q.querySelector('input.qty'); if (!i || i.type === 'hidden' || q.querySelector('.step')) return;
    const mk = (s, l) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'step'; b.textContent = s; b.setAttribute('aria-label', l); b.addEventListener('click', () => { const v = Math.max(+(i.min || 1), (+i.value || 0) + (s === '+' ? 1 : -1)); const mx = +i.max || Infinity; i.value = Math.min(v, mx); $(i).trigger('change'); }); return b; };
    q.prepend(mk('−', 'One fewer')); q.append(mk('+', 'One more'));
  });
  dress(); let ct;
  $(document.body).on('updated_wc_div wc_fragments_loaded', dress);
  $(document).on('change', '.woocommerce-cart-form input.qty', () => { clearTimeout(ct); ct = setTimeout(() => $('[name="update_cart"]').prop('disabled', false).trigger('click'), 500); });
})(jQuery);