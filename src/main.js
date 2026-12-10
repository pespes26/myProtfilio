import './style.css';
import { initTerminal } from './terminal.js';

const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

import('./core.js').then((m) => m.initCore(document.getElementById('core'), { reduced })).catch(() => {
  document.documentElement.classList.add('no-webgl');
});
initTerminal(document.getElementById('term-out'), document.getElementById('term-form'));

// top bar background after scrolling
const topbar = document.querySelector('.topbar');
const onScroll = () => topbar.classList.toggle('is-scrolled', window.scrollY > 24);
window.addEventListener('scroll', onScroll, { passive: true });
onScroll();

// reveal sections on scroll
const revealables = document.querySelectorAll('.sec-head, .about__text, .stat, .card, .log__item, .stack__group, .edu, .contact > *');
revealables.forEach((el) => el.classList.add('reveal'));
const io = new IntersectionObserver((entries) => {
  for (const e of entries) {
    if (!e.isIntersecting) continue;
    const siblings = [...e.target.parentElement.children];
    e.target.style.transitionDelay = `${Math.min(siblings.indexOf(e.target), 5) * 60}ms`;
    e.target.classList.add('is-in');
    io.unobserve(e.target);
  }
}, { rootMargin: '0px 0px -8% 0px' });
revealables.forEach((el) => io.observe(el));

// cursor spotlight on cards
document.querySelectorAll('.card').forEach((card) => {
  card.addEventListener('pointermove', (e) => {
    const r = card.getBoundingClientRect();
    card.style.setProperty('--mx', `${e.clientX - r.left}px`);
    card.style.setProperty('--my', `${e.clientY - r.top}px`);
  });
});
