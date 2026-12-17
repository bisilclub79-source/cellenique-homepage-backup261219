"""Build-time metadata for the Korean site. Only SITE_URL enables public indexing."""
import json
import os
import re
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

PREVIEW = 'https://cellenique-sanbon-preview.lovablearia5.chatgpt.site'
ORIGIN = os.getenv('SITE_URL', '').strip().rstrip('/') or PREVIEW
if not re.fullmatch(r'https://(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}', ORIGIN):
    raise ValueError('SITE_URL must be an HTTPS origin without a path')
PUBLIC = ORIGIN.lower() != PREVIEW
GA_ID = os.getenv('GA4_ID', '').strip() if PUBLIC else ''
if GA_ID and not re.fullmatch(r'G-[A-Z0-9]+', GA_ID):
    raise ValueError('Invalid GA4_ID')

# One distinct intent and summary per landing page.
PAGES = {
    'index': ('산본 피부관리·아로마 바디·웨딩케어', '군포 한숲스포츠센터 지하 1층 세레니끄 산본점에서 피부와 바디 고민에 맞는 관리를 찾아보세요. 코스별 가격과 소요 시간, 무료 주차 안내를 확인하고 네이버로 예약하세요.'),
    'brand': ('산본 에스테틱 매장 소개', '세레니끄 산본점의 피부관리 철학과 브랜드 이야기, 매장 위치와 영업시간을 한곳에서 확인하세요.'),
    'about': ('세레니끄 브랜드 스토리와 피부관리 철학', '코리아나화장품에서 시작한 에스테틱 브랜드 세레니끄의 이야기와 피부에 맞춘 전문 관리 시스템을 소개합니다.'),
    'history': ('세레니끄와 코리아나화장품의 연혁', '1988년 코리아나화장품 설립부터 세레니끄 브랜드의 주요 발자취와 수상 이력을 연도별로 살펴보세요.'),
    'location': ('군포 산본점 오시는 길·주차·영업시간', '한숲스포츠센터 지하 1층 세레니끄 산본점 찾아오시는 길입니다. 네이버 지도와 평일·토요일·공휴일 운영시간, 관리 고객 3시간 무료 주차 안내를 확인하세요.'),
    'programs': ('산본 피부·바디관리 프로그램과 가격', '산본점의 얼굴관리, 아로마 바디, 얼굴·바디 종합관리, 슬리밍, 산전·산후관리와 웨딩케어를 비교하고 코스별 가격과 관리 순서를 확인하세요.'),
    'program-face': ('산본 얼굴관리·작은얼굴·윤곽관리 가격', '보습 중심의 기초유지관리부터 피부 상태와 계절에 맞춘 맞춤개선관리, 작은얼굴관리, 윤곽스페셜까지 네 가지 얼굴관리의 추천 대상과 회원가를 비교하세요.'),
    'program-body': ('산본 아로마 바디순환관리·전신관리', '뭉친 어깨와 무거운 다리를 위한 아로마 오일 수기 관리입니다. 후면 집중부터 상체 전면과 다리 앞쪽까지 코스별 관리 범위와 가격을 확인하세요.'),
    'program-slim': ('산본 슬리밍·복부와 하체 라인 관리', '부기와 바디라인이 고민이라면 수기 순환관리와 고주파 석션을 함께하는 슬리밍 코스를 살펴보세요. 부위별 관리 범위와 가격을 안내합니다.'),
    'program-total': ('산본 얼굴·바디 종합관리 패키지', '등과 어깨 관리에 얼굴 보습을 더한 힐링패키지, 힙 라인까지 관리하는 스페셜페이스와 스페셜바디의 구성과 가격을 비교하세요.'),
    'program-maternity': ('군포 산본 산전·산후관리', '임신 중 다리 부기와 출산 후 몸의 변화에 맞춘 산전·산후관리입니다. 임신 주수에 따른 예약 전 주의사항과 관리 순서, 가격을 확인하세요.'),
    'program-wedding': ('산본 웨딩관리·드레스핏과 얼굴 윤곽 케어', '웨딩 촬영과 예식을 준비하는 분을 위한 얼굴 중심 페이스핏, 전신 중심 드레스핏, 얼굴과 바디를 반반씩 관리하는 토탈케어의 회차별 가격을 비교하세요.'),
    'homecare': ('세레니끄 홈케어 화장품 라인 비교', '산본점에서 소개하는 베이직, 고기능성, 프리미엄 화장품을 피부 고민에 맞춰 비교하고 제품별 용량과 가격을 확인하세요.'),
    'homecare-basic': ('세레니끄 베이직 화장품·클렌징과 선케어', '매일 사용하는 클렌징 제품과 토너, 미스트, 선케어, 비비크림의 특징과 용량, 회원가를 확인하세요.'),
    'homecare-functional': ('피부 고민별 고기능성 앰플과 크림', '보습과 탄력, 미백, 피지 등 피부 고민에 맞는 세레니끄 고기능성 앰플과 크림의 특징, 용량과 가격을 살펴보세요.'),
    'homecare-premium': ('세레니끄 프리미엄 화장품·리커버리 케어', '로얄젤리와 셀 리커버리, 토탈 리커버리, 스페셜 마스크 등 프리미엄 홈케어 제품의 특징과 회원가를 비교하세요.'),
    'event': ('산본 피부관리 이벤트와 멤버십 혜택', '세레니끄 산본점의 이달의 이벤트 확인 방법과 회원 등급별 혜택, 관리 프로그램 할인과 적립 기준을 안내합니다.'),
    'sns': ('피부관리·슬리밍 전후 예시와 공식 채널', '피부 고민별 관리와 부위별 슬리밍을 설명하는 가상 전후 이미지를 비교하고 산본점 블로그, 유튜브, 인스타그램, 카카오톡 채널을 확인하세요.'),
    'faq': ('산본 피부관리 예약·가격·주차 자주 묻는 질문', '첫 방문과 당일 예약, 멤버십 가격, 관리 시간과 주차에 관한 질문을 모았습니다. 네이버 예약, 전화, 카카오톡으로 문의할 수 있습니다.'),
}


