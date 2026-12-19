# -*- coding: utf-8 -*-
"""Header, logo, and category overlay templates."""
import html

E = html.escape


def render_logo(c):
    cfg = c.config
    brand = c.brand
    return (
        f'<a href="index.html" class="logo" aria-label="{E(cfg["name"])} 홈">'
        f'<span class="logo__mark"></span><span class="logo__text">'
        f'<span class="logo__tag">{E(brand["tagline"])}</span>'
        f'<span class="logo__name">{E(brand["brandName"])}</span></span>'
        f'<span class="logo__branch">{E(cfg["logoBranch"])}</span></a>'
    )


def render_header(c, cur):
    cur_cat = c.page_info[cur]['cat'] if cur in c.page_info else None
    items = []
    for cat in c.categories:
        cls = ' is-current' if cat['id'] == cur_cat else ''
        items.append(f'<li class="gnb__item{cls}"><a class="gnb__link" href="{cat["file"]}">{E(cat["ko"])}</a></li>')

    utils = []
    if c.feat('phoneConsultation'):
        utils.append(f'<span class="header__tel">{c.icon("phone")}{E(c.config["tel"])}</span>')
    if c.feat('naverBooking'):
        utils.append(
            f'<a class="btn btn--dark btn--sm" href="{E(c.config["links"]["booking"])}" target="_blank" rel="noopener">예약하기</a>'
        )
    utils.append(f'<a class="header__map" href="location.html" aria-label="오시는 길">{c.icon("location")}</a>')
    utils.append(
        '<button class="menu-btn" type="button" aria-controls="overlay" aria-haspopup="dialog" '
        'aria-label="전체 메뉴" data-open-overlay><span></span><span></span><span></span></button>'
    )

    return '''
<header class="header">
  <div class="container header__inner">
    %s
    <nav aria-label="주 메뉴"><ul class="gnb">%s</ul></nav>
    <div class="header__util">
      %s
    </div>
  </div>
</header>''' % (render_logo(c), ''.join(items), '\n      '.join(utils))


def render_overlay(c):
    cards = []
    for idx, cat in enumerate(c.categories, 1):
        subs = c.subs_in(cat['id'])
        hub = cat['file']
        ko = cat['ko']
        en = cat['en']
        if subs:
            sub_links = ''.join(f'<a href="{s["file"]}">{E(s["ko"])}{c.icon("arrow")}</a>' for s in subs)
            cards.append('''
        <div class="omenu__item">
          <div class="omenu__row">
            <a class="omenu__main" href="%s"><span class="omenu__num">0%d</span><span><b>%s</b><small>%s</small></span></a>
            <button class="omenu__toggle" type="button" data-omenu-toggle aria-expanded="false" aria-label="%s 세부 메뉴">세부 메뉴 %s</button>
          </div>
          <div class="omenu__sub" inert><div><div class="omenu__sub-inner"><a class="omenu__hub" href="%s">%s 전체 보기 %s</a>%s</div></div></div>
        </div>''' % (hub, idx, E(ko), en, E(ko), c.icon('down'), hub, E(ko), c.icon('arrow'), sub_links))
        else:
            cards.append('''
        <div class="omenu__item">
          <div class="omenu__row">
            <a class="omenu__main" href="%s"><span class="omenu__num">0%d</span><span><b>%s</b><small>%s</small></span></a>
            <a class="omenu__go" href="%s" aria-label="%s 이동">%s</a>
          </div>
        </div>''' % (hub, idx, E(ko), en, hub, E(ko), c.icon('arrow')))

    contacts = []
    if c.feat('phoneConsultation'):
        tel = E(c.config['tel'])
        contacts.append(f'<a class="ch-btn ch-btn--store" href="tel:{tel}">{c.icon("phone")} {tel}</a>')
    if c.feat('naverBooking'):
        contacts.append(
            f'<a class="ch-btn ch-btn--naver" href="{E(c.config["links"]["booking"])}" target="_blank" rel="noopener">'
            f'{c.icon("calendar")} 네이버 예약</a>'
        )
    if c.feat('kakaoConsultation'):
        contacts.append(
            f'<a class="ch-btn ch-btn--kakao" href="{E(c.config["links"]["kakao"])}" target="_blank" rel="noopener">'
            f'<img src="assets/img/btn-kakao.png" width="82" height="82" decoding="async" alt=""> 카카오톡 상담</a>'
        )
    contact_block = ('<div class="overlay__contact">\n        %s\n      </div>' % '\n        '.join(contacts)) if contacts else ''

    return '''
<div class="overlay" id="overlay" role="dialog" aria-modal="true" aria-label="카테고리 바로가기" aria-hidden="true">
  <div class="container">
    <div class="overlay__top">%s<button class="overlay__close" type="button" aria-label="닫기" data-close-overlay></button></div>
    <div class="overlay__body">
      <div class="overlay__head"><span class="eyebrow">Menu</span><h2 class="title">원하시는 <em>카테고리</em>를 선택하세요</h2></div>
      <div class="omenu">%s</div>
      %s
    </div>
  </div>
</div>''' % (render_logo(c), ''.join(cards), contact_block)
