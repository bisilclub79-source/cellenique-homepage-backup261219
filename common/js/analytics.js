(function () {
  'use strict';
  // External transmission happens ONLY when ga4-id is configured AND origin matches canonical origin.
  // In preview or when ga4-id is unset, events stay strictly in memory (window.dataLayer).
  var config = document.querySelector('meta[name="ga4-id"]');
  var canonicalEl = document.querySelector('link[rel="canonical"]');
  var enabled = Boolean(
    config &&
    config.content &&
    canonicalEl &&
    location.origin === new URL(canonicalEl.href).origin
  );
  var queue = window.dataLayer = window.dataLayer || [];
  function tag() { queue.push(arguments); }

  if (enabled) {
    tag('js', new Date());
    tag('config', config.content, {
      send_page_view: false,
      allow_google_signals: false,
      allow_ad_personalization_signals: false
    });
    var script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(config.content);
    document.head.appendChild(script);
  }

  function currentPageFile() {
    var can = document.querySelector('link[rel="canonical"]');
    if (!can) return 'index.html';
    var pathname = new URL(can.href).pathname.replace(/^\/+/, '');
    return pathname || 'index.html';
  }

  function record(event, fields) {
    var can = document.querySelector('link[rel="canonical"]');
    var params = Object.assign({
      page_location: can ? can.href : location.href,
      page_title: document.title,
      site_language: document.documentElement.lang || 'ko'
    }, fields);
    if (enabled) tag('event', event, params);
    else queue.push(Object.assign({ event: event }, params));
  }

  function trackPageLifecycle() {
    var file = currentPageFile();
    record('page_view');
    if (file === 'programs.html' || file.indexOf('program-') === 0) {
      record('program_view', { program_page: file });
    } else if (file === 'event.html') {
      record('event_view');
    } else if (file === 'sns.html') {
      record('gallery_view', { view_context: 'page' });
    } else if (file === 'location.html') {
      record('location_click', { view_context: 'page' });
    }
  }

  document.addEventListener('DOMContentLoaded', trackPageLifecycle, { once: true });
  document.addEventListener('cellenique:page', trackPageLifecycle);

  document.addEventListener('cellenique:course_tab', function (e) {
    var detail = (e && e.detail) || {};
    record('program_tab_select', {
      program_page: currentPageFile(),
      course_index: detail.course_index,
      course_name: detail.course_name || ''
    });
  });

  document.addEventListener('cellenique:gallery_open', function (e) {
    var detail = (e && e.detail) || {};
    record('gallery_view', { view_context: 'modal', gallery_item: detail.item || '' });
  });

  document.addEventListener('cellenique:language', function (e) {
    var detail = (e && e.detail) || {};
    record('language_select', { selected_language: detail.language || 'ko' });
  });

  document.addEventListener('click', function (event) {
    var link = event.target.closest('a[href]');
    if (!link) return;
    if (link.closest('[data-preview-only]')) return;

    var name = null;
    var extra = {};
    var rawHref = link.getAttribute('href') || '';

    // Note: naver_booking_click records outbound button click intent only, NOT confirmed booking completion.
    if (link.hostname === 'booking.naver.com') {
      name = 'naver_booking_click';
      extra.interaction_type = 'outbound_click';
    } else if (link.hostname === 'pf.kakao.com') {
      name = 'kakao_consult_click';
      extra.interaction_type = 'outbound_click';
    } else if (link.protocol === 'tel:') {
      name = 'phone_click';
    } else if (link.hostname === 'map.naver.com' || /(?:^|\/)location\.html(?:$|[?#])/.test(rawHref)) {
      name = 'location_click';
    } else {
      return;
    }

    var area = link.closest('.dock, header, footer, .course, .overlay, .step-back');
    extra.link_position = area ? (area.classList[0] || area.tagName.toLowerCase()) : 'content';
    record(name, extra);
  });
})();
