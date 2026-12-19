# -*- coding: utf-8 -*-
"""Shared UI component helpers (icons, dimensions, breadcrumbs, subnav, hero, CTAs, popup)."""
import html

E = html.escape


class ComponentContext:
    def __init__(self, ctx):
        self.ctx = ctx
        self.brand = ctx['brand']
        self.config = ctx['config']
        self.features = ctx['features']
        self.categories = ctx['categories']
        self.cat_map = {c['id']: c for c in self.categories}
        self.subpages = ctx['subpages']
        self.page_info = ctx['page_info']
        self.photo_alt = ctx['photo_alt']
        self.img_dim = ctx['image_dimensions']
        self.icons = self.brand['icons']

    def feat(self, key):
        return bool(self.features.get(key, True))

    def icon(self, name, cls=''):
        return (
            '<svg class="%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'
        ) % (cls, self.icons[name])

    def img_wh(self, filename):
        w, h = self.img_dim[filename]
        return f'width="{w}" height="{h}"'

    def subs_in(self, cat_id):
        return [s for s in self.subpages if s['category'] == cat_id]

    def store_button(self, classes, label, *, bag=False):
        if not self.feat('smartStore'):
            return ''
        store_url = self.config['links'].get('store', '')
        if not store_url:
            return ''
        content = self.icon('bag') + E(label) if bag else E(label) + ' ' + self.icon('arrow')
        return f'<a class="{classes}" href="{E(store_url)}" target="_blank" rel="noopener">{content}</a>'

    def breadcrumbs_for(self, cur):
        if cur == 'index.html' or cur not in self.page_info:
            return None
        info = self.page_info[cur]
        cat = self.cat_map[info['cat']]
        if info['is_hub']:
            return [('홈', 'index.html'), (info['ko'], cur)]
        return [('홈', 'index.html'), (cat['ko'], cat['file']), (info['ko'], cur)]

    def page_hero(self, cur, title=None):
        info = self.page_info[cur]
        cat = self.cat_map[info['cat']]
        if info['is_hub']:
            crumb = '<a href="index.html">%s 홈</a><i></i><span>%s</span>' % (self.icon('home'), E(info['ko']))
        else:
            crumb = '<a href="index.html">%s 홈</a><i></i><a href="%s">%s</a><i></i><span>%s</span>' % (
                self.icon('home'), cat['file'], E(cat['ko']), E(info['ko'])
            )
        hero_img = info['hero']
        alt_text = self.photo_alt.get(hero_img, info['ko'])
        return '''
<section class="phero">
  <div class="phero__bg"><img src="assets/img/%s" %s alt="%s" fetchpriority="high" decoding="async"></div>
  <div class="container phero__content">
    <nav class="crumb" aria-label="현재 위치">%s</nav>
    <h1 class="phero__title">%s</h1>
    <p class="phero__en">%s</p>
  </div>
</section>''' % (hero_img, self.img_wh(hero_img), E(alt_text), crumb, E(title or info['ko']), info['en'])

    def subnav(self, cur):
        if cur not in self.page_info:
            return ''
        info = self.page_info[cur]
        cat = self.cat_map[info['cat']]
        subs = self.subs_in(info['cat'])
        if subs:
            links = '<a href="%s"%s>전체</a>' % (
                cat['file'], ' class="is-current" aria-current="page"' if cur == cat['file'] else ''
            )
            links += ''.join(
                '<a href="%s"%s>%s</a>' % (
                    s['file'], ' class="is-current" aria-current="page"' if s['file'] == cur else '', E(s['ko'])
                )
                for s in subs
            )
        elif info['cat'] == 'event':
            links = (
                '<a href="#monthly-event" class="is-current">이달의 이벤트</a>'
                '<a href="#membership-benefit">멤버십 상시 혜택</a>'
            )
        elif info['cat'] == 'inquiry':
            links = (
                '<a href="#contact" class="is-current">1:1 상담 · 예약</a>'
                '<a href="#faq-list">자주 묻는 질문</a>'
            )
        elif info['cat'] == 'gallery':
            links = '<a href="#skin-gallery" class="is-current">피부 관리</a>'
            if self.feat('slimmingCare'):
                links += '<a href="#slim-gallery">슬리밍</a>'
            links += '<a href="#channels">공식 채널</a>'
        else:
            return ''
        return '''
<nav class="subnav" aria-label="하위 카테고리"><div class="container subnav__inner">
  %s
</div></nav>''' % links

    def back_strip(self, cur):
        info = self.page_info[cur]
        cat = self.cat_map[info['cat']]
        if info['is_hub']:
            back_href, back_label = 'index.html', '홈 화면 (전체 카테고리)으로 돌아가기'
        else:
            back_href, back_label = cat['file'], '%s 목록으로 돌아가기' % cat['ko']
        ctas = []
        if self.feat('naverBooking'):
            ctas.append(
                '<a class="btn btn--wine btn--sm" href="%s" target="_blank" rel="noopener">네이버 예약 %s</a>'
                % (E(self.config['links']['booking']), self.icon('arrow'))
            )
        if self.feat('kakaoConsultation'):
            ctas.append(
                '<a class="btn btn--line btn--sm" href="%s" target="_blank" rel="noopener">카카오톡 문의</a>'
                % E(self.config['links']['kakao'])
            )
        cta_html = ('<div class="step-back__cta">\n      %s\n    </div>' % '\n      '.join(ctas)) if ctas else ''
        return '''
<div class="step-back">
  <div class="container step-back__inner">
    <a class="step-back__link" href="%s">%s %s</a>
    %s
  </div>
</div>''' % (back_href, self.icon('left'), E(back_label), cta_html)

    def channel_btns(self):
        btns = []
        if self.feat('kakaoConsultation'):
            btns.append(
                '  <a class="ch-btn ch-btn--kakao" href="%s" target="_blank" rel="noopener">'
                '<img src="assets/img/btn-kakao.png" width="82" height="82" decoding="async" alt="">카카오톡 상담</a>'
                % E(self.config['links']['kakao'])
            )
        if self.feat('naverBooking'):
            btns.append(
                '  <a class="ch-btn ch-btn--naver" href="%s" target="_blank" rel="noopener">%s네이버 예약</a>'
                % (E(self.config['links']['booking']), self.icon('calendar'))
            )
        store_btn = self.store_button('ch-btn ch-btn--store', '스마트스토어', bag=True)
        if store_btn:
            btns.append(store_btn)
        if not btns:
            return ''
        return '<div class="channel-btns">\n%s\n</div>' % '\n'.join(btns)

    def branch_popup_html(self, is_home=False):
        if not is_home or not self.feat('popup'):
            return ''
        popup = self.ctx['events'].get('popup') or {}
        if not popup.get('title'):
            return ''
        cta = ''
        if popup.get('ctaUrl') and popup.get('ctaLabel'):
            cta = '<a class="btn btn--wine btn--sm" href="%s">%s %s</a>' % (
                E(popup['ctaUrl']), E(popup['ctaLabel']), self.icon('arrow')
            )
        return '''
<div class="branch-popup" id="branch-popup" data-branch="%s" role="dialog" aria-modal="true" aria-labelledby="branch-popup-title" hidden>
  <div class="branch-popup__box">
    <h3 class="branch-popup__title" id="branch-popup-title">%s</h3>
    <p class="branch-popup__body">%s</p>
    %s
    <div class="branch-popup__foot">
      <button type="button" data-popup-hide-today>오늘 하루 보지 않기</button>
      <button type="button" data-popup-close>닫기</button>
    </div>
  </div>
</div>''' % (
            E(self.config['branchId']),
            E(popup['title']),
            E(popup.get('body', '')),
            cta,
        )
