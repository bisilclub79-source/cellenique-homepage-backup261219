# -*- coding: utf-8 -*-
"""Page layout and all 19 page templates + branch custom page override support."""
import html
from templates.header.header import render_header, render_overlay
from templates.footer.footer import render_footer, render_dock

E = html.escape


def render_layout(c, seo_mod, cur, content, is_home=False, custom_page=None):
    cfg = c.config
    page_key = cur[:-5] if cur.endswith('.html') else cur
    if custom_page and custom_page.get('seoTitle') and custom_page.get('seoDescription'):
        raw_title, desc = custom_page['seoTitle'], custom_page['seoDescription']
    else:
        seo_entry = c.ctx['seo']['pages'][page_key]
        raw_title, desc = seo_entry['title'], seo_entry['description']

    title = f"{raw_title} | {cfg['name']}"
    if is_home:
        image = c.ctx['hero_slides'][0]['image']
    elif cur in c.page_info:
        image = c.page_info[cur]['hero']
    else:
        image = (custom_page or {}).get('hero', 'hero1.webp')

    social = seo_mod.build_metadata(
        cur=cur,
        ctx=c.ctx,
        title=title,
        description=desc,
        image=image,
        image_alt=c.photo_alt.get(image, title),
        breadcrumbs=c.breadcrumbs_for(cur),
        program=c.ctx['programs_by_file'].get(cur),
        faqs=c.ctx['faq'] if cur == 'faq.html' else None,
    )

    pmodal_kakao = ''
    if c.feat('kakaoConsultation'):
        pmodal_kakao = (
            f'          <a class="btn btn--line btn--sm" href="{E(cfg["links"]["kakao"])}" '
            'target="_blank" rel="noopener">카카오톡 제품 문의</a>'
        )

    return '''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%s</title>
<meta name="description" content="%s">
%s
<link rel="icon" href="assets/img/favicon.webp">
<link rel="preload" as="image" href="assets/img/%s" fetchpriority="high">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&family=Noto+Serif+KR:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="assets/css/style.css">
</head>
<body class="%s">
%s
<main>
%s
</main>
%s
%s
%s
<div class="lightbox" id="lightbox" role="dialog" aria-label="상세 이미지" aria-modal="true" aria-hidden="true"><button class="lightbox__close" type="button" aria-label="닫기"></button><img alt="상세 이미지"></div>
<div class="pmodal" id="pmodal" aria-labelledby="product-title" role="dialog" aria-modal="true" aria-hidden="true">
  <div class="pmodal__box">
    <button class="pmodal__close" type="button" aria-label="닫기" data-close-pmodal></button>
    <div class="pmodal__content">
      <div class="pmodal__img"><img alt=""></div>
      <div class="pmodal__body">
        <span class="pmodal__vol"></span>
        <h3 class="pmodal__name" id="product-title"></h3>
        <p class="pmodal__desc"></p>
        <div class="pmodal__price"><span class="m"></span><del class="n"></del></div>
        <div class="pmodal__btns">
%s
%s
        </div>
      </div>
    </div>
  </div>
</div>%s
<script defer src="assets/js/analytics.js"></script>
<script defer src="assets/js/main.js"></script>
</body>
</html>
''' % (
        E(title),
        E(desc),
        social,
        image,
        'is-home' if is_home else 'is-sub',
        render_header(c, cur),
        content,
        render_footer(c),
        render_dock(c),
        render_overlay(c),
        c.store_button('btn btn--wine btn--sm', '스마트스토어 구매'),
        pmodal_kakao,
        c.branch_popup_html(is_home=is_home),
    )


def render_subpage(c, seo_mod, cur, inner, title=None, custom_page=None):
    content = c.page_hero(cur, title) + c.subnav(cur) + inner + c.back_strip(cur)
    return render_layout(c, seo_mod, cur, content, is_home=False, custom_page=custom_page)


def gallery_cards(c, group, items):
    before, after = ('슬리밍 전', '슬리밍 후') if group == 'slim' else ('관리 전', '관리 후')
    kind = '슬리밍 전후 비교 예시 이미지' if group == 'slim' else '피부관리 전후 비교 예시 이미지'
    out = []
    for item in items:
        key = item['key']
        label = item['label']
        detail = item['detail']
        img = item['image']
        out.append(f'''
      <figure class="skin-card">
        <button type="button" class="skin-pair" aria-haspopup="dialog" aria-labelledby="{group}-{key} skin-zoom">
          <img src="assets/img/{img}" width="1536" height="1024" loading="lazy" decoding="async" alt="{E(label)} {kind}">
          {c.icon('zoom')}
          <span class="skin-labels"><span>{before}</span><span>{after}</span></span>
        </button>
        <figcaption><h3 id="{group}-{key}">{E(label)}</h3><p>{E(detail)}</p></figcaption>
      </figure>''')
    return ''.join(out)


