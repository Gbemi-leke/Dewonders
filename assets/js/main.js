/* ==========================================================
   De-Wonders Tech — Main Site JS
   ========================================================== */

// Scroll-triggered reveal animations
const revealEls = document.querySelectorAll('.reveal, .reveal-stagger, .process-line');
const io = new IntersectionObserver((entries) => {
  entries.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); }
  });
}, { threshold: 0.2 });
revealEls.forEach(el => io.observe(el));

// Animated count-up for stats
const stats = document.querySelectorAll('.stat h3');
const statIo = new IntersectionObserver((entries) => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      const el = e.target;
      const target = parseInt(el.getAttribute('data-count'));
      let cur = 0;
      const step = Math.max(1, Math.round(target / 40));
      const iv = setInterval(() => {
        cur += step;
        if (cur >= target) { cur = target; clearInterval(iv); }
        el.textContent = cur;
      }, 30);
      statIo.unobserve(el);
    }
  });
}, { threshold: 0.5 });
stats.forEach(el => statIo.observe(el));

// Shrink header on scroll
const header = document.getElementById('siteHeader');
if (header) {
  window.addEventListener('scroll', () => {
    header.classList.toggle('shrink', window.scrollY > 40);
  });
}

// Ambient drifting chevron particles in the background
const field = document.getElementById('particles');
if (field) {
  const colors = ['#1B8FE0', '#E8143C', '#0B1B3A'];
  for (let i = 0; i < 18; i++) {
    const p = document.createElement('div');
    p.className = 'particle';
    const size = 14 + Math.random() * 22;
    const color = colors[i % colors.length];
    p.innerHTML = `<svg width="${size}" height="${size * 0.8}" viewBox="0 0 20 16"><path d="M0 0 L8 0 L10 8 L8 16 L0 16 L4 8 Z" fill="${color}"/></svg>`;
    p.style.left = (Math.random() * 100) + 'vw';
    p.style.animationDuration = (14 + Math.random() * 14) + 's';
    p.style.animationDelay = (Math.random() * -20) + 's';
    field.appendChild(p);
  }
}

// Mobile navigation toggle
const navToggle = document.getElementById('navToggle');
const mainNav = document.getElementById('mainNav');
if (navToggle && mainNav) {
  navToggle.addEventListener('click', () => {
    const open = mainNav.classList.toggle('open');
    navToggle.classList.toggle('open', open);
    navToggle.setAttribute('aria-expanded', open);
  });
  mainNav.querySelectorAll('a').forEach(a => a.addEventListener('click', () => {
    mainNav.classList.remove('open'); navToggle.classList.remove('open');
  }));
}
