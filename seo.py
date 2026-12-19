"""Build-time SEO metadata, canonical URLs, Schema.org JSON-LD, sitemap.xml, and robots.txt."""
import json
import os
import re
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

DEFAULT_SITE_URL = 'https://www.celleniquesanbon.com'
SITE_URL = (os.getenv('SITE_URL') or os.getenv('BASE_URL') or DEFAULT_SITE_URL).strip().rstrip('/')
BASE_URL = SITE_URL
ORIGIN = SITE_URL

if not re.fullmatch(r'https://(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}', ORIGIN):
    raise ValueError('SITE_URL/BASE_URL must be an HTTPS origin without a trailing path')

# Production public pages always allow indexing; 404.html gets noindex in build-hosting.js.
GA_ID = os.getenv('GA4_ID', '').strip()
if GA_ID and not re.fullmatch(r'G-[A-Z0-9]+', GA_ID):
    raise ValueError('Invalid GA4_ID')

GOOGLE_SITE_VERIFICATION = os.getenv('GOOGLE_SITE_VERIFICATION', '').strip()
NAVER_SITE_VERIFICATION = os.getenv('NAVER_SITE_VERIFICATION', '').strip()

DEFAULT_PROGRAMS = [
    ('얼굴관리', 'program-face.html'),
    ('바디순환관리', 'program-body.html'),
    ('얼굴·바디 종합관리', 'program-total.html'),
    ('슬림바디관리', 'program-slim.html'),
    ('산전·산후관리', 'program-maternity.html'),
    ('스페셜 웨딩케어', 'program-wedding.html'),
]