def comparison_gallery(c, preview=False):
    skin_items = c.ctx['gallery']['skin']
    slim_items = c.ctx['gallery']['slim'] if c.feat('slimmingCare') else []
    title = 'Before- after 갤러리' if preview else '피부 고민별 관리 전후 예시'
    cards = gallery_cards(c, 'skin', skin_items[:2] if preview else skin_items)
    if preview and slim_items:
        cards += gallery_cards(c, 'slim', slim_items[:1])
    more = (
        '<a href="sns.html#skin-gallery" class="text-link">갤러리 전체 보기 %s</a>' % c.icon('arrow')
    ) if (preview and c.feat('gallery')) else ''
    sections = f'''
<section class="skin-gallery" id="skin-gallery" aria-labelledby="gallery-title">
  <div class="container">
    <div class="skin-heading">
      <h2 class="title" id="gallery-title">{title}</h2>{more}
    </div>
    <span id="skin-zoom" hidden>사진 확대</span>
    <div class="skin-grid">{cards}
    </div>
  </div>
</section>'''
    if not preview and slim_items:
        sections += f'''
<section class="skin-gallery" id="slim-gallery" aria-labelledby="slim-title">
  <div class="container">
    <div class="skin-heading">
      <h2 class="title" id="slim-title">부위별 슬리밍 전후 예시</h2>
      <a href="program-slim.html" class="text-link">슬리밍 프로그램 보기 {c.icon('arrow')}</a>
    </div>
    <div class="skin-grid">{gallery_cards(c, 'slim', slim_items)}
    </div>
  </div>
</section>'''
    return sections + f'''
    <dialog class="skin-viewer" aria-labelledby="skin-title">
      <div class="skin-toolbar">
        <button type="button" data-dir="-1" aria-label="이전 사진">{c.icon('left')}</button>
        <span class="skin-index"></span>
        <button type="button" data-dir="1" aria-label="다음 사진">{c.icon('right')}</button>
        <button type="button" class="overlay__close" aria-label="닫기" autofocus></button>
      </div>
      <div class="skin-mode">
        <button type="button" data-view="pair" aria-pressed="true">함께 보기</button>
        <button type="button" data-view="before" aria-pressed="false">관리 전</button>
        <button type="button" data-view="after" aria-pressed="false">관리 후</button>
      </div>
      <div class="skin-photo" data-view="pair">
        <img alt="">
        <span class="skin-labels"><span>관리 전</span><span>관리 후</span></span>
      </div>
      <div class="skin-caption" aria-live="polite">
        <h3 id="skin-title"></h3><p></p>
      </div>
    </dialog>'''


def build_home(c, seo_mod):
    slides_data = c.ctx['hero_slides']
    total_slides = len(slides_data)
    slides = ''.join(
        '<div class="hero__slide%s"><img src="assets/img/%s" %s alt="%s"%s></div>'
        % (
            ' is-active' if i == 1 else '',
            s['image'],
            c.img_wh(s['image']),
            E(s['alt']),
            ' fetchpriority="high" decoding="async"' if i == 1 else ' loading="lazy" decoding="async" fetchpriority="low"',
        )
        for i, s in enumerate(slides_data, 1)
    )

    cards = ''
    for idx, cat in enumerate(c.categories, 1):
        cards += '''
      <a class="cat-card reveal reveal-d%d" href="%s">
        <div class="cat-card__top">
          <span class="cat-card__num">0%d · <i>%s</i></span>
          <span class="cat-card__ico">%s</span>
        </div>
        <h2 class="cat-card__title">%s</h2>
        <p class="cat-card__desc">%s</p>
        <div class="cat-card__foot">
          <span class="cat-card__hint">%s</span>
          <span class="cat-card__go">%s</span>
        </div>
      </a>''' % (
            (idx - 1) % 3 + 1,
            cat['file'],
            idx,
            cat['en'],
            c.icon(cat['icon']),
            E(cat['ko']),
            E(cat['homeDesc']),
            E(cat['homeHint']),
            c.icon('arrow'),
        )

    content = '''
<section class="hero hero--compact" aria-label="메인 비주얼">
  %s
  <div class="hero__content"><div class="container">
    <div class="hero__copy">
      <span class="eyebrow">%s<span> · %s</span></span>
      <h1 class="hero__title">%s</h1>
      <p class="hero__sub">%s</p>
    </div>
  </div></div>
  <div class="hero__ctrl"><div class="container">
    <span class="hero__count"><b>01</b> / %02d</span><span class="hero__bar"><i></i></span>
    <span class="hero__arrows">
      <button type="button" data-prev aria-label="이전 슬라이드">%s</button>
      <button type="button" data-play aria-label="슬라이드 일시정지">%s%s</button>
      <button type="button" data-next aria-label="다음 슬라이드">%s</button>
    </span>
  </div></div>
</section>

<section class="home-cats" aria-label="주요 카테고리">
  <div class="container">
    <div class="home-cats__head reveal">
      <span class="eyebrow eyebrow--center">Explore Cellenique</span>
      <p class="home-cats__sub">원하시는 항목을 선택하시면 세부 안내 페이지로 이동합니다.</p>
    </div>
    <div class="cat-grid">%s
    </div>
  </div>
</section>
''' % (
        slides,
        E(c.brand['tagline']),
        E(c.config['heroBadge']),
        c.ctx['hero_title_html'],
        c.config['heroSubHtml'],
        total_slides,
        c.icon('left'),
        c.icon('pause'),
        c.icon('play'),
        c.icon('right'),
        cards,
    )
    if c.feat('gallery'):
        content += comparison_gallery(c, preview=True)
    return render_layout(c, seo_mod, 'index.html', content, is_home=True)


