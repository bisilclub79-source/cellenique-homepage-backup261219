# -*- coding: utf-8 -*-
"""Footer and floating/bottom dock templates."""
import html
from templates.header.header import render_logo

E = html.escape


def render_footer(c):
    cfg = c.config
    tel_html = ''
    if c.feat('phoneConsultation'):
        tel_html = f'<span><b>TEL</b><a href="tel:{E(cfg["tel"])}">{E(cfg["tel"])}</a></span>'
    return '''
<footer class="footer">
  <div class="container">
    <div class="footer__bar">
      %s
      <a class="footer__map" href="location.html">%s 오시는 길</a>
    </div>
    <div class="footer__meta">
      <div class="footer__info">
        <p><b>%s</b> <span>%s</span></p>
        <p class="footer__contact">
          %s
          <span><b>E-MAIL</b><a href="mailto:%s">%s</a></span>
          <span><b>HOURS</b>%s</span>
        </p>
      </div>
    </div>
    <div class="footer__bottom">
      <p>© %s. All rights reserved.</p>
    </div>
  </div>
</footer>''' % (
        render_logo(c),
        c.icon('location'),
        E(cfg['name']),
        E(cfg['address']['full']),
        tel_html,
        E(cfg['email']),
        E(cfg['email']),
        E(cfg['hoursSummary']),
        E(cfg['enName']),
    )


def render_dock(c):
    cfg = c.config
    parts = [
        '<button class="dock__btn dock__btn--quick" type="button" data-open-overlay '
        f'data-tip="바로가기" aria-label="전체 메뉴 바로가기">{c.icon("grid")}</button>'
    ]
    if c.feat('multiLanguage'):
        parts.append('''  <div class="dock__language">
    <button type="button" id="language" value="ko" aria-expanded="false" aria-controls="flags" aria-label="언어 선택 / Language · 한국어"><img src="assets/img/flags/kr.png" width="160" height="107" alt=""></button>
    <div id="flags" hidden>
      <button type="button" value="ko" lang="ko" aria-label="한국어" aria-pressed="true"><img src="assets/img/flags/kr.png" width="160" height="107" loading="lazy" decoding="async" alt=""></button>
      <button type="button" value="en" lang="en" aria-label="English" aria-pressed="false"><img src="assets/img/flags/us.png" width="160" height="84" loading="lazy" decoding="async" alt=""></button>
      <button type="button" value="ja" lang="ja" aria-label="日本語" aria-pressed="false"><img src="assets/img/flags/jp.png" width="160" height="107" loading="lazy" decoding="async" alt=""></button>
      <button type="button" value="zh" lang="zh" aria-label="简体中文" aria-pressed="false"><img src="assets/img/flags/cn.png" width="160" height="107" loading="lazy" decoding="async" alt=""></button>
      <button type="button" value="es" lang="es" aria-label="Español" aria-pressed="false"><img src="assets/img/flags/es.png" width="160" height="107" loading="lazy" decoding="async" alt=""></button>
    </div>
  </div>''')
    if c.feat('phoneConsultation'):
        parts.append(
            f'  <a class="dock__btn dock__btn--tel" href="tel:{E(cfg["tel"])}" data-tip="전화 문의" aria-label="전화 문의">'
            f'{c.icon("phone")}<span>전화 문의</span></a>'
        )
    if c.feat('kakaoConsultation'):
        parts.append(
            f'  <a class="dock__btn dock__btn--kakao" href="{E(cfg["links"]["kakao"])}" target="_blank" rel="noopener" '
            'data-tip="카카오톡 상담" aria-label="카카오톡 상담">'
            '<img src="assets/img/btn-kakao.png" width="82" height="82" decoding="async" alt=""><span>카톡 상담</span></a>'
        )
    if c.feat('naverBooking'):
        parts.append(f'''  <a class="dock__btn dock__btn--naver" href="{E(cfg["links"]["booking"])}" target="_blank" rel="noopener" data-tip="네이버 예약" aria-label="네이버 예약">
    <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
      <path fill-rule="evenodd" d="M5 3V1h2v2h10V1h2v2h3v19H2V3zM4.5 8v11.5h15V8z"/>
      <path d="M8.5 10H11l2 3.5V10h2.5v7.5H13l-2-3.6v3.6H8.5z"/>
    </svg>
    <span>네이버 예약</span></a>''')
    parts.append(f'  <button class="dock__top" type="button" aria-label="맨 위로">{c.icon("up")} TOP</button>')

    return '\n<nav class="dock" aria-label="빠른 문의 및 예약">\n  %s\n</nav>' % '\n'.join(parts)