def url(name):
    # Sites serves clean paths. The production Express server serves .html.
    path = '' if name == 'index.html' else (name if PUBLIC else Path(name).stem)
    return ORIGIN + '/' + path


def metadata(name, site, title, description, image):
    canonical = url(name)
    photo = ORIGIN + '/assets/img/share/' + Path(image).stem + '.jpg'
    salon = {
        '@type': 'BeautySalon', '@id': ORIGIN + '/#salon', 'name': site['name'],
        'url': ORIGIN + '/', 'telephone': site['tel'], 'email': site['email'],
        'image': ORIGIN + '/assets/img/share/hero1.jpg',
        'address': {'@type': 'PostalAddress', 'addressCountry': 'KR',
                    'addressRegion': '경기도', 'addressLocality': '군포시',
                    'streetAddress': site['addr'].split('군포시 ')[1]},
        'sameAs': [site[k] for k in ('blog','insta','youtube')],
        'openingHoursSpecification': [
            {'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['https://schema.org/'+d for d in days],
             'opens': start, 'closes': end}
            for days, start, end in [
                (['Monday','Tuesday','Wednesday','Thursday','Friday'], '11:00','21:00'),
                (['Saturday','PublicHolidays'], '10:00','19:00')]],
    }
    graph = {'@context': 'https://schema.org', '@graph': [salon, {
        '@type': 'WebPage', 'url': canonical, 'name': title, 'inLanguage': 'ko-KR',
        'description': description, 'about': {'@id': salon['@id']}}]}
    tags = [f'<link data-seo rel="canonical" href="{canonical}">']
    if not PUBLIC:
        tags.append('<meta name="robots" content="noindex">')
    if GA_ID:
        tags.append(f'<meta name="ga4-id" content="{GA_ID}">')
    fields = {'og:type':'website', 'og:locale':'ko_KR', 'og:site_name':site['name'],
              'og:title':title, 'og:description':description, 'og:url':canonical,
              'og:image':photo, 'og:image:type':'image/jpeg', 'og:image:alt':title,
              'twitter:card':'summary_large_image', 'twitter:title':title,
              'twitter:description':description, 'twitter:image':photo}
    for key,value in fields.items():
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
    ET.ElementTree(tree).write(root / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    (root / 'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: ' + ORIGIN + '/sitemap.xml\n', encoding='utf-8')