def build_brand_hub(c, seo_mod):
    cfg = c.config
    items = [
        ('about.html', 'hero2.webp', 'Brand Story', '브랜드 스토리',
         '피부 본연의 건강한 아름다움을 약속하는 세레니끄의 철학과 에스테틱의 특별함, 3단계 과학적 관리 시스템을 소개합니다.'),
        ('history.html', 'prog2-total.webp', 'Since 1988', '연혁',
         '1988년 코리아나화장품 설립부터 세레니끄 론칭, 퍼스트브랜드 9년 연속 1위까지 걸어온 발자취입니다.'),
        ('location.html', 'prog-face.webp', 'Location & Hours', '오시는 길',
         cfg['locationHubDesc']),
    ]
    cards = ''
    for n, (href, img, en, ko, desc) in enumerate(items, 1):
        cards += '''
      <a class="pcard reveal reveal-d%d" href="%s">
        <div class="pcard__img"><img src="assets/img/%s" %s alt="%s" loading="lazy" decoding="async"><span class="pcard__num">0%d</span></div>
        <div class="pcard__body">
          <p class="pcard__en">%s</p>
          <h2 class="pcard__name">%s</h2>
          <p class="pcard__desc">%s</p>
          <div class="pcard__meta"><span>자세히 보기</span><span class="pcard__go">%s</span></div>
        </div>
      </a>''' % (n, href, img, c.img_wh(img), E(cfg['name'] + ' ' + ko), n, en, E(ko), E(desc), c.icon('arrow'))
    inner = '''
<section class="section">
  <div class="container">
    <div class="sec-head sec-head--center reveal">
      <span class="eyebrow eyebrow--center">%s</span>
      <h2 class="title">건강하고 젊은 피부에 대한 약속,<br>고품격 에스테틱 <em>세레니끄</em></h2>
      <p class="lead">원하시는 소개 항목을 선택해 상세 내용을 확인해 보세요.</p>
    </div>
    <div class="programs">%s
    </div>
  </div>
</section>''' % (E(cfg['brandHubEyebrow']), cards)
    return render_subpage(c, seo_mod, 'brand.html', inner)


def build_programs_hub(c, seo_mod):
    cfg = c.config
    subs = c.subs_in('program')
    pcards = ''
    for n, s in enumerate(subs, 1):
        d = c.ctx['programs_by_file'][s['file']]
        pcards += '''
      <a class="pcard reveal reveal-d%d" href="%s">
        <div class="pcard__img"><img src="assets/img/%s" %s alt="%s" loading="lazy" decoding="async"><span class="pcard__num">0%d</span></div>
        <div class="pcard__body">
          <p class="pcard__en">%s</p>
          <h2 class="pcard__name">%s</h2>
          <p class="pcard__desc">%s</p>
          <div class="pcard__meta"><span>%d개 코스 · <b>%s</b></span><span class="pcard__go">%s</span></div>
        </div>
      </a>''' % (
            (n - 1) % 3 + 1,
            s['file'],
            d['card'],
            c.img_wh(d['card']),
            E(cfg['name'] + ' ' + d['title']),
            n,
            d['en'],
            E(d['menu']),
            E(d['short']),
            len(d['courses']),
            E(d['from']),
            c.icon('arrow'),
        )
    lead = f"{cfg['name']}의 얼굴관리, 아로마 바디, 슬리밍과 웨딩케어 등 {len(subs)}개 분야에서 코스별 가격과 관리 순서를 비교해 보세요."
    inner = '''
<section class="section">
  <div class="container">
    <div class="sec-head sec-head--center reveal">
      <span class="eyebrow eyebrow--center">Signature Programs</span>
      <h2 class="title">1:1 맞춤 상담으로 완성하는<br>세레니끄 <em>관리 프로그램</em></h2>
      <p class="lead">%s</p>
    </div>
    <div class="programs">%s
    </div>
  </div>
</section>''' % (E(lead), pcards)
    return render_subpage(c, seo_mod, 'programs.html', inner)


