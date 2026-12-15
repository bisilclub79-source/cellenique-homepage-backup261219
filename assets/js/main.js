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

  /* lightbox & product detail modal */
  var lb = document.getElementById('lightbox');
  var lbImg = lb ? lb.querySelector('img') : null;
  function closeLb() { if (!lb) return; lb.classList.remove('is-open'); body.style.overflow = ''; }
  if (lb) lb.addEventListener('click', function (e) { if (e.target !== lbImg) closeLb(); });

  var pm = document.getElementById('pmodal');
  function closePm() { if (!pm) return; pm.classList.remove('is-open'); pm.setAttribute('aria-hidden', 'true'); body.style.overflow = ''; }
  document.querySelectorAll('[data-close-pmodal]').forEach(function (b) { b.addEventListener('click', closePm); });
  if (pm) pm.addEventListener('click', function (e) { if (e.target === pm) closePm(); });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { closeLb(); closePm(); closeOverlay(); }
  });

  /* hero slider */
  var heroTimer = null;
  function initHero() {
    clearTimeout(heroTimer);
    var hero = document.querySelector('.hero');
    if (!hero) return;
    var slides = hero.querySelectorAll('.hero__slide');
    if (!slides.length) return;
    var cur = hero.querySelector('.hero__count b');
    var bar = hero.querySelector('.hero__bar i');
    var idx = 0;
    function go(n) {
      slides[idx].classList.remove('is-active');
      idx = (n + slides.length) % slides.length;
      slides[idx].classList.add('is-active');
      if (cur) cur.textContent = ('0' + (idx + 1)).slice(-2);
      if (bar) { bar.classList.remove('run'); void bar.offsetWidth; bar.classList.add('run'); }
      clearTimeout(heroTimer);
      heroTimer = setTimeout(function () { go(idx + 1); }, 5500);
    }
    var prevBtn = hero.querySelector('[data-prev]');
    var nextBtn = hero.querySelector('[data-next]');
    if (prevBtn) prevBtn.addEventListener('click', function () { go(idx - 1); });
    if (nextBtn) nextBtn.addEventListener('click', function () { go(idx + 1); });
    go(0);
  }
  initHero();

  /* course selector helper */
  function showCourse(i, scroll) {
    document.querySelectorAll('[data-course]').forEach(function (b) {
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

  /* reveal on scroll */
  var revealObserver = null;
  if ('IntersectionObserver' in window) {
    revealObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('is-in'); revealObserver.unobserve(en.target); }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
  }
  function observeReveals(immediateAboveFold) {
    var els = document.querySelectorAll('.reveal:not(.is-in)');
    var vh = window.innerHeight || document.documentElement.clientHeight;
    els.forEach(function (el) {
      if (!revealObserver) {
        el.classList.add('is-in');
        return;
      }
      if (immediateAboveFold) {
        var rect = el.getBoundingClientRect();
        if (rect.top < vh + 40) {
          el.classList.add('is-in');
          return;
        }
      }
      revealObserver.observe(el);
    });
  }
  observeReveals(false);

  /* center current sub-menu tab horizontally */
  function centerCurrentSubTab(prevLeft, smooth) {
    var curTab = document.querySelector('.subnav a.is-current');
    if (!curTab) return;
    var sc = curTab.parentElement;
    if (typeof prevLeft === 'number') sc.scrollLeft = prevLeft;
    var targetLeft = Math.max(0, curTab.offsetLeft - (sc.clientWidth - curTab.offsetWidth) / 2);
    if (smooth && sc.scrollTo) {
      sc.scrollTo({ left: targetLeft, behavior: 'smooth' });
    } else {
      sc.scrollLeft = targetLeft;
    }
  }

  /* restore fallback scroll from sessionStorage if full navigation occurred */
  try {
    var savedRaw = sessionStorage.getItem('subnav_scroll');
    if (savedRaw) {
      sessionStorage.removeItem('subnav_scroll');
      var savedObj = JSON.parse(savedRaw);
      if (savedObj && Date.now() - savedObj.ts < 10000) {
        var htmlRoot = document.documentElement;
        var prevBeh = htmlRoot.style.scrollBehavior;
        htmlRoot.style.scrollBehavior = 'auto';
        window.scrollTo(0, savedObj.y || 0);
        htmlRoot.style.scrollBehavior = prevBeh;
        centerCurrentSubTab(savedObj.left, true);
        observeReveals(true);
      } else {
        centerCurrentSubTab(null, false);
      }
    } else {
      centerCurrentSubTab(null, false);
    }
  } catch (_err) {
    centerCurrentSubTab(null, false);
  }

  /* in-place page switching for .subnav tabs (preserves scroll position) */
  var activeFetchCtrl = null;
  var hasSwappedSubnav = false;

  function switchSubnavPage(url, pushHistory, explicitY) {
    var savedY = typeof explicitY === 'number' ? explicitY : window.scrollY;
    var curSubInner = document.querySelector('.subnav__inner');
    var savedSubLeft = curSubInner ? curSubInner.scrollLeft : 0;

    if (activeFetchCtrl) activeFetchCtrl.abort();
    var ctrl = typeof AbortController !== 'undefined' ? new AbortController() : null;
    activeFetchCtrl = ctrl;

    fetch(url, ctrl ? { signal: ctrl.signal, credentials: 'same-origin' } : { credentials: 'same-origin' })
      .then(function (res) {
        if (!res.ok) throw new Error('HTTP ' + res.status);
        return res.text();
      })
      .then(function (htmlText) {
        if (activeFetchCtrl !== ctrl) return;
        activeFetchCtrl = null;

        var doc = new DOMParser().parseFromString(htmlText, 'text/html');
        var newMain = doc.querySelector('main');
        var curMain = document.querySelector('main');
        if (!newMain || !curMain) throw new Error('No main element');

        if (!hasSwappedSubnav) {
          hasSwappedSubnav = true;
          if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
          history.replaceState({ subnavSwap: true, scrollY: savedY }, '', window.location.href);
        } else if (pushHistory) {
          history.replaceState({ subnavSwap: true, scrollY: savedY }, '', window.location.href);
        }

        document.title = doc.title || document.title;
        var newDesc = doc.querySelector('meta[name="description"]');
        var curDesc = document.querySelector('meta[name="description"]');
        if (newDesc && curDesc) curDesc.setAttribute('content', newDesc.getAttribute('content') || '');
        body.className = doc.body.className;

        /* sync top GNB active highlight */
        var newGnbLinks = doc.querySelectorAll('.gnb__item');
        var curGnbLinks = document.querySelectorAll('.gnb__item');
        if (newGnbLinks.length === curGnbLinks.length) {
          curGnbLinks.forEach(function (li, k) {
            li.classList.toggle('is-current', newGnbLinks[k].classList.contains('is-current'));
          });
        }

        /* swap <main> without scroll jump */
        var htmlEl = document.documentElement;
        var prevBehavior = htmlEl.style.scrollBehavior;
        htmlEl.style.scrollBehavior = 'auto';
        curMain.style.minHeight = curMain.offsetHeight + 'px';

        while (curMain.firstChild) curMain.removeChild(curMain.firstChild);
        Array.from(newMain.childNodes).forEach(function (node) {
          curMain.appendChild(document.adoptNode(node));
        });

        curMain.style.minHeight = '';
        var phero = curMain.querySelector('.phero');
        var stickyTopY = phero ? phero.offsetHeight : 0;
        var stepBack = curMain.querySelector('.step-back');
        var contentBottom = stepBack ? stepBack.offsetTop : (curMain.offsetTop + curMain.offsetHeight);
        var maxContentY = Math.max(stickyTopY, contentBottom - Math.round(window.innerHeight * 0.65));
        var targetY = savedY <= stickyTopY ? savedY : Math.min(savedY, maxContentY);

        window.scrollTo(0, targetY);
        htmlEl.style.scrollBehavior = prevBehavior;

        if (pushHistory) {
          history.pushState({ subnavSwap: true, scrollY: targetY }, '', url);
        }

        centerCurrentSubTab(savedSubLeft, true);
        observeReveals(true);
        initHero();
        onScroll();
      })
      .catch(function (err) {
        if (err && err.name === 'AbortError') return;
        try {
          sessionStorage.setItem('subnav_scroll', JSON.stringify({ y: savedY, left: savedSubLeft, ts: Date.now() }));
        } catch (_e) {}
        window.location.href = url;
      });
  }

  window.addEventListener('popstate', function (e) {
    if (!hasSwappedSubnav && !(e.state && e.state.subnavSwap)) return;
    var y = (e.state && typeof e.state.scrollY === 'number') ? e.state.scrollY : window.scrollY;
    switchSubnavPage(window.location.href, false, y);
  });

  /* delegated click handlers for dynamic <main> elements */
  document.addEventListener('click', function (e) {
    var lbTrigger = e.target.closest('[data-lightbox]');
    if (lbTrigger && lb && lbImg) {
      e.preventDefault();
      lbImg.src = lbTrigger.getAttribute('data-lightbox');
      lb.classList.add('is-open');
      body.style.overflow = 'hidden';
      return;
    }

    var pCard = e.target.closest('[data-pmodal-name]');
    if (pCard && pm) {
      pm.querySelector('.pmodal__img img').src = pCard.getAttribute('data-pmodal-img');
      pm.querySelector('.pmodal__img img').alt = pCard.getAttribute('data-pmodal-name');
      pm.querySelector('.pmodal__vol').textContent = pCard.getAttribute('data-pmodal-vol');
      pm.querySelector('.pmodal__name').textContent = pCard.getAttribute('data-pmodal-name');
      pm.querySelector('.pmodal__desc').textContent = pCard.getAttribute('data-pmodal-desc');
      pm.querySelector('.pmodal__price .m').textContent = '회원가 ' + pCard.getAttribute('data-pmodal-m');
      pm.querySelector('.pmodal__price .n').textContent = pCard.getAttribute('data-pmodal-n');
      pm.classList.add('is-open');
      pm.setAttribute('aria-hidden', 'false');
      body.style.overflow = 'hidden';
      return;
    }

    var cBtn = e.target.closest('[data-course]');
    if (cBtn) {
      showCourse(parseInt(cBtn.getAttribute('data-course'), 10), true);
      return;
    }

    var fBtn = e.target.closest('[data-faq-filter]');
    if (fBtn) {
      document.querySelectorAll('[data-faq-filter]').forEach(function (b) { b.classList.remove('is-on'); });
      fBtn.classList.add('is-on');
      var t = fBtn.getAttribute('data-faq-filter');
      document.querySelectorAll('[data-faq-topic]').forEach(function (item) {
        item.classList.toggle('is-hidden', t !== 'all' && item.getAttribute('data-faq-topic') !== t);
      });
      return;
    }

    var accQ = e.target.closest('.acc__q');
    if (accQ) {
      var item = accQ.parentElement;
      var open = item.classList.contains('is-open');
      item.classList.toggle('is-open', !open);
      accQ.setAttribute('aria-expanded', String(!open));
      return;
    }

    var subLink = e.target.closest('.subnav a');
    if (subLink) {
      var rawHref = subLink.getAttribute('href') || '';
      if (rawHref.charAt(0) === '#') {
        document.querySelectorAll('.subnav a[href^="#"]').forEach(function (x) { x.classList.remove('is-current'); });
        subLink.classList.add('is-current');
        return;
      }
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
      if (subLink.target === '_blank' || subLink.hasAttribute('download')) return;
      if (!rawHref || subLink.origin !== window.location.origin) return;

      e.preventDefault();
      if (subLink.classList.contains('is-current')) return;

      document.querySelectorAll('.subnav a').forEach(function (x) { x.classList.remove('is-current'); });
      subLink.classList.add('is-current');
      switchSubnavPage(subLink.href, true);
    }
  });
})();
