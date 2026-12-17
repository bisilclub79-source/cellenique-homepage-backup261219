(function () {
  'use strict';
  // In preview, events stay in this page's memory. Nothing is persisted or sent.
  var config = document.querySelector('meta[name="ga4-id"]');
  var enabled = config && location.origin === new URL(document.querySelector('link[rel="canonical"]').href).origin;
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

  function record(event, fields) {
    var canonical = document.querySelector('link[rel="canonical"]');
    var params = Object.assign({
      page_location: canonical.href,
      page_title: document.title,
      site_language: document.documentElement.lang
    }, fields);
    if (enabled) tag('event', event, params);
    else queue.push(Object.assign({ event: event }, params));
  }
  function pageView() { record('page_view'); }
  document.addEventListener('DOMContentLoaded', pageView, { once: true });
  document.addEventListener('sanbon:page', pageView);
  document.addEventListener('click', function (event) {
    var link = event.target.closest('a[href]');
    if (!link) return;
    var name;
    if (link.hostname === 'booking.naver.com') name = 'naver_booking_click';
    else if (link.hostname === 'pf.kakao.com') name = 'kakao_consult_click';
    else if (link.protocol === 'tel:') name = 'phone_click';
    else return;
    var area = link.closest('.dock, header, footer, .course, .overlay');
    record(name, { link_position: area ? (area.classList[0] || area.tagName.toLowerCase()) : 'content' });
  });
})();