def build_homecare_hub(c, seo_mod):
    lines = ''
    for i, lid in enumerate(['basic', 'functional', 'premium']):
        d = c.ctx['products'][lid]
        imgs = ''.join(
            '<img src="assets/img/%s" width="300" height="300" alt="세레니끄 %s" loading="lazy" decoding="async">'
            % (item['image'], E(item['name']))
            for item in d['items'][:3]
        )
        lines += '''
      <a class="line-card reveal reveal-d%d" href="%s">
        <span class="line-card__tag">%s</span>
        <h2>%s</h2>
        <p>%s</p>
        <div class="line-card__prods">%s</div>
        <div class="line-card__foot"><span><b>%d개 제품</b> 보기</span><span class="text-link">라인 선택 %s</span></div>
      </a>''' % (i + 1, d['file'], d['tag'], E(d['title']), E(d['short']), imgs, len(d['items']), c.icon('arrow'))
    inner = '''
<section class="section">
  <div class="container">
    <div class="sec-head sec-head--split reveal">
      <div>
        <span class="eyebrow">Homecare Cosmetics</span>
        <h2 class="title">관리 효과를 집에서도,<br>세레니끄 <em>홈케어 라인</em></h2>
        <p class="lead">피부 컨디션과 관리 목적에 따라 3가지 라인으로 구성되어 있습니다. 라인을 선택해 제품별 상세 정보를 확인하세요.</p>
      </div>
%s
    </div>
    <div class="lines">%s
    </div>
  </div>
</section>''' % (c.store_button('btn btn--line', '스마트스토어 바로가기'), lines)
    return render_subpage(c, seo_mod, 'homecare.html', inner)


def build_program(c, seo_mod, f):
    d = c.ctx['programs_by_file'][f]
    cols = d['cols']
    has_membership = len(cols) > 1 and cols[1] == '회원가'
    note = '<p class="lead" style="font-size:14px;margin-top:16px">※ %s</p>' % E(d['note']) if d.get('note') else ''
    if f == 'program-slim.html' and c.feat('gallery'):
        note += '<a class="text-link slim-gallery-link" href="sns.html#slim-gallery">슬리밍 전후 사진 보기 %s</a>' % c.icon('arrow')

    selector_cards = ''
    tabs = ''
    courses = ''
    sub_label = d.get('subLabel', '1회 ')
    for i, course in enumerate(d['courses']):
        selected = ' is-on' if i == 0 else ''
        active = 'true' if i == 0 else 'false'
        main_price = ('회원 ' if has_membership else f"{cols[1]} ") + course['price'][1]
        selector_cards += '''
      <li class="csel">
        <strong class="csel__name">%s</strong>
        <span class="csel__time">%s</span>
        <span class="csel__rec">%s</span>
        <span class="csel__price"><b>%s</b> <small>%s%s</small></span>
      </li>''' % (
            E(course['name']),
            E(course['time']),
            E(course['rec']),
            E(main_price),
            E(sub_label),
            E(course['price'][0]),
        )
        tabs += '''
      <button type="button" role="tab" id="tab-%d" data-course="%d" class="course-tab%s"
              aria-controls="course-%d" aria-selected="%s" tabindex="%d">%s</button>''' % (
            i, i, selected, i, active, 0 if i == 0 else -1, E(course['name'])
        )
        prices = ''.join(
            '<div%s><dt>%s</dt><dd>%s</dd></div>' % (' class="m"' if col == '회원가' else '', E(col), E(price))
            for col, price in zip(cols, course['price'])
        )
        steps = ''
        if course['steps']:
            steps = '<p class="course__steps-title">관리 순서</p><ol class="flow">%s</ol>' % ''.join(
                '<li>%s</li>' % E(s) for s in course['steps']
            )
        if course.get('points'):
            steps += '<p class="course__steps-title">이런 분께 추천</p><ul class="checklist">%s</ul>' % ''.join(
                '<li>%s%s</li>' % (c.icon('check'), E(s)) for s in course['points']
            )

        ctas = []
        if c.feat('naverBooking'):
            ctas.append(
                '<a class="btn btn--wine" href="%s" target="_blank" rel="noopener">이 코스 예약하기 %s</a>'
                % (E(c.config['links']['booking']), c.icon('arrow'))
            )
        if c.feat('kakaoConsultation'):
            ctas.append(
                '<a class="btn btn--line" href="%s" target="_blank" rel="noopener">카카오톡 문의</a>'
                % E(c.config['links']['kakao'])
            )
        cta_block = ('<div class="course__cta">\n          %s\n        </div>' % '\n          '.join(ctas)) if ctas else ''

        courses += '''
    <article class="course%s" role="tabpanel" id="course-%d" aria-labelledby="tab-%d" tabindex="0">
        <div class="course__summary">
          <span class="course__time">%s %s</span>
          <dl class="course__prices">%s</dl>
        </div>
        <div class="course__keywords">%s</div>
        <div class="course__rec"><b>추천 대상</b><span>%s</span></div>
        <div class="course__desc">%s</div>
        %s
        <div class="course__icons">%s</div>
        %s
    </article>''' % (
            selected,
            i,
            i,
            c.icon('clock'),
            E(course['time']),
            prices,
            ''.join('<span>#%s</span>' % E(k) for k in course['kw']),
            E(course['rec']),
            ''.join('<p>%s</p>' % E(p) for p in course['desc']),
            steps,
            ''.join('<span>%s%s</span>' % (c.icon('check'), E(x)) for x in course['icons']),
            cta_block,
        )

    inner = '''
<section class="section--tight program-detail">
  <div class="container">
    <div class="sec-head reveal">
      <h2 class="title">%s</h2>
      <p class="lead">%s</p>
%s
    </div>
    <ul class="csel-grid" aria-label="코스별 시간과 가격">%s
    </ul>
    <div id="courses">
      <div class="course-tabs" role="tablist" aria-label="코스 상세 보기">%s
      </div>
%s
    </div>
  </div>
</section>''' % (d['headlineHtml'], E(d['lead']), note, selector_cards, tabs, courses)
    return render_subpage(c, seo_mod, f, inner)


