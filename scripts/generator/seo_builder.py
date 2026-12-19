# -*- coding: utf-8 -*-
"""Branch-isolated SEO metadata, canonical URLs, Schema.org JSON-LD, sitemap.xml, robots.txt, and 404.html."""
import json
import os
import re
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

PAGE_TYPE_MAP = {
    'brand.html': 'CollectionPage',
    'programs.html': 'CollectionPage',
    'homecare.html': 'CollectionPage',
    'sns.html': 'CollectionPage',
    'about.html': 'AboutPage',
    'history.html': 'AboutPage',
    'location.html': 'ContactPage',
    'faq.html': 'FAQPage',
}


def resolve_origin(config):
    """Resolve branch canonical origin strictly from branch config (or branch-prefixed env override)."""
    branch_upper = config['branchId'].upper()
    env_override = os.getenv(f'{branch_upper}_SITE_URL', '').strip()
    origin = (env_override or config['domain']).strip().rstrip('/')
    if not re.fullmatch(r'https://(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}', origin):
        raise ValueError(f"[{config['branchId']}] Invalid canonical HTTPS domain: {origin!r}")
    if origin.endswith('.web.app') or origin.endswith('.firebaseapp.com'):
        raise ValueError(f"[{config['branchId']}] Canonical domain must not be a Firebase default domain: {origin!r}")
    return origin


def resolve_analytics(config):
    """Resolve per-branch GA4 and search console verification tokens."""
    branch_upper = config['branchId'].upper()
    ana = config.get('analytics') or {}
    ga4 = (os.getenv(f'{branch_upper}_GA4_ID') or ana.get('ga4Id') or '').strip()
    if ga4 and not re.fullmatch(r'G-[A-Z0-9]+', ga4):
        raise ValueError(f"[{config['branchId']}] Invalid GA4_ID: {ga4!r}")
    gsc = (os.getenv(f'{branch_upper}_GOOGLE_SITE_VERIFICATION') or ana.get('googleSiteVerification') or '').strip()
    naver = (os.getenv(f'{branch_upper}_NAVER_SITE_VERIFICATION') or ana.get('naverSiteVerification') or '').strip()
    return ga4, gsc, naver


def canonical_url(origin, page_file):
    path = '' if page_file == 'index.html' else page_file
    return f'{origin}/{path}'


def parse_krw(price_val):
    if isinstance(price_val, int):
        return price_val
    m = re.fullmatch(r'\s*([0-9,]+(?:\.[0-9]+)?)만원\s*', str(price_val or ''))
    if not m:
        return None
    return int(round(float(m.group(1).replace(',', '')) * 10000))