# Unique intent, natural Sanbon local keywords, and concise summaries per page.
PAGES = {
    'index': (
        '산본 피부관리·에스테틱·아로마 바디·웨딩케어',
        '군포 산본역 인근 한숲스포츠센터 B1 세레니끄 산본점입니다. 1:1 맞춤 피부관리, 아로마 바디순환, 슬리밍, 산전·산후 및 웨딩케어 가격과 무료 주차를 확인하고 네이버로 예약하세요.',
    ),
    'brand': (
        '산본 에스테틱 소개·피부과학 시스템·오시는 길',
        '군포 세레니끄 산본점의 피부관리 철학과 코리아나화장품 30년 노하우, 연혁, 산본역 인근 위치와 3시간 무료 주차 안내를 한눈에 확인하세요.',
    ),
    'about': (
        '세레니끄 브랜드 스토리·피부진단 시스템',
        '코리아나화장품 송파 연구소 전용 제품과 디지털 피부진단 시스템을 결합한 세레니끄 산본점의 1:1 맞춤 피부관리 철학을 소개합니다.',
    ),
    'history': (
        '세레니끄·코리아나화장품 연혁 (1988~2025)',
        '1988년 코리아나화장품 설립부터 세레니끄 론칭과 퍼스트브랜드 9년 연속 1위 수상까지, 오랜 피부과학 발자취를 연도별로 확인하세요.',
    ),
    'location': (
        '군포 산본 오시는 길·주차·영업시간 안내',
        '경기도 군포시 산본천로 43-6 한숲스포츠센터 B1 세레니끄 산본점 오시는 길입니다. 산본역 인근 위치, 평일·주말 영업시간, 3시간 무료 주차를 확인하세요.',
    ),
    'programs': (
        '산본 피부·바디·웨딩 관리 프로그램 및 가격',
        '세레니끄 산본점의 얼굴관리, 아로마 바디, 얼굴·바디 종합, 슬리밍, 산전·산후, 웨딩케어 전 코스 가격과 소요 시간, 관리 순서를 비교해 보세요.',
    ),
    'program-face': (
        '산본 얼굴관리·작은얼굴·윤곽관리 가격',
        '보습 중심 기초유지관리부터 맞춤개선관리, 작은얼굴관리, 윤곽스페셜까지 네 가지 얼굴관리의 소요 시간과 회원가(7만원~), 관리 순서를 안내합니다.',
    ),
    'program-body': (
        '산본 아로마 바디순환관리·전신 마사지 가격',
        '뭉친 어깨와 무거운 다리를 위한 아로마 오일 수기 관리입니다. 부분집중 50분, 전신 90분·120분 코스별 관리 범위와 회원가(9만원~)를 확인하세요.',
    ),
    'program-slim': (
        '산본 슬리밍·부기·바디라인 관리 가격',
        '수기 순환관리와 고주파 석션을 함께 진행하는 산본 슬림바디관리입니다. 하체 부기와 복부·등 라인 관리 코스별 소요 시간과 회원가(13만원~)를 안내합니다.',
    ),
    'program-total': (
        '산본 얼굴·바디 종합관리 토탈케어 가격',
        '등·어깨 이완에 얼굴 보습을 더한 힐링패키지, 힙 라인까지 관리하는 스페셜페이스와 스페셜바디의 구성과 회원가(10만원~)를 비교해 보세요.',
    ),
    'program-maternity': (
        '군포 산본 산전·산후관리·임산부 케어',
        '임신 중 다리 부기와 출산 후 체형 변화에 맞춘 산모산전·출산산후관리입니다. 임신 주수 안내와 관리 순서, 회원가(15만원)를 확인하세요.',
    ),
    'program-wedding': (
        '산본 웨딩케어·신부 얼굴 윤곽·드레스핏 가격',
        '웨딩 촬영과 본식을 위한 페이스핏, 드레스핏, 토탈케어 프로그램입니다. 승모근·팔뚝·얼굴 윤곽 케어 1회 및 4·8·10회 패키지 가격을 비교하세요.',
    ),
    'homecare': (
        '세레니끄 홈케어 화장품 라인·회원가 안내',
        '세레니끄 산본점에서 안내하는 에스테틱 전용 베이직, 고기능성, 프리미엄 화장품 라인을 피부 고민별로 비교하고 용량과 회원가를 확인하세요.',
    ),
    'homecare-basic': (
        '세레니끄 베이직 라인·클렌징·토너·선케어',
        '매일 사용하는 퓨어셀 부스팅 토너, 퓨어셀 워터 미스트, 녹두 클렌징, 마일드 선 에센스 등 베이직 홈케어 6종의 용량과 회원가를 확인하세요.',
    ),
    'homecare-functional': (
        '세레니끄 고기능성 라인·보습·탄력·미백 앰플',
        '히아루론 앰플, 콜라겐 엑스퍼트 88앰플, 천녀목란 미백, 안티세범 등 피부 고민별 집중 케어 9종의 용량과 회원가를 안내합니다.',
    ),
    'homecare-premium': (
        '세레니끄 프리미엄 라인·리커버리 케어 화장품',
        '로얄젤리 앰플, 셀 리커버리, 토탈 리커버리 크림·아이크림과 스페셜 마스크 등 고농축 프리미엄 홈케어 8종을 비교해 보세요.',
    ),
    'event': (
        '산본 피부관리 이달의 이벤트·멤버십 혜택',
        '세레니끄 산본점의 이달의 프로모션 안내와 트라이얼·웰컴·실버·골드·로얄 멤버십 등급별 회원가 및 적립 혜택을 확인하세요.',
    ),
    'sns': (
        '피부관리·슬리밍 전후 예시와 산본점 공식 채널',
        '피부 고민별 관리와 부위별 슬리밍 가상 전후 비교 예시를 살펴보고 세레니끄 산본점 네이버 블로그, 유튜브, 인스타그램, 카카오톡 채널을 확인하세요.',
    ),
    'faq': (
        '산본 피부관리 예약·가격·주차 자주 묻는 질문',
        '첫 방문 1:1 피부 진단, 당일 예약, 멤버십 가격, 3시간 무료 주차, 임산부 관리 안내까지 자주 묻는 질문과 1:1 문의 방법을 모았습니다.',
    ),
}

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


def url(name):
    """Return canonical HTTPS URL matching live Firebase Hosting 200-OK routes."""
    path = '' if name == 'index.html' else name
    return f'{ORIGIN}/{path}'


def _parse_krw(price_str):
    """Parse strings like '7만원' -> 70000 when straightforward, else None."""
    m = re.fullmatch(r'\s*([0-9,]+)만원\s*', price_str or '')
    if not m:
        return None
    return int(m.group(1).replace(',', '')) * 10000


