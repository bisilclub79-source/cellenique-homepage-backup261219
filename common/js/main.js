(function () {
  'use strict';
  var body = document.body;
  var reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  // Retain Korean originals so language changes keep the active tab and scroll position.
  var language = document.getElementById('language');
  var flags = document.getElementById('flags');
  var originals = new WeakMap();
  var messages = {};
  var locale = 'ko';
  var descMeta = document.querySelector('meta[name="description"]');
  var titles = {
    title: document.title,
    description: descMeta ? descMeta.content : ''
  };

  function translate(value) {
    return value.replace(/^(\s*)([\s\S]*?)(\s*)$/, function (_, before, key, after) {
      return before + (Object.hasOwn(messages, key) ? messages[key] : key) + after;
    });
  }

  function localize(root) {
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    var node;
    while ((node = walker.nextNode())) {
      if (node.parentElement && node.parentElement.closest('script, style, select, .dock__language, [data-preview-only]')) continue;
      if (!originals.has(node) && /[가-힣]/.test(node.data)) originals.set(node, node.data);
      if (originals.has(node)) node.data = translate(originals.get(node));
    }
    root.querySelectorAll('[alt], [title], [aria-label], [data-tip], [data-pmodal-name]').forEach(function (el) {
      if (el === language || el.hasAttribute('data-play') || el.closest('[data-preview-only]')) return;
      Array.from(el.attributes).forEach(function (attr) {
        if (!/^(alt|title|aria-label|data-tip|data-pmodal-.+)$/.test(attr.name)) return;
        if (!originals.has(attr) && /[가-힣]/.test(attr.value)) originals.set(attr, attr.value);
        if (originals.has(attr)) attr.value = translate(originals.get(attr));
      });
    });
    document.title = translate(titles.title);
    var curDesc = document.querySelector('meta[name="description"]');
    if (curDesc) curDesc.content = translate(titles.description);
  }

  async function changeLanguage(code, userInitiated) {
    if (!language || !flags) return;
    if (!['ko', 'en', 'ja', 'zh', 'es'].includes(code)) return;
    language.value = code;
    var next = {};
    try {
      if (code !== 'ko') {
        var response = await fetch('assets/i18n/' + code + '.json');
        if (!response.ok) throw new Error('Missing translation');
        next = await response.json();
      }
    } catch (_error) {
      if (language.value !== code) return;
      language.value = locale;
      console.warn('Translation dictionary could not be loaded for:', code);
      return;
    }
    if (language.value !== code) return;
    messages = next;
    locale = code;
    document.documentElement.lang = code === 'zh' ? 'zh-Hans' : code;
    flags.querySelectorAll('button').forEach(function (option) {
      option.setAttribute('aria-pressed', option.value === code);
      if (option.value === code) {
        language.querySelector('img').src = option.querySelector('img').src;
        language.setAttribute('aria-label', '언어 선택 / Language · ' + option.getAttribute('aria-label'));
      }
    });
    localize(body);
    var play = document.querySelector('[data-play]');
    if (play) play.setAttribute('aria-label', translate(play.closest('.is-paused') ? '슬라이드 재생' : '슬라이드 일시정지'));
    centerCurrentSubTab(null, false);
    try { localStorage.setItem('cellenique-language', code); } catch (_) {}
    if (userInitiated) {
      document.dispatchEvent(new CustomEvent('cellenique:language', { detail: { language: code } }));
    }
  }

  function setFlags(open) {
    if (!language || !flags) return;
    flags.hidden = !open;
    language.setAttribute('aria-expanded', open);
  }

  if (language && flags) {
    var picker = language.closest('.dock__language');
    language.addEventListener('click', function () { setFlags(flags.hidden); });
    flags.addEventListener('click', function (event) {
      var option = event.target.closest('button');
      if (!option) return;
      setFlags(false);
      language.focus({ preventScroll: true });
      changeLanguage(option.value, true);
    });
    document.addEventListener('click', function (event) {
      if (!flags.hidden && picker && !picker.contains(event.target)) setFlags(false);
    });
    document.addEventListener('keydown', function (event) {
      if (!flags.hidden && event.key === 'Escape') {
        setFlags(false);
        language.focus();
      }
    });
    function restoreLanguage() {
      var code = 'ko';
      try { code = localStorage.getItem('cellenique-language') || 'ko'; } catch (_) {}
      if (code !== locale) changeLanguage(code, false);
      else language.value = locale;
    }
    restoreLanguage();
    window.addEventListener('pageshow', function (e) { if (e.persisted) restoreLanguage(); });
  }

  /* header solid on scroll */
  var header = document.querySelector('.header');
  var topBtn = document.querySelector('.dock__top');
  var desktopHeader = window.matchMedia('(min-width: 961px)');
  desktopHeader.addEventListener('change', function () {
    setFlags(false);
    onScroll();
  });
  if (header) {
    header.addEventListener('focusin', onScroll);
    header.addEventListener('focusout', function () { requestAnimationFrame(onScroll); });
  }

  function onScroll(event) {
    var y = window.scrollY;
    if (flags && !flags.hidden && event && event.type === 'scroll') setFlags(false);
    if (header) {
      header.classList.toggle('is-solid', y > 40);
      // Keep keyboard navigation visible while the header has focus.
      var hidden = desktopHeader.matches && y > 0 && !header.querySelector(':focus-visible');
      document.documentElement.classList.toggle('header-hidden', hidden);
    }
    if (topBtn) topBtn.classList.toggle('is-show', y > 120);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  if (topBtn) topBtn.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: reducedMotion.matches ? 'instant' : 'smooth' }); });

  /* Keep keyboard and touch interaction inside the open panel. */
  var overlay = document.getElementById('overlay');
  var lb = document.getElementById('lightbox');
  var lbImg = lb ? lb.querySelector('img') : null;
  var pm = document.getElementById('pmodal');
  var activePanel = null;
  var opener = null;

  function openPanel(panel, trigger) {
    if (!panel) return;
    opener = trigger;
    activePanel = panel;
    panel.scrollTop = 0;
    if (panel === pm) panel.querySelector('.pmodal__content').scrollTop = 0;
    panel.classList.add('is-open');
    panel.setAttribute('aria-hidden', 'false');
    body.classList.add('panel-open');
    var firstBtn = panel.querySelector('button');
    if (firstBtn) firstBtn.focus({ preventScroll: true });
  }
  function closePanel() {
    if (!activePanel) return;
    body.classList.remove('panel-open');
    activePanel.classList.remove('is-open');
    if (opener) opener.focus({ preventScroll: true });
    activePanel.setAttribute('aria-hidden', 'true');
    activePanel = opener = null;
  }
  document.querySelectorAll('[data-open-overlay]').forEach(function (b) {
    b.addEventListener('click', function () { openPanel(overlay, b); });
  });
  document.querySelectorAll('[data-close-overlay], [data-close-pmodal]').forEach(function (b) {
    b.addEventListener('click', closePanel);
  });
  if (lb) lb.addEventListener('click', function (e) { if (e.target !== lbImg) closePanel(); });
  if (pm) pm.addEventListener('click', function (e) { if (e.target === pm) closePanel(); });
  window.addEventListener('pageshow', function (e) { if (e.persisted) closePanel(); });
  document.addEventListener('keydown', function (e) {
    if (!activePanel) return;
    if (e.key === 'Escape') closePanel();
    if (e.key === 'Tab') {
      var controls = activePanel.querySelectorAll('a[href]:not([inert] a), button');
      if (!controls.length) return;
      var first = controls[0], last = controls[controls.length - 1];
      if (document.activeElement === (e.shiftKey ? first : last)) {
        e.preventDefault();
        (e.shiftKey ? last : first).focus();
      }
    }
  });

  /* Optional branch notice popup (controlled by features.popup) */
  var branchPopup = document.getElementById('branch-popup');
  if (branchPopup) {
    var popupKey = 'cellenique-popup-hide-' + (branchPopup.getAttribute('data-branch') || 'default');
    var hiddenUntil = 0;
    try { hiddenUntil = Number(localStorage.getItem(popupKey) || 0); } catch (_) {}
    if (Date.now() > hiddenUntil) {
      branchPopup.hidden = false;
    }
    branchPopup.addEventListener('click', function (e) {
      if (e.target === branchPopup || e.target.closest('[data-popup-close]')) {
        branchPopup.hidden = true;
      } else if (e.target.closest('[data-popup-hide-today]')) {
        try { localStorage.setItem(popupKey, String(Date.now() + 86400000)); } catch (_) {}
        branchPopup.hidden = true;
      }
    });
  }

  document.querySelectorAll('[data-omenu-toggle]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var item = btn.closest('.omenu__item');
      var open = item.classList.contains('is-open');
      item.classList.toggle('is-open', !open);
      btn.setAttribute('aria-expanded', String(!open));
      item.querySelector('.omenu__sub').toggleAttribute('inert', open);
    });
  });

  /* Hero: reserve vertical gestures for page scrolling and pinch-to-zoom. */
  function initHero() {
    var hero = document.querySelector('.hero');
    if (!hero) return;
    var slides = hero.querySelectorAll('.hero__slide');
    var cur = hero.querySelector('.hero__count b');
    var bar = hero.querySelector('.hero__bar i');
    var play = hero.querySelector('[data-play]');
    var paused = reducedMotion.matches;
    var idx = 0;
    var timer;
    function schedule() {
      clearTimeout(timer);
      hero.classList.toggle('is-paused', paused);
      play.setAttribute('aria-label', translate(paused ? '슬라이드 재생' : '슬라이드 일시정지'));
      bar.classList.remove('run');
      if (paused || document.hidden) return;
      void bar.offsetWidth;
      bar.classList.add('run');
      timer = setTimeout(function () { go(1); }, 5500);
    }
    function go(delta) {
      slides[idx].classList.remove('is-active');
      idx = (idx + delta + slides.length) % slides.length;
      slides[idx].classList.add('is-active');
      cur.textContent = ('0' + (idx + 1)).slice(-2);
      schedule();
    }
    play.addEventListener('click', function () { paused = !paused; schedule(); });
    hero.querySelector('[data-prev]').addEventListener('click', function () { go(-1); });
    hero.querySelector('[data-next]').addEventListener('click', function () { go(1); });
    document.addEventListener('visibilitychange', schedule);
    var start;
    hero.addEventListener('touchstart', function (e) {
      start = e.touches.length === 1 && !e.target.closest('button') ? e.touches[0] : null;
    }, { passive: true });
    hero.addEventListener('touchend', function (e) {
      if (!start) return;
      var dx = e.changedTouches[0].clientX - start.clientX;
      var dy = e.changedTouches[0].clientY - start.clientY;
      start = null;
      if (Math.abs(dx) > 42 && Math.abs(dx) > Math.abs(dy) * 1.5) go(dx < 0 ? 1 : -1);
    }, { passive: true });
    schedule();
  }
  initHero();

  /* The two sides of each example remain aligned when viewed individually. */
  function initGallery() {
    var viewer = document.querySelector('.skin-viewer');
    if (!viewer) return;
    if (viewer.dataset.bound === '1') return;
    viewer.dataset.bound = '1';
    var cards = [];
    var photo = viewer.querySelector('.skin-photo');
    var image = photo.querySelector('img');
    var modes = viewer.querySelectorAll('.skin-mode button');
    var index = 0;
    function syncGalleryTab() {
      var links = document.querySelectorAll('.subnav a[href^="#"]');
      if (!links.length) return;
      var current = Array.from(links).find(function (link) { return link.hash === location.hash; });
      links.forEach(function (link) {
        var active = link === (current || links[0]);
        link.classList.toggle('is-current', active);
        if (active) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      });
      if (viewer.open) viewer.close();
    }
    syncGalleryTab();
    window.addEventListener('hashchange', syncGalleryTab);
    function setView(mode) {
      photo.dataset.view = mode;
      modes.forEach(function (btn) {
        btn.setAttribute('aria-pressed', String(btn.dataset.view === mode));
      });
    }
    function showExample(i) {
      index = (i + cards.length) % cards.length;
      var card = cards[index];
      var thumb = card.querySelector('img');
      var labels = card.querySelectorAll('.skin-labels span');
      photo.querySelectorAll('.skin-labels span').forEach(function (label, side) {
        label.textContent = labels[side].textContent;
        modes[side + 1].textContent = labels[side].textContent;
      });
      image.src = thumb.src;
      image.alt = thumb.alt;
      viewer.querySelector('.skin-index').textContent = (index + 1) + ' / ' + cards.length;
      viewer.querySelector('h3').textContent = card.querySelector('h3').textContent;
      viewer.querySelector('p').textContent = card.querySelector('p').textContent;
      viewer.scrollTop = 0;
    }
    document.querySelectorAll('.skin-card').forEach(function (card) {
      card.querySelector('button').addEventListener('click', function () {
        setView('pair');
        cards = Array.from(card.closest('.skin-grid').querySelectorAll('.skin-card'));
        showExample(cards.indexOf(card));
        viewer.showModal();
        body.classList.add('panel-open');
        document.dispatchEvent(new CustomEvent('cellenique:gallery_open', {
          detail: { item: card.querySelector('h3') ? card.querySelector('h3').textContent : '' }
        }));
      });
    });
    modes.forEach(function (btn) {
      btn.addEventListener('click', function () { setView(btn.dataset.view); });
    });
    viewer.querySelectorAll('[data-dir]').forEach(function (btn) {
      btn.addEventListener('click', function () { showExample(index + Number(btn.dataset.dir)); });
    });
    viewer.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') showExample(index - 1);
      if (e.key === 'ArrowRight') showExample(index + 1);
    });
    viewer.addEventListener('click', function (e) {
      if (e.target === viewer || e.target.closest('.overlay__close')) viewer.close();
    });
    viewer.addEventListener('close', function () { body.classList.remove('panel-open'); });
  }
  initGallery();

  /* Only the horizontal detail tabs control the course panels. */
  function showCourse(i) {
    var activeName = '';
    document.querySelectorAll('.course-tabs [role="tab"]').forEach(function (b) {
      var on = Number(b.dataset.course) === i;
      b.classList.toggle('is-on', on);
      b.setAttribute('aria-selected', String(on));
      b.tabIndex = on ? 0 : -1;
      if (on) activeName = b.textContent.trim();
    });
    document.querySelectorAll('.course').forEach(function (c, k) {
      c.classList.toggle('is-on', k === i);
    });
    document.dispatchEvent(new CustomEvent('cellenique:course_tab', {
      detail: { course_index: i, course_name: activeName }
    }));
  }
  document.addEventListener('keydown', function (e) {
    var tab = e.target.closest('.course-tabs [role="tab"]');
    if (!tab) return;
    var tabs = tab.parentNode.children;
    var i = Number(tab.dataset.course);
    switch (e.key) {
      case 'ArrowLeft': i = (i + tabs.length - 1) % tabs.length; break;
      case 'ArrowRight': i = (i + 1) % tabs.length; break;
      case 'Home': i = 0; break;
      case 'End': i = tabs.length - 1; break;
      default: return;
    }
    e.preventDefault();
    showCourse(i);
    tabs[i].focus();
  });

  /* reveal on scroll */
  var revealObserver = null;
  if ('IntersectionObserver' in window) {
    revealObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('is-in'); revealObserver.unobserve(en.target); }
      });
    }, { threshold: 0, rootMargin: '0px 0px 80px 0px' });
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
    if (smooth && !reducedMotion.matches && sc.scrollTo) {
      sc.scrollTo({ left: targetLeft, behavior: 'smooth' });
    } else {
      sc.scrollLeft = targetLeft;
    }
  }

  // A collapsing mobile address bar changes the height while the user scrolls.
  var viewportWidth = window.innerWidth;
  window.addEventListener('resize', function () {
    if (viewportWidth === window.innerWidth) return;
    viewportWidth = window.innerWidth;
    centerCurrentSubTab(null, false);
  });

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
          history.replaceState({ subnavSwap: true, scrollY: window.scrollY }, '', window.location.href);
        } else if (pushHistory) {
          history.replaceState({ subnavSwap: true, scrollY: window.scrollY }, '', window.location.href);
        }

        // Keep the document head in sync with the HTML served at the new URL.
        document.head.querySelectorAll('[data-seo]').forEach(function (node) { node.remove(); });
        doc.head.querySelectorAll('[data-seo]').forEach(function (node) {
          document.head.appendChild(document.importNode(node, true));
        });
        titles.title = doc.title;
        var nextDesc = doc.querySelector('meta[name="description"]');
        titles.description = nextDesc ? nextDesc.content : '';
        localize(newMain);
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
        var targetY = pushHistory ? Math.min(savedY, stickyTopY) : savedY;

        window.scrollTo(0, targetY);
        htmlEl.style.scrollBehavior = prevBehavior;

        if (pushHistory) {
          history.pushState({ subnavSwap: true, scrollY: targetY }, '', url);
        }

        initGallery();
        document.dispatchEvent(new Event('cellenique:page'));
        document.dispatchEvent(new Event('sanbon:page'));
        centerCurrentSubTab(savedSubLeft, true);
        observeReveals(true);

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
      openPanel(lb, lbTrigger);
      return;
    }

    var pCard = e.target.closest('[data-pmodal-name]');
    if (pCard && pm) {
      pm.querySelector('.pmodal__img img').src = pCard.getAttribute('data-pmodal-img');
      pm.querySelector('.pmodal__img img').alt = pCard.getAttribute('data-pmodal-name');
      pm.querySelector('.pmodal__vol').textContent = pCard.getAttribute('data-pmodal-vol');
      pm.querySelector('.pmodal__name').textContent = pCard.getAttribute('data-pmodal-name');
      pm.querySelector('.pmodal__desc').textContent = pCard.getAttribute('data-pmodal-desc');
      pm.querySelector('.pmodal__price .m').textContent = translate('회원가') + ' ' + pCard.getAttribute('data-pmodal-m');
      pm.querySelector('.pmodal__price .n').textContent = pCard.getAttribute('data-pmodal-n');
      openPanel(pm, pCard);
      return;
    }

    var cBtn = e.target.closest('.course-tabs [data-course]');
    if (cBtn) {
      showCourse(Number(cBtn.dataset.course));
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