def build_homecare(c, seo_mod, f):
    d = c.ctx['products_by_file'][f]
    cards = ''
    for i, item in enumerate(d['items'], 1):
        img_src = 'assets/img/' + item['image']
        name = item['name']
        vol = item['volume']
        m = item['memberPrice']
        n = item['normalPrice']
        summary = item['summary']
        desc = item['description']
        cards += '''
      <button class="prod prod--btn reveal reveal-d%d" type="button"
        data-pmodal-name="%s" data-pmodal-vol="%s" data-pmodal-m="%s원" data-pmodal-n="정상가 %s원"
        data-pmodal-desc="%s" data-pmodal-img="%s">
        <div class="prod__img"><span class="prod__vol">%s</span><img src="%s" width="300" height="300" alt="세레니끄 %s (%s)" loading="lazy" decoding="async"></div>
        <div class="prod__body">
          <h3>%s</h3>
          <p>%s</p>
          <div class="prod__price"><span class="m"><small>회원가</small>%s원</span><span class="prod__more">상세보기 %s</span></div>
        </div>
      </button>''' % (
            (i - 1) % 3 + 1,
            E(name),
            E(vol),
            E(m),
            E(n),
            E(summary + ' ' + desc),
            img_src,
            E(vol),
            img_src,
            E(name),
            E(vol),
            E(name),
            E(summary),
            E(m),
            c.icon('arrow'),
        )
    inner = '''
<section class="section">
  <div class="container">
    <div class="sec-head sec-head--split reveal">
      <div><span class="eyebrow">%s</span><h2 class="title">%s</h2><p class="lead">%s</p></div>
%s
    </div>
    <div class="prod-grid">%s
    </div>
    <p class="lead" style="font-size:14px;margin-top:40px">※ 회원가는 세레니끄 멤버십 회원에게 적용됩니다. 제품을 클릭하시면 정상가와 상세 효능을 확인하실 수 있습니다.</p>
  </div>
</section>''' % (d['tag'].title(), d['headlineHtml'], E(d['lead']), c.store_button('btn btn--dark', '스마트스토어에서 구매'), cards)
    return render_subpage(c, seo_mod, f, inner)


def build_about(c, seo_mod):
    feats = ''.join(
        '<div class="feature reveal reveal-d%d"><span class="feature__num">POINT %s</span><h3>%s</h3><ul>%s</ul></div>'
        % (i + 1, ft['num'], ft['titleHtml'], ''.join('<li>%s%s</li>' % (c.icon('check'), E(x)) for x in ft['items']))
        for i, ft in enumerate(c.brand['features'])
    )
    steps = ''.join(
        '<div class="step reveal reveal-d%d"><div class="step__num">%s</div><h3>%s</h3><ul>%s</ul></div>'
        % (i + 1, st['num'], E(st['title']), ''.join('<li>%s</li>' % E(x) for x in st['items']))
        for i, st in enumerate(c.brand['system'])
    )
    inner = '''
<section class="section">
  <div class="container story">
    <div class="reveal"><img src="assets/img/hero2.webp" width="1590" height="859" alt="전문 관리사가 아로마 오일로 등과 어깨를 이완 관리하는 모습" loading="lazy" decoding="async" style="object-position:75%% center"></div>
    <div class="reveal reveal-d2">
      <span class="eyebrow">Cellenique Story</span>
      <h2 class="title">건강하고 젊은 피부에 대한 약속<br>고품격 에스테틱 프랜차이즈 <em>세레니끄</em></h2>
      <p class="lead">피부는 수분의 영역, 피지의 영역, 단백질의 영역, 색소의 영역으로 구성되어 있는데, 내외부의 자극을 받게 되면 다양한 문제가 발생하게 됩니다.</p>
      <p class="lead">세레니끄에서는 모든 프로그램에 공통적으로 적용된 퓨어셀워터와 피부 고민별 트리트먼트 제품을 활용한 피부관리 프로그램으로 피부 고민의 해결점을 제시하며, 피부 전문 컨설턴트에 의한 1:1 맞춤 상담과 피부 관리 프로그램 처방으로 건강하고 젊은 피부로의 개선을 약속드립니다.</p>
      <div class="intro__links"><a class="text-link" href="history.html">세레니끄가 걸어온 길 %s</a></div>
    </div>
  </div>
</section>
<section class="section bg-cream">
  <div class="container">
    <div class="sec-head sec-head--center reveal">
      <span class="eyebrow eyebrow--center">Cellenique Characteristic</span>
      <h2 class="title">세레니끄 에스테틱의 <em>특별함</em></h2>
      <p class="lead">우수한 에스테틱 제품과 전문 에스테티션의 노하우를 바탕으로 피부관리를 제공하고, 개인의 피부 상태에 맞춘 홈케어 처방으로 주 1회 관리를 받아도 매일 관리를 받은 듯한 경험을 선사하는 새로운 개념의 에스테틱 샵입니다.</p>
    </div>
    <div class="features">%s</div>
  </div>
</section>
<section class="section">
  <div class="container">
    <div class="sec-head sec-head--center reveal">
      <span class="eyebrow eyebrow--center">Cellenique System</span>
      <h2 class="title">피부 진단에서 사후관리까지<br>철저한 <em>과학적 SYSTEM</em></h2>
    </div>
    <div class="steps">%s</div>
  </div>
</section>''' % (c.icon('arrow'), feats, steps)
    return render_subpage(c, seo_mod, 'about.html', inner)