def build_metadata(*, cur, ctx, title, description, image, image_alt=None, breadcrumbs=None, program=None, faqs=None):
    cfg = ctx['config']
    seo_cfg = ctx['seo']
    origin = resolve_origin(cfg)
    ga4_id, gsc_token, naver_token = resolve_analytics(cfg)

    canonical = canonical_url(origin, cur)
    share_stem = Path(image).stem
    share_rel = f'assets/img/share/{share_stem}.jpg'
    photo = f'{origin}/{share_rel}'
    logo_url = f'{origin}/assets/img/logo.jpg'
    og_alt = image_alt or title

    links = cfg['links']
    same_as = [links[k] for k in ('blog', 'insta', 'youtube', 'kakao', 'booking') if links.get(k)]

    addr = cfg['address']
    geo = cfg['geo']

    salon = {
        '@type': 'BeautySalon',
        '@id': f'{origin}/#salon',
        'name': cfg['name'],
        'alternateName': cfg['enName'],
        'url': f'{origin}/',
        'logo': {
            '@type': 'ImageObject',
            'url': logo_url,
            'width': 1024,
            'height': 346,
        },
        'image': [
            f'{origin}/assets/img/share/hero1.jpg',
            f'{origin}/assets/img/share/hero2.jpg',
            f'{origin}/assets/img/share/prog2-face.jpg',
        ],
        'telephone': cfg['internationalTel'],
        'email': cfg['email'],
        'priceRange': seo_cfg.get('priceRange', '₩₩-₩₩₩'),
        'address': {
            '@type': 'PostalAddress',
            'addressCountry': 'KR',
            'addressRegion': addr['region'],
            'addressLocality': addr['locality'],
            'streetAddress': addr['street'],
            'postalCode': addr['postalCode'],
        },
        'geo': {
            '@type': 'GeoCoordinates',
            'latitude': geo['latitude'],
            'longitude': geo['longitude'],
        },
        'areaServed': seo_cfg.get('areaServed', []),
        'amenityFeature': seo_cfg.get('amenityFeature', []),
        'sameAs': same_as,
        'openingHoursSpecification': [
            {
                '@type': 'OpeningHoursSpecification',
                'dayOfWeek': [f'https://schema.org/{d}' for d in spec['days']],
                'opens': spec['opens'],
                'closes': spec['closes'],
            }
            for spec in cfg['openingHoursSpec']
        ],
    }

    if program:
        offers = []
        for c in program['courses']:
            krw = parse_krw(c['price'][1] if len(c['price']) > 1 else c['price'][0])
            offer = {
                '@type': 'Offer',
                'itemOffered': {
                    '@type': 'Service',
                    'name': f"{program['title']} - {c['name']}",
                    'description': c['rec'],
                    'provider': {'@id': salon['@id']},
                },
                'priceCurrency': 'KRW',
                'url': canonical,
            }
            if krw is not None:
                offer['price'] = krw
            offers.append(offer)
        salon['hasOfferCatalog'] = {
            '@type': 'OfferCatalog',
            'name': f"{cfg['name']} {program['title']}",
            'itemListElement': offers,
        }
    else:
        active_programs = [
            (p['title'], p['file'])
            for p in ctx['programs'].values()
        ]
        salon['hasOfferCatalog'] = {
            '@type': 'OfferCatalog',
            'name': f"{cfg['name']} 관리 프로그램",
            'itemListElement': [
                {
                    '@type': 'Offer',
                    'itemOffered': {
                        '@type': 'Service',
                        'name': prog_name,
                        'url': canonical_url(origin, prog_file),
                    },
                }
                for prog_name, prog_file in active_programs
            ],
        }

    webpage = {
        '@type': PAGE_TYPE_MAP.get(cur, 'WebPage'),
        '@id': f'{canonical}#webpage',
        'url': canonical,
        'name': title,
        'inLanguage': 'ko-KR',
        'description': description,
        'isPartOf': {
            '@type': 'WebSite',
            '@id': f'{origin}/#website',
            'url': f'{origin}/',
            'name': cfg['name'],
        },
        'about': {'@id': salon['@id']},
        'primaryImageOfPage': {
            '@type': 'ImageObject',
            'url': photo,
            'width': 1200,
            'height': 630,
        },
    }

    graph_nodes = [salon, webpage]

    if breadcrumbs:
        crumb_id = f'{canonical}#breadcrumb'
        webpage['breadcrumb'] = {'@id': crumb_id}
        graph_nodes.append({
            '@type': 'BreadcrumbList',
            '@id': crumb_id,
            'itemListElement': [
                {
                    '@type': 'ListItem',
                    'position': pos,
                    'name': label,
                    'item': canonical_url(origin, target),
                }
                for pos, (label, target) in enumerate(breadcrumbs, 1)
            ],
        })

    if faqs and cur == 'faq.html':
        webpage['mainEntity'] = [
            {
                '@type': 'Question',
                'name': item['question'],
                'acceptedAnswer': {
                    '@type': 'Answer',
                    'text': item['answer'],
                },
            }
            for item in faqs
        ]

    graph = {'@context': 'https://schema.org', '@graph': graph_nodes}

    noindex_preview = os.getenv('PREVIEW_NOINDEX', '').strip() == '1'
    robots_content = 'noindex, nofollow' if noindex_preview else 'index, follow, max-image-preview:large'

    tags = [
        f'<link data-seo rel="canonical" href="{canonical}">',
        f'<meta data-seo name="robots" content="{robots_content}">',
    ]

    if gsc_token:
        tags.append(f'<meta name="google-site-verification" content="{escape(gsc_token)}">')
    if naver_token:
        tags.append(f'<meta name="naver-site-verification" content="{escape(naver_token)}">')
    if ga4_id and not noindex_preview:
        tags.append(f'<meta name="ga4-id" content="{escape(ga4_id)}">')

    fields = {
        'og:type': 'website',
        'og:locale': 'ko_KR',
        'og:site_name': cfg['name'],
        'og:title': title,
        'og:description': description,
        'og:url': canonical,
        'og:image': photo,
        'og:image:type': 'image/jpeg',
        'og:image:width': '1200',
        'og:image:height': '630',
        'og:image:alt': og_alt,
        'twitter:card': 'summary_large_image',
        'twitter:title': title,
        'twitter:description': description,
        'twitter:image': photo,
        'twitter:image:alt': og_alt,
    }
    for key, value in fields.items():
        attr = 'property' if key.startswith('og:') else 'name'
        tags.append(f'<meta data-seo {attr}="{key}" content="{escape(value)}">')

    data = json.dumps(graph, ensure_ascii=False).replace('<', r'\u003c')
    tags.append(f'<script data-seo type="application/ld+json">{data}</script>')
    return '\n'.join(tags)


def write_discovery_files(out_dir, config, page_files):
    out_dir = Path(out_dir)
    origin = resolve_origin(config)
    tree = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    seen = set()
    for name in page_files:
        loc_url = canonical_url(origin, name)
        if loc_url in seen:
            continue
        seen.add(loc_url)
        ET.SubElement(ET.SubElement(tree, 'url'), 'loc').text = loc_url
    ET.indent(tree, space='  ')
    sitemap_path = out_dir / 'sitemap.xml'
    ET.ElementTree(tree).write(sitemap_path, encoding='utf-8', xml_declaration=True)
    sitemap_path.write_text(sitemap_path.read_text(encoding='utf-8').rstrip() + '\n', encoding='utf-8')

    noindex_preview = os.getenv('PREVIEW_NOINDEX', '').strip() == '1'
    if noindex_preview:
        robots_txt = 'User-agent: *\nDisallow: /\n'
    else:
        robots_txt = f'User-agent: *\nAllow: /\n\nSitemap: {origin}/sitemap.xml\n'
    (out_dir / 'robots.txt').write_text(robots_txt, encoding='utf-8')


def build_404_html(index_html, site_name):
    out = re.sub(r'<link[^>]*\brel=["\']canonical["\'][^>]*>\s*', '', index_html, flags=re.IGNORECASE)
    out = re.sub(
        r'<title>[\s\S]*?</title>',
        f'<title>페이지를 찾을 수 없습니다 | {escape(site_name)}</title>',
        out,
        count=1,
        flags=re.IGNORECASE,
    )
    if re.search(r'<meta[^>]*\bname=["\']robots["\'][^>]*>', out, flags=re.IGNORECASE):
        out = re.sub(
            r'<meta[^>]*\bname=["\']robots["\'][^>]*>',
            '<meta name="robots" content="noindex, nofollow">',
            out,
            flags=re.IGNORECASE,
        )
    else:
        out = out.replace('</head>', '<meta name="robots" content="noindex, nofollow">\n</head>', 1)
    return out
