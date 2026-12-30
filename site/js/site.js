{
  // Where inquiries go. The Command Center saves them and emails the owners from Giselle's inbox.
  const LOCAL = /^(localhost|127\.0\.0\.1)$/.test(location.hostname);
  const INQUIRY_ENDPOINT = LOCAL ? 'http://localhost:5055/api/inquiry' : 'https://mar-vista-command-center.onrender.com/api/inquiry';

  const nav = document.getElementById('nav');
  const fl = document.getElementById('float');
  const heroed = !nav.classList.contains('always');
  const onScroll = () => {
    const y = scrollY;
    if (heroed) nav.classList.toggle('solid', y > innerHeight * 0.6);
    if (fl) fl.classList.toggle('on', y > innerHeight * 0.9 && y < document.body.scrollHeight - innerHeight * 1.6);
  };
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  document.getElementById('burger').onclick = () => nav.classList.toggle('open');
  nav.querySelectorAll('ul a').forEach(a => a.addEventListener('click', () => nav.classList.remove('open')));

  // Reveal on scroll
  const revealer = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); revealer.unobserve(e.target); }
  }), { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
  document.querySelectorAll('.rv').forEach(el => {
    const sibs = [...el.parentElement.children].filter(c => c.classList.contains('rv'));
    if (sibs.length > 1) el.style.transitionDelay = (sibs.indexOf(el) % 4) * 90 + 'ms';
    revealer.observe(el);
  });

  // Gallery + lightbox
  const grid = document.getElementById('grid');
  if (grid) {
    const items = [...grid.querySelectorAll('button')];
    const lb = document.getElementById('lb'), lbImg = lb.querySelector('img'), cap = lb.querySelector('.cap');
    let idx = 0;
    const visible = () => items.filter(b => !b.hidden);
    const show = i => {
      const v = visible(); idx = (i + v.length) % v.length;
      const b = v[idx]; lbImg.src = b.dataset.src; lbImg.alt = b.dataset.cap; cap.textContent = b.dataset.cap;
      lb.classList.add('on'); document.body.style.overflow = 'hidden'; lb.querySelector('.x').focus();
    };
    const close = () => { lb.classList.remove('on'); document.body.style.overflow = ''; visible()[idx]?.focus(); };
    items.forEach(b => b.addEventListener('click', () => show(visible().indexOf(b))));
    lb.querySelector('.x').onclick = close;
    lb.querySelector('.pv').onclick = () => show(idx - 1);
    lb.querySelector('.nx').onclick = () => show(idx + 1);
    lb.addEventListener('click', e => { if (e.target === lb) close(); });
    addEventListener('keydown', e => {
      if (!lb.classList.contains('on')) return;
      if (e.key === 'Escape') close();
      if (e.key === 'ArrowLeft') show(idx - 1);
      if (e.key === 'ArrowRight') show(idx + 1);
    });
    document.querySelectorAll('.chips button').forEach(c => c.addEventListener('click', () => {
      document.querySelectorAll('.chips button').forEach(x => x.setAttribute('aria-pressed', x === c));
      items.forEach(b => { b.hidden = c.dataset.f !== 'all' && !b.dataset.tags.includes(c.dataset.f); });
    }));
  }

  // Inquiry form
  const form = document.getElementById('inq');
  if (form) {
    const status = document.getElementById('status');
    const today = new Date(); today.setMinutes(today.getMinutes() - today.getTimezoneOffset());
    const iso = today.toISOString().slice(0, 10);
    form.arrive.min = iso; form.depart.min = iso;
    form.arrive.addEventListener('change', () => { form.depart.min = form.arrive.value || iso; });
    form.addEventListener('submit', async e => {
      e.preventDefault();
      form.querySelectorAll('.err').forEach(x => x.textContent = '');
      const data = Object.fromEntries(new FormData(form));
      data.source_page = location.pathname;
      const btn = form.querySelector('button[type=submit]');
      btn.disabled = true; status.textContent = 'Sending…';
      try {
        const r = await fetch(INQUIRY_ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
        const j = await r.json().catch(() => ({}));
        if (r.ok && j.ok) {
          form.reset(); form.style.display = 'none';
          document.getElementById('done').style.display = 'block';
          status.textContent = '';
        } else if (j.errors) {
          Object.entries(j.errors).forEach(([k, msg]) => { const el = document.getElementById('err-' + k); if (el) el.textContent = msg; });
          status.textContent = 'Please check the highlighted fields.';
        } else {
          status.textContent = j.error || 'Something went wrong. Please try again, or reserve on Airbnb.';
        }
      } catch (err) {
        status.textContent = 'We could not send your inquiry from here. Please try again shortly, or reserve on Airbnb.';
      } finally { btn.disabled = false; }
    });
  }
}