def build_history(c, seo_mod):
    tl = ''.join(
        '<div class="tl reveal"><div class="tl__year">%s</div><div class="tl__body"><h3>%s</h3><p>%s</p></div></div>'
        % (E(h['year']), E(h['title']), E(h['summary']))
        for h in c.brand['history']
    )
    inner = '''
<section class="section">
  <div class="container">
    <div class="sec-head sec-head--center reveal">
      <span class="eyebrow eyebrow--center">Since 1988</span>
      <h2 class="title">세레니끄가 걸어온 <em>발자취</em>입니다.</h2>
      <p class="lead">항상 고객을 최우선으로 생각하겠습니다.</p>
    </div>
    <div class="timeline">%s</div>
  </div>
</section>''' % tl
    return render_subpage(c, seo_mod, 'history.html', inner)


def build_location(c, seo_mod):
    cfg = c.config
    hours_li = ''.join('<li><b>%s</b>%s</li>' % (E(a), E(b)) for a, b in cfg['hours'])
    contact_rows = []
    if c.feat('phoneConsultation'):
        contact_rows.append(f'<li><b>전화</b><a href="tel:{E(cfg["tel"])}">{E(cfg["tel"])}</a></li>')
    contact_rows.append(f'<li><b>이메일</b><a href="mailto:{E(cfg["email"])}">{E(cfg["email"])}</a></li>')

    inner = '''
<section class="section">
  <div class="container">
    <div class="sec-head sec-head--split reveal">
      <div><span class="eyebrow">Location</span><h2 class="title">%s<br><em>오시는 길</em></h2></div>
      <a class="btn btn--line" href="%s" target="_blank" rel="noopener">네이버 지도로 보기 %s</a>
    </div>
    <div class="map-wrap reveal"><iframe src="%s" loading="lazy" title="%s 지도" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
    <div class="loc-cards">
      <div class="loc-card reveal">%s<h3>매장 위치</h3><p>%s</p></div>
      <div class="loc-card reveal reveal-d1">%s<h3>운영 시간</h3><ul>%s</ul><p style="font-size:14px">%s</p></div>
      <div class="loc-card reveal reveal-d2">%s<h3>연락처</h3><ul>%s</ul></div>
    </div>
    <div class="reveal" style="margin-top:50px">%s</div>
  </div>
</section>''' % (
        E(cfg['name']),
        E(cfg['links']['naverMapSearch']),
        c.icon('arrow'),
        E(cfg['links']['googleMapEmbed']),
        E(cfg['name']),
        c.icon('location'),
        E(cfg['address']['full']),
        c.icon('clock'),
        hours_li,
        E(cfg['parking']),
        c.icon('phone'),
        ''.join(contact_rows),
        c.channel_btns(),
    )
    return render_subpage(c, seo_mod, 'location.html', inner)


def membership_tables_html(c):
    mem = c.ctx['events']['membership']
    tables_out = ''
    for tbl in mem['tables']:
        head = '<tr>' + ''.join(f'<th>{E(col)}</th>' for col in tbl['columns']) + '</tr>'
        body = ''.join(
            '<tr style="cursor:default"><td class="n">%s</td><td class="p">%s</td><td>%s</td><td>%s</td></tr>'
            % (E(r[0]), E(r[1]), E(r[2]), E(r[3]))
            for r in tbl['rows']
        )
        tables_out += (
            '<div><p style="font-weight:600;color:var(--ink)">%s</p>'
            '<div class="table-scroll"><table class="price-table price-table--membership" style="margin-top:12px">'
            '<thead>%s</thead><tbody>%s</tbody></table></div></div>'
            % (E(tbl['caption']), head, body)
        )
    sheet = mem.get('sheetImage', 'faq-1.jpg')
    return (
        tables_out
        + '<p style="font-size:14px">%s &nbsp;<a class="text-link" href="#" data-lightbox="assets/img/%s">원본 안내 이미지 보기 %s</a></p>'
        % (E(mem['footnote']), E(sheet), c.icon('zoom'))
    )


