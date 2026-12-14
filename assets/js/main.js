(function () {
  'use strict';
  var body = document.body;

  /* header solid on scroll */
  var header = document.querySelector('.header');
  var topBtn = document.querySelector('.dock__top');
  function onScroll() {
    var y = window.scrollY;
    if (header) header.classList.toggle('is-solid', y > 40);
    if (topBtn) topBtn.classList.toggle('is-show', y > 120);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  if (topBtn) topBtn.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });

  /* overlay (step-by-step category menu) */
  var overlay = document.getElementById('overlay');
  function openOverlay() { if (!overlay) return; overlay.classList.add('is-open'); body.style.overflow = 'hidden'; }
  function closeOverlay() { if (!overlay) return; overlay.classList.remove('is-open'); body.style.overflow = ''; }
  document.querySelectorAll('[data-open-overlay]').forEach(function (b) { b.addEventListener('click', openOverlay); });
  document.querySelectorAll('[data-close-overlay]').forEach(function (b) { b.addEventListener('click', closeOverlay); });
  document.querySelectorAll('[data-omenu-toggle]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var item = btn.closest('.omenu__item');
      var open = item.classList.contains('is-open');
      item.classList.toggle('is-open', !open);
      btn.setAttribute('aria-expanded', String(!open));
    });
  });

  /* lightbox */
  var lb = document.getElementById('lightbox');
  var lbImg = lb ? lb.querySelector('img') : null;
  document.querySelectorAll('[data-lightbox]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      e.preventDefault();
      lbImg.src = el.getAttribute('data-lightbox');
      lb.classList.add('is-open');
      body.style.overflow = 'hidden';
    });
  });
  function closeLb() { if (!lb) return; lb.classList.remove('is-open'); body.style.overflow = ''; }
  if (lb) lb.addEventListener('click', function (e) { if (e.target !== lbImg) closeLb(); });

  /* product detail modal */
  var pm = document.getElementById('pmodal');
  function closePm() { if (!pm) return; pm.classList.remove('is-open'); pm.setAttribute('aria-hidden', 'true'); body.style.overflow = ''; }
  document.querySelectorAll('[data-pmodal-name]').forEach(function (card) {
    card.addEventListener('click', function () {
      if (!pm) return;
      pm.querySelector('.pmodal__img img').src = card.getAttribute('data-pmodal-img');
      pm.querySelector('.pmodal__img img').alt = card.getAttribute('data-pmodal-name');
      pm.querySelector('.pmodal__vol').textContent = card.getAttribute('data-pmodal-vol');
      pm.querySelector('.pmodal__name').textContent = card.getAttribute('data-pmodal-name');
      pm.querySelector('.pmodal__desc').textContent = card.getAttribute('data-pmodal-desc');
      pm.querySelector('.pmodal__price .m').textContent = '회원가 ' + card.getAttribute('data-pmodal-m');
      pm.querySelector('.pmodal__price .n').textContent = card.getAttribute('data-pmodal-n');
      pm.classList.add('is-open');
      pm.setAttribute('aria-hidden', 'false');
      body.style.overflow = 'hidden';
    });
  });
  document.querySelectorAll('[data-close-pmodal]').forEach(function (b) { b.addEventListener('click', closePm); });
  if (pm) pm.addEventListener('click', function (e) { if (e.target === pm) closePm(); });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { closeLb(); closePm(); closeOverlay(); }
  });

  /* hero slider */
  var hero = document.querySelector('.hero');
  if (hero) {
    var slides = hero.querySelectorAll('.hero__slide');
    var cur = hero.querySelector('.hero__count b');
    var bar = hero.querySelector('.hero__bar i');
    var idx = 0, timer;
    function go(n) {
      slides[idx].classList.remove('is-active');
      idx = (n + slides.length) % slides.length;
      slides[idx].classList.add('is-active');
      if (cur) cur.textContent = ('0' + (idx + 1)).slice(-2);
      if (bar) { bar.classList.remove('run'); void bar.offsetWidth; bar.classList.add('run'); }
      clearTimeout(timer);
      timer = setTimeout(function () { go(idx + 1); }, 5500);
    }
    hero.querySelector('[data-prev]').addEventListener('click', function () { go(idx - 1); });
    hero.querySelector('[data-next]').addEventListener('click', function () { go(idx + 1); });
    go(0);
  }

  /* course selector cards & tabs */
  var cBtns = document.querySelectorAll('[data-course]');
  function showCourse(i, scroll) {
    cBtns.forEach(function (b) {
      var on = parseInt(b.getAttribute('data-course'), 10) === i;
      b.classList.toggle('is-on', on);
      b.setAttribute('aria-pressed', String(on));
    });
    document.querySelectorAll('.course').forEach(function (c, k) { c.classList.toggle('is-on', k === i); });
    if (scroll) {
      var el = document.getElementById('courses');
      if (el) {
        var top = el.getBoundingClientRect().top;
        if (top > window.innerHeight * 0.55 || top < 80) {
          window.scrollTo({ top: top + window.scrollY - 150, behavior: 'smooth' });
        }
      }
    }
  }
  cBtns.forEach(function (btn) {
    btn.addEventListener('click', function () { showCourse(parseInt(btn.getAttribute('data-course'), 10), true); });
  });

  /* FAQ topic filters */
  var faqBtns = document.querySelectorAll('[data-faq-filter]');
  faqBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      faqBtns.forEach(function (b) { b.classList.remove('is-on'); });
      btn.classList.add('is-on');
      var t = btn.getAttribute('data-faq-filter');
      document.querySelectorAll('[data-faq-topic]').forEach(function (item) {
        item.classList.toggle('is-hidden', t !== 'all' && item.getAttribute('data-faq-topic') !== t);
      });
    });
  });

  /* accordion */
  document.querySelectorAll('.acc__q').forEach(function (q) {
    q.addEventListener('click', function () {
      var item = q.parentElement;
      var open = item.classList.contains('is-open');
      item.classList.toggle('is-open', !open);
      q.setAttribute('aria-expanded', String(!open));
    });
  });

  /* keep current sub-menu tab visible on narrow screens */
  var curTab = document.querySelector('.subnav a.is-current');
  if (curTab) { var sc = curTab.parentElement; sc.scrollLeft = curTab.offsetLeft - (sc.clientWidth - curTab.offsetWidth) / 2; }

  /* reveal on scroll */
  var els = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    els.forEach(function (el) { io.observe(el); });
  } else {
    els.forEach(function (el) { el.classList.add('is-in'); });
  }
})();