def metadata(name, site, title, description, image, *, image_alt=None, breadcrumbs=None, program=None, faqs=None):
    canonical = url(name)
    photo = f'{ORIGIN}/assets/img/share/{Path(image).stem}.jpg'
    logo_url = f'{ORIGIN}/assets/img/logo.jpg'
    og_alt = image_alt or title

    salon = {
        '@type': 'BeautySalon',
        '@id': f'{ORIGIN}/#salon',
        'name': site['name'],
        'alternateName': 'CELLENIQUE SANBON',
        'url': f'{ORIGIN}/',
        'logo': {
            '@type': 'ImageObject',
            'url': logo_url,
            'width': 1024,
            'height': 346,
        },
        'image': [
            f'{ORIGIN}/assets/img/share/hero1.jpg',
            f'{ORIGIN}/assets/img/share/hero2.jpg',
            f'{ORIGIN}/assets/img/share/prog2-face.jpg',
        ],
        'telephone': '+82-31-395-1580',
        'email': site['email'],
        'priceRange': '₩₩-₩₩₩',
        'address': {
            '@type': 'PostalAddress',
            'addressCountry': 'KR',
            'addressRegion': '경기도',
            'addressLocality': '군포시',
            'streetAddress': site['addr'].split('군포시 ')[1],
            'postalCode': '15825',
        },
        'geo': {
            '@type': 'GeoCoordinates',
            'latitude': 37.3606698,
            'longitude': 126.9282026,
        },
        'areaServed': [
            {'@type': 'City', 'name': '군포시'},
            {'@type': 'Place', 'name': '산본동'},
            {'@type': 'Place', 'name': '산본역 인근'},
        ],
        'amenityFeature': [
            {
                '@type': 'LocationFeatureSpecification',
                'name': '건물 전용 주차장 3시간 무료 주차',
                'value': True,
            }
        ],
        'sameAs': [site[k] for k in ('blog', 'insta', 'youtube', 'kakao', 'booking') if site.get(k)],
        'openingHoursSpecification': [
            {
                '@type': 'OpeningHoursSpecification',
                'dayOfWeek': [f'https://schema.org/{d}' for d in days],
                'opens': start,
                'closes': end,
            }
            for days, start, end in [
                (['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'], '11:00', '21:00'),
                (['Saturday', 'PublicHolidays'], '10:00', '19:00'),
            ]
        ],
    }

    if program:
        offers = []
        for c in program['courses']:
            krw = _parse_krw(c['price'][1] if len(c['price']) > 1 else c['price'][0])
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
            'name': f"세레니끄 산본점 {program['title']}",
            'itemListElement': offers,
        }
    else:
        salon['hasOfferCatalog'] = {
            '@type': 'OfferCatalog',
            'name': '세레니끄 산본점 관리 프로그램',
            'itemListElement': [
                {
                    '@type': 'Offer',
                    'itemOffered': {
                        '@type': 'Service',
                        'name': prog_name,
                        'url': url(prog_file),
                    },
                }
                for prog_name, prog_file in DEFAULT_PROGRAMS
            ],
        }

    webpage = {
        '@type': PAGE_TYPE_MAP.get(name, 'WebPage'),
        '@id': f'{canonical}#webpage',
        'url': canonical,
        'name': title,
        'inLanguage': 'ko-KR',
        'description': description,
        'isPartOf': {'@type': 'WebSite', '@id': f'{ORIGIN}/#website', 'url': f'{ORIGIN}/', 'name': site['name']},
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
                    'item': url(target),
                }
                for pos, (label, target) in enumerate(breadcrumbs, 1)
            ],
        })

    if faqs and name == 'faq.html':
        webpage['mainEntity'] = [
            {
                '@type': 'Question',
                'name': q,
                'acceptedAnswer': {
                    '@type': 'Answer',
                    'text': a,
                },
            }
            for q, a, _, _ in faqs
        ]

    graph = {'@context': 'https://schema.org', '@graph': graph_nodes}

    tags = [
        f'<link data-seo rel="canonical" href="{canonical}">',
        '<meta data-seo name="robots" content="index, follow, max-image-preview:large">',
    ]

    if GOOGLE_SITE_VERIFICATION:
        tags.append(f'<meta name="google-site-verification" content="{escape(GOOGLE_SITE_VERIFICATION)}">')
    if NAVER_SITE_VERIFICATION:
        tags.append(f'<meta name="naver-site-verification" content="{escape(NAVER_SITE_VERIFICATION)}">')
    if GA_ID:
        tags.append(f'<meta name="ga4-id" content="{GA_ID}">')

    fields = {
        'og:type': 'website',
        'og:locale': 'ko_KR',
        'og:site_name': site['name'],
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


def write_discovery(root, pages):
    root = Path(root)
    tree = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for name in pages:
        ET.SubElement(ET.SubElement(tree, 'url'), 'loc').text = url(name)
    ET.indent(tree, space='  ')
    ET.ElementTree(tree).write(root / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    (root / 'sitemap.xml').write_text((root / 'sitemap.xml').read_text(encoding='utf-8').rstrip() + '\n', encoding='utf-8')
    (root / 'robots.txt').write_text(
        f'User-agent: *\nAllow: /\n\nSitemap: {ORIGIN}/sitemap.xml\n',
        encoding='utf-8',
    )
