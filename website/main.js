(() => {
  const isAm = document.documentElement.lang === 'am';
  const t = (en, am) => (isAm ? am : en);

  /* Old one-page links (e.g. zamanatech.com/#contact) now live on their own pages */
  const moved = { about: '/about', services: '/services', work: '/projects', projects: '/projects', team: '/team', approach: '/approach',
    faq: '/faq', contact: '/contact', branding: '/branding', expertise: '/about#expertise' };
  const target = moved[location.hash.slice(1)];
  if (target && /^\/(am\/?)?(index(\.html)?)?$/.test(location.pathname)) {
    location.replace((isAm ? '/am' : '') + target);
    return;
  }
  document.documentElement.classList.add('js');

  const header = document.querySelector('.site-header');
  const toggle = document.querySelector('.nav-toggle');
  const menu = document.getElementById('nav-links');

  /* Header background on scroll */
  const onScroll = () => header.classList.toggle('is-scrolled', window.scrollY > 12);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  /* Mobile menu */
  const setMenu = (open) => {
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? t('Close menu', 'ማውጫውን ዝጋ') : t('Open menu', 'ማውጫውን ክፈት'));
    menu.classList.toggle('is-open', open);
    header.classList.toggle('menu-open', open);
    document.documentElement.classList.toggle('menu-lock', open);
  };

  /* Swipeable carousels on phones, with dot indicators */
  document.querySelectorAll('[data-carousel]').forEach((track) => {
    const items = [...track.children];
    const dots = document.createElement('div');
    dots.className = 'c-dots';
    dots.setAttribute('aria-hidden', 'true');
    items.forEach((_, i) => {
      const dot = document.createElement('button');
      dot.type = 'button';
      dot.tabIndex = -1;
      dot.addEventListener('click', () => track.scrollTo({ left: items[i].offsetLeft - items[0].offsetLeft, behavior: 'smooth' }));
      dots.appendChild(dot);
    });
    track.after(dots);
    let ticking = false;
    const update = () => {
      ticking = false;
      const step = items.length > 1 ? items[1].offsetLeft - items[0].offsetLeft : 1;
      let idx = Math.round(track.scrollLeft / (step || 1));
      if (track.scrollLeft + track.clientWidth >= track.scrollWidth - 4) idx = items.length - 1;
      [...dots.children].forEach((d, i) => d.classList.toggle('is-active', i === idx));
    };
    track.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    update();
  });

  /* Floating WhatsApp: briefly show its label once, a few seconds after load */
  const waFab = document.querySelector('.wa-fab');
  if (waFab && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    setTimeout(() => {
      waFab.classList.add('show-label');
      setTimeout(() => waFab.classList.remove('show-label'), 5000);
    }, 4000);
  }

  toggle.addEventListener('click', () => setMenu(toggle.getAttribute('aria-expanded') !== 'true'));
  menu.querySelectorAll('a').forEach((a) => a.addEventListener('click', () => setMenu(false)));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') setMenu(false); });
  window.addEventListener('resize', () => { if (window.innerWidth > 900) setMenu(false); });

  /* Contact form (only on the contact page) */
  const form = document.getElementById('contact-form');
  if (form) {
    /* Hide the bottom contact bar while typing in the form */
    form.addEventListener('focusin', () => document.body.classList.add('is-typing'));
    form.addEventListener('focusout', () => document.body.classList.remove('is-typing'));

    /* Contact form — validates, then offers an email draft (open in mail app or copy).
       Replace with a real endpoint (e.g. Formspree, your API) when available. */
    const status = form.querySelector('.form-status');
    const followup = document.getElementById('form-followup');
    const mailLink = document.getElementById('mail-link');
    const copyBtn = document.getElementById('copy-msg');
    let draft = '';
    copyBtn.addEventListener('click', () => {
      const done = () => { copyBtn.textContent = t('Copied', 'ተቀድቷል'); setTimeout(() => (copyBtn.textContent = t('Copy message', 'መልእክቱን ቅዳ')), 2000); };
      try {
        navigator.clipboard.writeText(draft).then(done, () => { form.querySelector('#f-msg').select(); });
      } catch (_) { form.querySelector('#f-msg').select(); }
    });
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      let valid = true;
      form.querySelectorAll('[required]').forEach((input) => {
        const ok = input.type === 'email' ? /^\S+@\S+\.\S+$/.test(input.value.trim()) : input.value.trim() !== '';
        input.closest('.field').classList.toggle('has-error', !ok);
        if (!ok) valid = false;
      });
      if (!valid) {
        status.className = 'form-status is-err';
        status.textContent = t('Please fill in your name, a valid email and a short message.', 'እባክዎ ስምዎን፣ ትክክለኛ ኢሜይልና አጭር መልእክት ያስገቡ።');
        return;
      }
      const d = Object.fromEntries(new FormData(form));
      const subject = `${t('Inquiry', 'ጥያቄ')}: ${d.topic} — ${d.name}`;
      const body = `${d.message}\n\n— ${d.name}${d.company ? `, ${d.company}` : ''}\n${d.email}`;
      draft = `To: zamanatechnologies@gmail.com\nSubject: ${subject}\n\n${body}`;
      mailLink.href = `mailto:zamanatechnologies@gmail.com?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
      followup.hidden = false;
      status.className = 'form-status is-ok';
      status.textContent = t('Your message is ready. Send it from your email app, or copy it to zamanatechnologies@gmail.com.', 'መልእክትዎ ዝግጁ ነው። በኢሜይል መተግበሪያዎ ይላኩት ወይም ገልብጠው ወደ zamanatechnologies@gmail.com ይላኩ።');
    });
    form.querySelectorAll('input, textarea').forEach((el) =>
      el.addEventListener('input', () => el.closest('.field').classList.remove('has-error')));
  }

  /* Keep the visitor on the same section when switching language */
  const langSwitch = document.querySelector('.lang-switch');
  if (langSwitch) langSwitch.addEventListener('click', () => { langSwitch.hash = location.hash; });

  /* Smooth page changes. Modern browsers use the CSS view transition; others get a short fade. */
  const nativeTransitions = 'onpagereveal' in window;
  const calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!nativeTransitions && !calm) {
    document.documentElement.classList.add('page-fade');
    window.addEventListener('pageshow', () => document.documentElement.classList.remove('page-leaving'));
    document.addEventListener('click', (e) => {
      const a = e.target.closest('a[href]');
      if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      if (a.target && a.target !== '_self') return;
      const url = new URL(a.href, location.href);
      if (url.origin !== location.origin || (url.pathname === location.pathname && url.hash)) return;
      if (/\.(png|jpe?g|webp|svg|pdf|xml|txt)$/i.test(url.pathname)) return;
      e.preventDefault();
      document.documentElement.classList.add('page-leaving');
      setTimeout(() => { location.href = url.href; }, 180);
    });
  }

  /* ---------- Premium motion layer ---------- */
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const finePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  /* Scroll progress bar */
  const bar = document.createElement('div');
  bar.className = 'scroll-progress';
  bar.setAttribute('aria-hidden', 'true');
  document.body.appendChild(bar);
  let barTick = false;
  const setBar = () => {
    barTick = false;
    const max = document.documentElement.scrollHeight - innerHeight;
    bar.style.setProperty('--progress', max > 0 ? Math.min(1, scrollY / max).toFixed(4) : 0);
  };
  window.addEventListener('scroll', () => { if (!barTick) { barTick = true; requestAnimationFrame(setBar); } }, { passive: true });
  setBar();

  /* Stats count up when they come into view (e.g. 10+, 8+, 7+) */
  const counters = [...document.querySelectorAll('.hero-strip dd')]
    .map((el) => ({ el, m: el.textContent.trim().match(/^(\d+)(\D*)$/) }))
    .filter((c) => c.m && +c.m[1] < 1000);
  if (counters.length && !reduceMotion && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        io.disconnect();
        const finish = () => counters.forEach((c) => { c.el.textContent = c.m[1] + c.m[2]; });
        const start = performance.now();
        const run = (now) => {
          const p = Math.min(1, (now - start) / 1600);
          const eased = 1 - Math.pow(1 - p, 3);
          counters.forEach((c) => { c.el.textContent = Math.round(+c.m[1] * eased) + c.m[2]; });
          if (p < 1) requestAnimationFrame(run); else finish();
        };
        requestAnimationFrame(run);
        setTimeout(finish, 2500); /* never leave a number half-counted */
      });
    }, { threshold: 0.4 });
    io.observe(counters[0].el);
  }

  if (finePointer && !reduceMotion) {
    /* Hero parallax: logo and grid drift gently with the mouse */
    const hero = document.querySelector('.hero');
    if (hero) {
      hero.addEventListener('pointermove', (e) => {
        const r = hero.getBoundingClientRect();
        hero.style.setProperty('--px', (((e.clientX - r.left) / r.width) - 0.5).toFixed(3));
        hero.style.setProperty('--py', (((e.clientY - r.top) / r.height) - 0.5).toFixed(3));
      });
      hero.addEventListener('pointerleave', () => { hero.style.setProperty('--px', 0); hero.style.setProperty('--py', 0); });
    }

    /* 3D tilt cards with a light that follows the cursor */
    document.querySelectorAll('.service-card, .work-card, .benefit, .offer, .why-item, .member, .quote, .x-list li, .brand-kit-grid li, .faq-item')
      .forEach((card) => {
        if (card.matches('.faq-item')) return; /* keep accordions steady */
        card.classList.add('tilt');
        const glare = document.createElement('span');
        glare.className = 'tilt-glare';
        card.appendChild(glare);
        const strength = card.matches('.work-card, .service-card, .member') ? 6 : 8;
        card.addEventListener('pointermove', (e) => {
          const r = card.getBoundingClientRect();
          const x = (e.clientX - r.left) / r.width;
          const y = (e.clientY - r.top) / r.height;
          card.style.setProperty('--ry', ((x - 0.5) * strength * 2).toFixed(2) + 'deg');
          card.style.setProperty('--rx', ((0.5 - y) * strength * 1.6).toFixed(2) + 'deg');
          card.style.setProperty('--mx', (x * 100).toFixed(1) + '%');
          card.style.setProperty('--my', (y * 100).toFixed(1) + '%');
          card.classList.add('is-tilting');
        });
        card.addEventListener('pointerleave', () => {
          card.classList.remove('is-tilting');
          card.style.setProperty('--rx', '0deg');
          card.style.setProperty('--ry', '0deg');
        });
      });

    /* Magnetic call-to-action buttons */
    document.querySelectorAll('.btn-primary, .btn-warm').forEach((btn) => {
      btn.addEventListener('pointermove', (e) => {
        const r = btn.getBoundingClientRect();
        btn.style.setProperty('--bx', ((e.clientX - r.left - r.width / 2) * 0.18).toFixed(1) + 'px');
        btn.style.setProperty('--by', ((e.clientY - r.top - r.height / 2) * 0.3).toFixed(1) + 'px');
      });
      btn.addEventListener('pointerleave', () => { btn.style.setProperty('--bx', '0px'); btn.style.setProperty('--by', '0px'); });
    });
  }

  /* Back button: return to the previous page on this site, or to the homepage */
  document.querySelectorAll('[data-back]').forEach((btn) => {
    btn.addEventListener('click', (e) => {
      let fromHere = false;
      try { fromHere = document.referrer && new URL(document.referrer).origin === location.origin; } catch (_) {}
      if (fromHere && history.length > 1) { e.preventDefault(); history.back(); }
    });
  });

  /* Back-to-top button with a progress ring (desktop) */
  const toTop = document.createElement('button');
  toTop.type = 'button';
  toTop.className = 'to-top';
  toTop.setAttribute('aria-label', t('Back to top', 'ወደ ላይ ተመለስ'));
  toTop.innerHTML = '<svg class="ring" viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="21"/><circle class="ring-fill" cx="24" cy="24" r="21" pathLength="1"/></svg>'
    + '<svg class="arrow" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 16V4m-5 5 5-5 5 5"/></svg>';
  document.body.appendChild(toTop);
  toTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' }));
  let topTick = false;
  const setTop = () => {
    topTick = false;
    const max = document.documentElement.scrollHeight - innerHeight;
    const p = max > 0 ? Math.min(1, scrollY / max) : 0;
    toTop.style.setProperty('--p', p.toFixed(4));
    toTop.classList.toggle('is-visible', scrollY > innerHeight * 0.8);
  };
  window.addEventListener('scroll', () => { if (!topTick) { topTick = true; requestAnimationFrame(setTop); } }, { passive: true });
  setTop();

  const year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();
})();