def build_faq(c, seo_mod):
    cfg = c.config
    normal_col_label = c.ctx['price_table_normal_label']

    def ptable():
        out = ''
        for s in c.subs_in('program'):
            f = s['file']
            d = c.ctx['programs_by_file'][f]
            out += (
                '<tr style="cursor:default"><td colspan="3" style="font-weight:700;color:var(--wine);background:var(--cream)">'
                '<a href="%s">%s →</a></td></tr>' % (f, E(d['title']))
            )
            for course in d['courses']:
                if len(d['cols']) > 1 and d['cols'][1] == '회원가':
                    out += (
                        '<tr style="cursor:default"><td>%s <small style="color:var(--taupe)">(%s)</small></td>'
                        '<td class="p"><del>%s</del></td><td class="p m">%s</td></tr>'
                        % (E(course['name']), E(course['time']), E(course['price'][0]), E(course['price'][1]))
                    )
                else:
                    packages = ''.join(
                        '<span>%s %s</span>' % (E(label), E(price))
                        for label, price in zip(d['cols'][1:], course['price'][1:])
                    )
                    out += (
                        '<tr style="cursor:default"><td>%s <small style="color:var(--taupe)">(%s)</small></td>'
                        '<td colspan="2" class="packages">%s</td></tr>'
                        % (E(course['name']), E(course['time']), packages)
                    )
        return (
            '<div class="table-scroll"><table class="price-table"><thead>'
            f'<tr><th>프로그램</th><th>{E(normal_col_label)}</th><th>회원가</th></tr>'
            f'</thead><tbody>{out}</tbody></table></div>'
        )

    items = ''
    for i, faq in enumerate(c.ctx['faq']):
        ex = ''
        if faq.get('extra') == 'membership':
            ex = membership_tables_html(c)
        elif faq.get('extra') == 'prices':
            ex = ptable() + '<p style="font-size:14px"><a class="text-link" href="programs.html">프로그램별 상세 안내 %s</a></p>' % c.icon('arrow')
        items += '''
      <div class="acc__item" data-faq-topic="%s">
        <button class="acc__q" type="button" aria-expanded="false"><span class="q">Q%02d</span><span>%s</span><span class="pm"></span></button>
        <div class="acc__a"><div><div class="acc__a-inner"><p>%s</p>%s</div></div></div>
      </div>''' % (E(faq['topic']), i + 1, E(faq['question']), E(faq['answer']), ex)

    contact_cards = []
    if c.feat('kakaoConsultation'):
        contact_cards.append('''      <a class="loc-card loc-card--link" href="%s" target="_blank" rel="noopener">
        %s<h3>카카오톡 1:1 상담</h3>
        <p>관리 추천, 가격, 이벤트 등 궁금한 점을 카톡으로 편하게 문의하세요.</p>
        <p><span class="text-link">카카오톡 상담 열기 %s</span></p>
      </a>''' % (E(cfg['links']['kakao']), c.icon('chat'), c.icon('arrow')))
    if c.feat('naverBooking'):
        contact_cards.append('''      <a class="loc-card loc-card--link" href="%s" target="_blank" rel="noopener">
        %s<h3>네이버 실시간 예약</h3>
        <p>원하시는 날짜와 시간대를 선택해 간편하게 예약하실 수 있습니다.</p>
        <p><span class="text-link">네이버 예약 바로가기 %s</span></p>
      </a>''' % (E(cfg['links']['booking']), c.icon('calendar'), c.icon('arrow')))
    if c.feat('phoneConsultation'):
        contact_cards.append('''      <div class="loc-card">
        %s<h3>전화 문의 · 매장 안내</h3>
        <p><b style="font-size:20px;color:var(--ink)"><a href="tel:%s">%s</a></b></p>
        <p style="font-size:14.5px">%s</p>
        <p><a class="text-link" href="location.html">오시는 길 · 주차 안내 %s</a></p>
      </div>''' % (c.icon('phone'), E(cfg['tel']), E(cfg['tel']), E(cfg['hoursSummary']), c.icon('arrow')))

    inner = '''
<section class="section--tight" id="contact">
  <div class="container">
    <div class="sec-head sec-head--center reveal">
      <span class="eyebrow eyebrow--center">Contact & Reservation</span>
      <h2 class="title">1:1 상담 및 예약 채널</h2>
      <p class="lead">편하신 방법으로 문의해 주시면 전문 컨설턴트가 친절히 안내해 드립니다.</p>
    </div>
    <div class="loc-cards reveal" style="margin-top:0">
%s
    </div>
  </div>
</section>
<section class="section bg-cream" id="faq-list">
  <div class="container">
    <div class="sec-head sec-head--split reveal">
      <div>
        <span class="eyebrow">Frequently Asked Questions</span>
        <h2 class="title">자주 묻는 <em>질문</em></h2>
        <p class="lead">질문을 클릭하시면 상세 답변이 펼쳐집니다.</p>
      </div>
      <div class="faq-filters" role="group" aria-label="질문 분류">
        <button type="button" class="is-on" data-faq-filter="all">전체</button>
        <button type="button" data-faq-filter="consult">상담 · 예약</button>
        <button type="button" data-faq-filter="price">멤버십 · 가격</button>
        <button type="button" data-faq-filter="guide">관리 · 이용안내</button>
      </div>
    </div>
    <div class="acc acc--card reveal">%s
    </div>
  </div>
</section>''' % ('\n'.join(contact_cards), items)
    return render_subpage(c, seo_mod, 'faq.html', inner)


