import './style.css';
import { initTerminal } from './terminal.js';

const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

import('./core.js')
  .then((m) => m.initCore(document.getElementById('core'), { reduced }))
  .catch(() => document.getElementById('core')?.remove());

const run = initTerminal(document.getElementById('term-out'), document.getElementById('term-form'));

// sidebar items in the hero window switch the terminal view
const sideBtns = [...document.querySelectorAll('.window__side [data-cmd]')];
sideBtns.forEach((btn) => btn.addEventListener('click', () => run(btn.dataset.cmd, { replace: true })));
// keep the highlight in step with whatever ran, clicked or typed
document.getElementById('term-out')?.addEventListener('term:run', (e) => {
  sideBtns.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.cmd === e.detail)));
});

// engraving-style rays behind the hero title
const rays = document.getElementById('rays');
if (rays) {
  const NS = 'http://www.w3.org/2000/svg';
  rays.setAttribute('viewBox', '0 0 1000 800');
  rays.setAttribute('preserveAspectRatio', 'xMidYMid slice');
  const cx = 500, cy = 430;
  for (let i = 0; i < 140; i++) {
    const a = (i / 140) * Math.PI * 2;
    const r0 = 210 + ((i * 37) % 60);
    const r1 = 520 + ((i * 53) % 260);
    const l = document.createElementNS(NS, 'line');
    l.setAttribute('x1', cx + Math.cos(a) * r0);
    l.setAttribute('y1', cy + Math.sin(a) * r0);
    l.setAttribute('x2', cx + Math.cos(a) * r1);
    l.setAttribute('y2', cy + Math.sin(a) * r1);
    l.setAttribute('stroke', '#F2F2F2');
    l.setAttribute('stroke-width', i % 5 ? '0.8' : '1.6');
    l.setAttribute('opacity', String(0.25 + ((i * 13) % 10) / 20));
    rays.appendChild(l);
  }
}

// nav border after scrolling
const nav = document.getElementById('nav');
const onScroll = () => nav.classList.toggle('is-scrolled', window.scrollY > 24);
window.addEventListener('scroll', onScroll, { passive: true });
onScroll();

// reveal on scroll
const revealables = document.querySelectorAll('.h2, .sec-lead, .feature, .banner, .row, .surface, .faq details, .about__photo, .pitch__text > *, .proof li, .pitch__quote, .contact__inner > *');
revealables.forEach((el) => el.classList.add('reveal'));
const io = new IntersectionObserver((entries) => {
  for (const e of entries) {
    if (!e.isIntersecting) continue;
    const siblings = [...e.target.parentElement.children];
    e.target.style.transitionDelay = `${Math.min(siblings.indexOf(e.target) % 3, 2) * 90}ms`;
    e.target.classList.add('is-in');
    io.unobserve(e.target);
  }
}, { rootMargin: '0px 0px -8% 0px' });
revealables.forEach((el) => io.observe(el));

// lightbox for real project photos
const box = document.getElementById('lightbox');
if (box) {
  const img = box.querySelector('img');
  const cap = box.querySelector('figcaption');
  let list = [];
  let idx = 0;
  const show = (i) => {
    idx = (i + list.length) % list.length;
    img.src = list[idx].dataset.full;
    img.alt = list[idx].dataset.caption;
    cap.textContent = list[idx].dataset.caption;
  };
  document.querySelectorAll('[data-gallery]').forEach((g) => {
    const items = [...g.querySelectorAll('.gallery__item')];
    items.forEach((btn, i) => btn.addEventListener('click', () => { list = items; show(i); box.showModal(); }));
  });
  // RTL: "previous" sits on the right
  box.querySelector('.lightbox__nav--prev').addEventListener('click', () => show(idx - 1));
  box.querySelector('.lightbox__nav--next').addEventListener('click', () => show(idx + 1));
  box.querySelector('.lightbox__close').addEventListener('click', () => box.close());
  box.addEventListener('click', (e) => { if (e.target === box) box.close(); });
  box.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight') show(idx - 1);
    if (e.key === 'ArrowLeft') show(idx + 1);
  });
}
