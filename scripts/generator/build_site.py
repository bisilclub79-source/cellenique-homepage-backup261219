#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cellenique Multi-Branch Static Site Builder.

Usage:
  python3 scripts/build/build_site.py --all
  python3 scripts/build/build_site.py --branch sanbon
  python3 scripts/build/build_site.py --branch bangbae
"""
import argparse
import copy
import json
import pathlib
import shutil
import sys

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from templates.components.common import ComponentContext
from templates.pages import pages as page_tpl
from scripts.generator import seo_builder

COMMON_DIR = ROOT_DIR / 'common'
BRANCHES_DIR = ROOT_DIR / 'branches'
DIST_DIR = ROOT_DIR / 'dist'

REQUIRED_CONFIG_FIELDS = [
    'branchId', 'name', 'shortName', 'enName', 'logoBranch',
    'heroBadge', 'heroSubHtml', 'brandHubEyebrow', 'locationHubDesc',
    'domain', 'hostingSiteId', 'tel', 'internationalTel', 'email',
    'address', 'geo', 'hours', 'hoursSummary', 'openingHoursSpec',
    'parking', 'links',
]
REQUIRED_LINK_FIELDS = ['booking', 'kakao', 'blog', 'youtube', 'insta', 'googleMapEmbed', 'naverMapSearch']
REQUIRED_ADDR_FIELDS = ['full', 'region', 'locality', 'street', 'postalCode']


def load_json(path, required=True):
    if not path.exists():
        if required:
            raise FileNotFoundError(f'Missing required data file: {path}')
        return {}
    return json.loads(path.read_text(encoding='utf-8'))


def format_price_value(val):
    """Accept either integer KRW (e.g. 70000 -> '7만원', 195000 -> '19.5만원') or display string ('7만원')."""
    if isinstance(val, int):
        man = val / 10000.0
        if man.is_integer():
            return f'{int(man)}만원'
        return f'{man:g}만원'
    s = str(val or '').strip()
    if not s:
        raise ValueError('Empty price value')
    return s


def validate_required_branch_config(branch_id, cfg):
    for field in REQUIRED_CONFIG_FIELDS:
        if field not in cfg or cfg[field] in (None, '', [], {}):
            raise ValueError(f'[{branch_id}] Required config field missing or empty: {field}')
    if cfg['branchId'] != branch_id:
        raise ValueError(f"[{branch_id}] config.branchId={cfg['branchId']!r} does not match folder name")
    for af in REQUIRED_ADDR_FIELDS:
        if not cfg['address'].get(af):
            raise ValueError(f'[{branch_id}] Required address.{af} missing')
    if cfg['geo'].get('latitude') is None or cfg['geo'].get('longitude') is None:
        raise ValueError(f'[{branch_id}] Required geo coordinates missing')
    for lf in REQUIRED_LINK_FIELDS:
        if not cfg['links'].get(lf):
            raise ValueError(f'[{branch_id}] Required links.{lf} missing')


def apply_placeholders(text, cfg):
    if not isinstance(text, str):
        return text
    return (
        text
        .replace('{siteName}', cfg['name'])
        .replace('{shortName}', cfg['shortName'])
        .replace('{tel}', cfg['tel'])
    )


def merge_branch_context(branch_id):
    bdir = BRANCHES_DIR / branch_id
    if not bdir.is_dir():
        raise FileNotFoundError(f'Branch directory not found: {bdir}')

    brand = load_json(COMMON_DIR / 'data/brand.json')
    common_programs = load_json(COMMON_DIR / 'data/programs.json')
    common_products = load_json(COMMON_DIR / 'data/products.json')
    common_gallery = load_json(COMMON_DIR / 'data/gallery.json')
    common_faq = load_json(COMMON_DIR / 'data/faq.json')

    config = load_json(bdir / 'config.json')
    validate_required_branch_config(branch_id, config)

    features = load_json(bdir / 'features.json')
    prices_cfg = load_json(bdir / 'prices.json')
    branch_prog_overrides = load_json(bdir / 'programs.json', required=False)
    branch_prod_overrides = load_json(bdir / 'products.json', required=False)
    events_cfg = load_json(bdir / 'events.json')
    gallery_cfg = load_json(bdir / 'gallery.json')
    faq_cfg = load_json(bdir / 'faq.json', required=False)
    seo_cfg = load_json(bdir / 'seo.json')

    def feat_on(flag_name):
        if not flag_name:
            return True
        return bool(features.get(flag_name, True))

    # Photo alt with branch overrides
    photo_alt = {
        k: apply_placeholders(v, config)
        for k, v in brand['photoAlt'].items()
    }
    for k, v in (config.get('photoAlt') or {}).items():
        photo_alt[k] = apply_placeholders(v, config)

    image_dimensions = dict(brand['imageDimensions'])
    for k, v in (config.get('imageDimensions') or {}).items():
        image_dimensions[k] = v

    # Hero slides (common + optional branch config.heroSlides override by id)
    hero_slides = copy.deepcopy(brand['heroSlides'])
    branch_slides = {s['id']: s for s in (config.get('heroSlides') or []) if isinstance(s, dict) and 'id' in s}
    merged_slides = []
    for s in hero_slides:
        ov = branch_slides.pop(s['id'], None)
        if ov:
            s.update(ov)
        if not s.get('enabled', True):
            continue
        s['alt'] = apply_placeholders(s.get('alt') or photo_alt.get(s['image'], ''), config)
        merged_slides.append(s)
    for extra_s in branch_slides.values():
        if extra_s.get('enabled', True):
            extra_s['alt'] = apply_placeholders(extra_s.get('alt', ''), config)
            merged_slides.append(extra_s)

    hero_title_html = config.get('heroTitleHtml') or brand['heroTitleHtml']

    # Categories & Subpages filtered by feature flags
    active_subpages = []
    for sub in copy.deepcopy(brand['subpages']):
        if not feat_on(sub.get('featureFlag')):
            continue
        active_subpages.append(sub)

    # Dynamic homeHint for 'program' & 'gallery' when sub-features toggle off
    prog_hint_parts = ['얼굴', '바디', '종합']
    if feat_on('slimmingCare'):
        prog_hint_parts.append('슬리밍')
    if feat_on('maternityCare'):
        prog_hint_parts.append('산전산후')
    if feat_on('weddingCare'):
        prog_hint_parts.append('웨딩')

    active_categories = []
    for cat in copy.deepcopy(brand['categories']):
        if not feat_on(cat.get('featureFlag')):
            continue
        cat['homeDesc'] = apply_placeholders(cat['homeDesc'], config)
        if cat['id'] == 'program':
            cat['homeHint'] = ' · '.join(prog_hint_parts)
        elif cat['id'] == 'gallery' and not feat_on('slimmingCare'):
            cat['homeHint'] = '피부 관리 · 공식 채널'
        active_categories.append(cat)

    # Merge Programs (common -> branch programs.json override -> branch prices.json)
    merged_programs = {}
    branch_prices_map = prices_cfg.get('programs') or {}

    all_prog_ids = list(common_programs.keys()) + [
        k for k in branch_prog_overrides.keys() if k not in common_programs
    ]

    for pid in all_prog_ids:
        base_prog = copy.deepcopy(common_programs.get(pid, {}))
        ov_prog = copy.deepcopy(branch_prog_overrides.get(pid, {}))
        if ov_prog.get('enabled') is False:
            continue
        fflag = ov_prog.get('featureFlag', base_prog.get('featureFlag'))
        if not feat_on(fflag):
            continue

        ov_courses = ov_prog.pop('courses', {})
        base_prog.update(ov_prog)

        if pid not in branch_prices_map:
            raise ValueError(f'[{branch_id}] Missing program price config in prices.json for program id={pid!r}')
        p_price_cfg = branch_prices_map[pid]
        for req_pf in ('from', 'cols', 'courses'):
            if not p_price_cfg.get(req_pf):
                raise ValueError(f'[{branch_id}] Missing prices.json programs.{pid}.{req_pf}')

        cols = list(p_price_cfg['cols'])
        has_membership = len(cols) > 1 and cols[1] == '회원가'
        course_prices = p_price_cfg['courses']

        final_courses = []
        seen_cids = set()
        for c in base_prog.get('courses', []):
            cid = c['id']
            seen_cids.add(cid)
            c_ov = ov_courses.get(cid, {}) if isinstance(ov_courses, dict) else {}
            c.update(c_ov)
            if not c.get('enabled', True):
                continue
            if cid not in course_prices:
                raise ValueError(f'[{branch_id}] Missing course price in prices.json for {pid}.{cid}')
            cp = course_prices[cid]
            if 'prices' in cp:
                price_list = [format_price_value(v) for v in cp['prices']]
            elif has_membership:
                if 'normalPrice' not in cp or 'memberPrice' not in cp:
                    raise ValueError(f'[{branch_id}] Course {pid}.{cid} requires normalPrice & memberPrice')
                price_list = [format_price_value(cp['normalPrice']), format_price_value(cp['memberPrice'])]
            else:
                raise ValueError(f'[{branch_id}] Course {pid}.{cid} requires prices array matching cols={cols}')
            if len(price_list) != len(cols):
                raise ValueError(f'[{branch_id}] Course {pid}.{cid} price count {len(price_list)} != cols {len(cols)}')
            c['price'] = price_list
            final_courses.append(c)

        # Support branch-added custom courses by ID
        if isinstance(ov_courses, dict):
            for cid, c_ov in ov_courses.items():
                if cid in seen_cids or not c_ov.get('enabled', True):
                    continue
                new_c = copy.deepcopy(c_ov)
                new_c['id'] = cid
                if cid not in course_prices:
                    raise ValueError(f'[{branch_id}] Missing course price for custom course {pid}.{cid}')
                cp = course_prices[cid]
                if 'prices' in cp:
                    new_c['price'] = [format_price_value(v) for v in cp['prices']]
                else:
                    new_c['price'] = [format_price_value(cp['normalPrice']), format_price_value(cp['memberPrice'])]
                final_courses.append(new_c)

        if not final_courses:
            continue

        base_prog['from'] = p_price_cfg['from']
        base_prog['cols'] = cols
        base_prog['subLabel'] = p_price_cfg.get('subLabel', '1회 ')
        base_prog['courses'] = final_courses
        merged_programs[pid] = base_prog

        # Ensure custom branch program appears in subpages if newly added
        if not any(s['file'] == base_prog['file'] for s in active_subpages):
            active_subpages.append({
                'id': f'program-{pid}',
                'file': base_prog['file'],
                'category': 'program',
                'ko': base_prog['title'],
                'en': base_prog['en'],
                'icon': base_prog.get('icon', 'face'),
                'hero': base_prog.get('hero', 'prog2-face.webp'),
                'featureFlag': None,
            })

    # Filter active_subpages if a program was disabled in branch programs.json
    active_prog_files = {p['file'] for p in merged_programs.values()}
    active_subpages = [
        s for s in active_subpages
        if s['category'] != 'program' or s['file'] in active_prog_files
    ]

    # Merge Products (common -> optional branch products.json override by line & item id)
    merged_products = {}
    if feat_on('homecare'):
        for lid, base_line in copy.deepcopy(common_products).items():
            ov_line = copy.deepcopy(branch_prod_overrides.get(lid, {}))
            if ov_line.get('enabled') is False:
                continue
            ov_items = ov_line.pop('items', {})
            base_line.update(ov_line)
            items = []
            for it in base_line['items']:
                if isinstance(ov_items, dict) and it['id'] in ov_items:
                    it.update(ov_items[it['id']])
                if it.get('enabled', True):
                    items.append(it)
            base_line['items'] = items
            merged_products[lid] = base_line

    # Merge Gallery (ID-based overrides + optional branch extra items)
    def merge_gallery_group(common_list, branch_group_cfg):
        ov_map = branch_group_cfg if isinstance(branch_group_cfg, dict) else {}
        out = []
        seen = set()
        for item in copy.deepcopy(common_list):
            seen.add(item['id'])
            if item['id'] in ov_map:
                item.update(ov_map[item['id']])
            if item.get('enabled', True):
                out.append(item)
        for gid, extra in ov_map.items():
            if gid not in seen and isinstance(extra, dict) and extra.get('enabled', True):
                item = copy.deepcopy(extra)
                item['id'] = gid
                out.append(item)
        return out

    merged_gallery = {
        'disclaimer': gallery_cfg.get('disclaimer') or common_gallery.get('disclaimer', ''),
        'channelsTitle': gallery_cfg['channelsTitle'],
        'blogDesc': gallery_cfg['blogDesc'],
        'youtubeDesc': gallery_cfg['youtubeDesc'],
        'instagramDesc': gallery_cfg['instagramDesc'],
        'kakaoDesc': gallery_cfg['kakaoDesc'],
        'skin': merge_gallery_group(common_gallery['skin'], gallery_cfg.get('skin')),
        'slim': merge_gallery_group(common_gallery['slim'], gallery_cfg.get('slim')),
    }

    # Merge FAQ (ID-based overrides + placeholders + branch extra items)
    faq_overrides = (faq_cfg or {}).get('overrides') or {}
    faq_extra = (faq_cfg or {}).get('extra') or []
    merged_faq = []
    for item in copy.deepcopy(common_faq):
        if item['id'] in faq_overrides:
            item.update(faq_overrides[item['id']])
        if not item.get('enabled', True):
            continue
        if not feat_on(item.get('featureFlag')):
            continue
        item['question'] = apply_placeholders(item['question'], config)
        item['answer'] = apply_placeholders(item['answer'], config)
        merged_faq.append(item)
    for extra_item in copy.deepcopy(faq_extra):
        if not extra_item.get('enabled', True):
            continue
        extra_item['question'] = apply_placeholders(extra_item['question'], config)
        extra_item['answer'] = apply_placeholders(extra_item['answer'], config)
        merged_faq.append(extra_item)

    # Page lookup table
    page_info = {}
    for cat in active_categories:
        page_info[cat['file']] = {
            'cat': cat['id'],
            'ko': cat['ko'],
            'en': cat['en'],
            'icon': cat['icon'],
            'hero': cat['hero'],
            'is_hub': True,
        }
    for sub in active_subpages:
        page_info[sub['file']] = {
            'cat': sub['category'],
            'ko': sub['ko'],
            'en': sub['en'],
            'icon': sub['icon'],
            'hero': sub['hero'],
            'is_hub': False,
        }

    return {
        'branch_id': branch_id,
        'branch_dir': bdir,
        'brand': brand,
        'config': config,
        'features': features,
        'categories': active_categories,
        'subpages': active_subpages,
        'page_info': page_info,
        'photo_alt': photo_alt,
        'image_dimensions': image_dimensions,
        'hero_slides': merged_slides,
        'hero_title_html': hero_title_html,
        'programs': merged_programs,
        'programs_by_file': {p['file']: p for p in merged_programs.values()},
        'price_table_normal_label': prices_cfg.get('priceTableNormalLabel', '1회 이용가'),
        'products': merged_products,
        'products_by_file': {p['file']: p for p in merged_products.values()},
        'events': events_cfg,
        'gallery': merged_gallery,
        'faq': merged_faq,
        'seo': seo_cfg,
    }


def load_custom_page_override(bdir, page_file):
    """Support branch-specific full-page content overrides in branches/<branch>/pages/<stem>.{json,html}."""
    pages_dir = bdir / 'pages'
    if not pages_dir.is_dir():
        return None
    stem = pathlib.Path(page_file).stem
    json_path = pages_dir / f'{stem}.json'
    html_path = pages_dir / f'{stem}.html'
    if json_path.exists():
        meta = load_json(json_path)
        if meta.get('enabled') is False:
            return None
        if 'htmlFile' in meta:
            meta['html'] = (pages_dir / meta['htmlFile']).read_text(encoding='utf-8')
        return meta
    if html_path.exists():
        return {'html': html_path.read_text(encoding='utf-8')}
    return None


def copy_branch_assets(ctx, out_dir):
    assets_dir = out_dir / 'assets'
    (assets_dir / 'css').mkdir(parents=True, exist_ok=True)
    (assets_dir / 'js').mkdir(parents=True, exist_ok=True)
    (assets_dir / 'i18n').mkdir(parents=True, exist_ok=True)
    (assets_dir / 'img').mkdir(parents=True, exist_ok=True)

    # 1. CSS & JS
    shutil.copy2(COMMON_DIR / 'css/style.css', assets_dir / 'css/style.css')
    shutil.copy2(COMMON_DIR / 'js/main.js', assets_dir / 'js/main.js')
    shutil.copy2(COMMON_DIR / 'js/analytics.js', assets_dir / 'js/analytics.js')

    # 2. Translations (common + optional branch translation overrides)
    branch_trans_dir = ctx['branch_dir'] / 'translations'
    cfg = ctx['config']
    prog_subs = [s for s in ctx['subpages'] if s.get('category') == 'program']
    prog_cat = next((c for c in ctx['categories'] if c['id'] == 'program'), None)
    hint_ko = prog_cat['homeHint'] if prog_cat else ''
    lead_ko = f"{cfg['name']}의 얼굴관리, 아로마 바디, 슬리밍과 웨딩케어 등 {len(prog_subs)}개 분야에서 코스별 가격과 관리 순서를 비교해 보세요."
    hint_parts_map = {
        '얼굴': {'en': 'Face', 'ja': 'フェイシャル', 'zh': '面部', 'es': 'Facial'},
        '바디': {'en': 'Body', 'ja': 'ボディ', 'zh': '身体', 'es': 'Corporal'},
        '종합': {'en': 'Total', 'ja': '総合', 'zh': '综合', 'es': 'Integral'},
        '슬리밍': {'en': 'Slimming', 'ja': 'スリミング', 'zh': '纤体', 'es': 'Reductor'},
        '산전산후': {'en': 'Maternity', 'ja': 'マタニティ', 'zh': '孕产', 'es': 'Maternidad'},
        '웨딩': {'en': 'Wedding', 'ja': 'ウェディング', 'zh': '新娘', 'es': 'Bodas'},
    }

    for lang in ('en', 'ja', 'zh', 'es'):
        base_t = load_json(COMMON_DIR / f'translations/{lang}.json')
        ov_t = load_json(branch_trans_dir / f'{lang}.json', required=False)
        base_t.update(ov_t)
        if hint_ko and hint_ko not in base_t:
            sep = '・' if lang == 'ja' else ' · '
            base_t[hint_ko] = sep.join(hint_parts_map.get(p, {}).get(lang, p) for p in hint_ko.split(' · '))
        if lead_ko not in base_t:
            bname_t = base_t.get(cfg['name'], cfg.get('nameEn', cfg['name']))
            n_prog = len(prog_subs)
            if lang == 'en':
                base_t[lead_ko] = f'Compare course prices and treatment steps across {n_prog} categories at {bname_t}.'
            elif lang == 'ja':
                base_t[lead_ko] = f'{bname_t}の{n_prog}分野でコース別料金と施術の流れを比較してご覧ください。'
            elif lang == 'zh':
                base_t[lead_ko] = f'在{bname_t}的{n_prog}大护理领域中对比各课程价格与护理流程。'
            elif lang == 'es':
                base_t[lead_ko] = f'Compare precios y pasos de cada curso en las {n_prog} categorías de {bname_t}.'
        if '피부 관리 · 공식 채널' not in base_t:
            base_t['피부 관리 · 공식 채널'] = {
                'en': 'Skin Care · Official Channels',
                'ja': '肌管理・公式チャンネル',
                'zh': '皮肤管理 · 官方频道',
                'es': 'Cuidado Facial · Canales Oficiales',
            }[lang]
        (assets_dir / f'i18n/{lang}.json').write_text(
            json.dumps(base_t, ensure_ascii=False, indent=2) + '\n',
            encoding='utf-8',
        )

    # 3. Images: flatten semantic buckets (hero, programs, products, gallery, icons) into assets/img/,
    # preserve flags/ and share/ subdirectories, then overlay branches/<branch>/images/ overrides!
    flat_buckets = ('hero', 'programs', 'products', 'gallery', 'icons')
    for bucket in flat_buckets:
        bpath = COMMON_DIR / 'images' / bucket
        if bpath.is_dir():
            for f in bpath.iterdir():
                if f.is_file():
                    shutil.copy2(f, assets_dir / 'img' / f.name)

    for preserved in ('flags', 'share'):
        src_sub = COMMON_DIR / 'images' / preserved
        if src_sub.is_dir():
            dst_sub = assets_dir / 'img' / preserved
            dst_sub.mkdir(parents=True, exist_ok=True)
            for f in src_sub.iterdir():
                if f.is_file():
                    shutil.copy2(f, dst_sub / f.name)

    # Also copy any direct files in common/images/
    for f in (COMMON_DIR / 'images').iterdir():
        if f.is_file():
            shutil.copy2(f, assets_dir / 'img' / f.name)

    # Overlay branch-specific image overrides
    br_img_dir = ctx['branch_dir'] / 'images'
    if br_img_dir.is_dir():
        for f in br_img_dir.rglob('*'):
            if not f.is_file() or f.name.startswith('.'):
                continue
            rel = f.relative_to(br_img_dir)
            if len(rel.parts) == 2 and rel.parts[0] in flat_buckets:
                target = assets_dir / 'img' / rel.name
            else:
                target = assets_dir / 'img' / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, target)


def build_branch(branch_id):
    ctx = merge_branch_context(branch_id)
    c = ComponentContext(ctx)

    rendered = {}

    def render_or_override(page_file, default_builder, is_home=False):
        custom = load_custom_page_override(ctx['branch_dir'], page_file)
        if custom and 'html' in custom:
            if is_home:
                return page_tpl.render_layout(c, seo_builder, page_file, custom['html'], is_home=True, custom_page=custom)
            return page_tpl.render_subpage(c, seo_builder, page_file, custom['html'], title=custom.get('heading'), custom_page=custom)
        return default_builder()

    # Verify required SEO entries exist for all active pages
    seo_pages = ctx['seo'].get('pages') or {}

    def require_seo(page_file):
        key = page_file[:-5]
        if key not in seo_pages or not seo_pages[key].get('title') or not seo_pages[key].get('description'):
            raise ValueError(f'[{branch_id}] Missing SEO title/description in seo.json for page {key!r}')

    require_seo('index.html')
    rendered['index.html'] = render_or_override('index.html', lambda: page_tpl.build_home(c, seo_builder), is_home=True)

    for fixed_file, builder in [
        ('brand.html', lambda: page_tpl.build_brand_hub(c, seo_builder)),
        ('programs.html', lambda: page_tpl.build_programs_hub(c, seo_builder)),
        ('about.html', lambda: page_tpl.build_about(c, seo_builder)),
        ('history.html', lambda: page_tpl.build_history(c, seo_builder)),
        ('location.html', lambda: page_tpl.build_location(c, seo_builder)),
        ('faq.html', lambda: page_tpl.build_faq(c, seo_builder)),
    ]:
        require_seo(fixed_file)
        rendered[fixed_file] = render_or_override(fixed_file, builder)

    if c.feat('homecare'):
        require_seo('homecare.html')
        rendered['homecare.html'] = render_or_override('homecare.html', lambda: page_tpl.build_homecare_hub(c, seo_builder))

    if c.feat('gallery'):
        require_seo('sns.html')
        rendered['sns.html'] = render_or_override('sns.html', lambda: page_tpl.build_gallery(c, seo_builder))

    if c.feat('events'):
        require_seo('event.html')
        rendered['event.html'] = render_or_override('event.html', lambda: page_tpl.build_event(c, seo_builder))

    for p in ctx['programs'].values():
        pf = p['file']
        require_seo(pf)
        rendered[pf] = render_or_override(pf, lambda pf=pf: page_tpl.build_program(c, seo_builder, pf))

    if c.feat('homecare'):
        for line in ctx['products'].values():
            lf = line['file']
            require_seo(lf)
            rendered[lf] = render_or_override(lf, lambda lf=lf: page_tpl.build_homecare(c, seo_builder, lf))

    # Also support any branch-only custom standalone pages in branches/<branch>/pages/*.json
    pages_dir = ctx['branch_dir'] / 'pages'
    if pages_dir.is_dir():
        for jp in sorted(pages_dir.glob('*.json')):
            pf = f'{jp.stem}.html'
            if pf in rendered:
                continue
            custom = load_custom_page_override(ctx['branch_dir'], pf)
            if not custom or not custom.get('html'):
                continue
            cat_id = custom.get('category', 'event')
            if not any(cat['id'] == cat_id for cat in ctx['categories']):
                cat_id = ctx['categories'][0]['id']
            ctx['page_info'][pf] = {
                'cat': cat_id,
                'ko': custom.get('heading', jp.stem),
                'en': custom.get('en', 'Special'),
                'icon': custom.get('icon', 'event'),
                'hero': custom.get('hero', 'hero3.webp'),
                'is_hub': False,
            }
            rendered[pf] = page_tpl.render_subpage(
                c, seo_builder, pf, custom['html'], title=custom.get('heading'), custom_page=custom
            )

    # Write exclusively to dist/<branch_id>/ without touching other branches!
    out_dir = DIST_DIR / branch_id
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for fname, html_src in rendered.items():
        (out_dir / fname).write_text(html_src, encoding='utf-8')

    # Generate 404.html (noindex, nofollow)
    (out_dir / '404.html').write_text(
        seo_builder.build_404_html(rendered['index.html'], ctx['config']['name']),
        encoding='utf-8',
    )

    # Generate sitemap.xml & robots.txt
    seo_builder.write_discovery_files(out_dir, ctx['config'], list(rendered.keys()))

    # Copy common + branch assets
    copy_branch_assets(ctx, out_dir)

    print(f"[{branch_id}] Built {len(rendered)} public pages + 404.html + sitemap.xml + robots.txt -> dist/{branch_id}/")
    return out_dir


def discover_branches():
    preferred = ['sanbon', 'bangbae']
    found = [
        p.name for p in sorted(BRANCHES_DIR.iterdir())
        if p.is_dir() and (p / 'config.json').exists()
    ]
    ordered = [b for b in preferred if b in found] + [b for b in found if b not in preferred]
    return ordered


def main(argv=None):
    parser = argparse.ArgumentParser(description='Build Cellenique multi-branch static websites.')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--all', action='store_true', help='Build all configured branches (default)')
    group.add_argument('--branch', type=str, help='Build only a single branch (e.g. sanbon or bangbae)')
    args = parser.parse_args(argv)

    available = discover_branches()
    if args.branch:
        if args.branch not in available:
            raise SystemExit(f"Unknown branch {args.branch!r}. Available branches: {', '.join(available)}")
        targets = [args.branch]
    else:
        targets = available

    for br in targets:
        build_branch(br)


if __name__ == '__main__':
    main()