def build_gallery(c, seo_mod):
    cfg = c.config
    gal = c.ctx['gallery']
    cards = [
        ('channel-blog.png', '블로그 채널', 'Naver Blog', gal['blogDesc'], cfg['links']['blog']),
        ('channel-youtube.svg', '유튜브 채널', 'YouTube', gal['youtubeDesc'], cfg['links']['youtube']),
        ('channel-instagram.png', '인스타그램', 'Instagram', gal['instagramDesc'], cfg['links']['insta']),
    ]
    html_cards = ''.join(
        '<a class="sns-card reveal reveal-d%d" href="%s" target="_blank" rel="noopener">'
        '<img src="assets/img/%s" %s loading="lazy" decoding="async" alt="">'
        '<h3>%s</h3><p class="en">%s</p><p>%s</p><span class="text-link">채널 바로가기 %s</span></a>'
        % (i + 1, E(u), img, c.img_wh(img), E(t), en, E(d), c.icon('arrow'))
        for i, (img, t, en, d, u) in enumerate(cards)
    )
    if c.feat('kakaoConsultation'):
        html_cards += (
            '<a class="sns-card reveal reveal-d4" href="%s" target="_blank" rel="noopener">'
            '<img src="assets/img/channel-kakao.png" %s loading="lazy" decoding="async" alt="">'
            '<h3>카카오톡 채널</h3><p class="en">Kakao Channel</p><p>%s</p>'
            '<span class="text-link">상담 시작하기 %s</span></a>'
            % (E(cfg['links']['kakao']), c.img_wh('channel-kakao.png'), E(gal['kakaoDesc']), c.icon('arrow'))
        )
    inner = comparison_gallery(c) + '''
<section class="section--tight" id="channels">
  <div class="container">
    <div class="sec-head sec-head--center reveal">
      <span class="eyebrow eyebrow--center">Follow Us</span>
      <h2 class="title">%s</h2>
    </div>
    <div class="sns-grid">%s</div>
  </div>
</section>''' % (E(gal['channelsTitle']), html_cards)
    return render_subpage(c, seo_mod, 'sns.html', inner)


def build_event(c, seo_mod):
    cfg = c.config
    ev = c.ctx['events']
    hero = ev['hero']
    mem = ev['membership']

    btns = []
    if c.feat('kakaoConsultation'):
        btns.append(
            f'<a class="ch-btn ch-btn--kakao" href="{E(cfg["links"]["kakao"])}" target="_blank" rel="noopener">'
            '<img src="assets/img/btn-kakao.png" width="82" height="82" decoding="async" alt="">이벤트 문의</a>'
        )
    if cfg['links'].get('insta'):
        btns.append(
            f'<a class="ch-btn ch-btn--store" href="{E(cfg["links"]["insta"])}" target="_blank" rel="noopener">'
            f'{c.icon("insta")}인스타그램</a>'
        )
    btns_html = '\n          '.join(btns)

    feats_html = ''
    for idx, b in enumerate(mem['benefits']):
        delay_cls = f' reveal-d{idx}' if idx > 0 else ''
        li_html = ''.join(f'<li>{c.icon("check")}{E(it)}</li>' for it in b['items'])
        feats_html += (
            f'      <div class="feature reveal{delay_cls}"><span class="feature__num">{E(b["num"])}</span>'
            f'<h3>{b["titleHtml"]}</h3><ul>{li_html}</ul></div>\n'
        )

    inner = '''
<section class="section" id="monthly-event">
  <div class="container">
    <div class="event-hero reveal">
      <img src="assets/img/%s" %s alt="%s" decoding="async">
      <div class="event-hero__body">
        <span class="eyebrow">%s</span>
        <h2 class="title">%s</h2>
        <p class="lead">%s</p>
        <div class="channel-btns">
          %s
        </div>
      </div>
    </div>
  </div>
</section>
<section class="section bg-cream" id="membership-benefit">
  <div class="container">
    <div class="sec-head sec-head--center reveal"><span class="eyebrow eyebrow--center">Membership Benefit</span><h2 class="title">멤버십 회원 <em>상시 혜택</em></h2></div>
    <div class="features">
%s    </div>
    <div class="acc acc--card reveal" style="margin-top:36px">
      <div class="acc__item">
        <button class="acc__q" type="button" aria-expanded="false"><span class="q q--guide">GUIDE</span><span>멤버십 등급별 상세 적립 · 혜택표 보기</span><span class="pm"></span></button>
        <div class="acc__a"><div><div class="acc__a-inner">%s</div></div></div>
      </div>
    </div>
  </div>
</section>''' % (
        hero['image'],
        c.img_wh(hero['image']),
        E(hero['alt']),
        E(hero['eyebrow']),
        hero['titleHtml'],
        E(hero['lead']),
        btns_html,
        feats_html,
        membership_tables_html(c),
    )
    return render_subpage(c, seo_mod, 'event.html', inner)
