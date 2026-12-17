# -*- coding: utf-8 -*-
"""
CELLENIQUE SANBON — static site generator (Step-by-step progressive hierarchy).
Run:  python build.py   -> writes all *.html files next to this script.
"""
import os, html
import seo

ROOT = os.path.dirname(os.path.abspath(__file__))
E = html.escape

# =========================================================
# DATA — site info
# =========================================================
SITE = {
    'name': '세레니끄 산본점',
    'tel': '031-395-1580',
    'email': 'cellclinic7@naver.com',
    'addr': '경기도 군포시 산본천로 43-6 한숲스포츠센터 B1',
    'hours': [('평 일', '오전 11:00 – 오후 9:00'), ('토요일 · 공휴일', '오전 10:00 – 오후 7:00')],
    'parking': '건물 전용 주차장 · 관리 시간 동안 3시간 무료 주차',
    'kakao': 'https://pf.kakao.com/_lnxkKxb/chat',
    'booking': 'https://booking.naver.com/booking/13/bizes/191576',
    'store': 'https://smartstore.naver.com/beauticlinic',
    'blog': 'https://blog.naver.com/bisilclub',
    'youtube': 'https://www.youtube.com/@셀크리닉tv',
    'insta': 'https://www.instagram.com/cellenique_sanbon/',
    'map': 'https://maps.google.com/maps?q=%EC%84%B8%EB%A0%88%EB%8B%88%EB%81%84%EC%82%B0%EB%B3%B8%EC%A0%90&t=m&z=16&output=embed&iwloc=near',
}

# 6 Top-level categories shown on Home & Header GNB
# (key, hub_file, ko, en, icon, hero_img, home_desc, home_hint)
CATEGORIES = [
    ('brand', 'brand.html', '세레니끄 소개', 'About Cellenique', 'story', 'hero1.webp',
     '코리아나 30년 피부과학 노하우와 세레니끄 산본점을 소개합니다.', '브랜드 스토리 · 연혁 · 오시는 길'),
    ('program', 'programs.html', '관리 프로그램', 'Care Programs', 'face', 'prog2-face.webp',
     '피부와 바디 컨디션에 맞춘 1:1 에스테틱 프로그램을 안내합니다.', '얼굴 · 바디 · 종합 · 슬리밍 · 산전산후 · 웨딩'),
    ('homecare', 'homecare.html', '홈케어 화장품', 'Homecare Cosmetics', 'premium', 'prog2-face.webp',
     '관리 효과를 일상에서도 이어가는 에스테틱 전용 화장품입니다.', '베이직 · 고기능성 · 프리미엄 라인'),
    ('event', 'event.html', '이벤트', 'Monthly Event', 'event', 'hero3.webp',
     '매월 준비되는 산본점 특별 프로모션과 멤버십 혜택을 확인하세요.', '이달의 프로모션 · 멤버십 상시 혜택'),
    ('gallery', 'sns.html', '갤러리', 'Gallery', 'gallery', 'hero3.webp',
     '피부 고민별 관리와 슬리밍 전후의 모습을 비교해 보세요.', '피부 관리 · 슬리밍'),
    ('inquiry', 'faq.html', '문의사항', 'Inquiry & FAQ', 'faq', 'hero2.webp',
     '1:1 상담 및 예약 방법과 고객님들이 자주 묻는 질문을 모았습니다.', '1:1 상담 · 예약 안내 · 자주 묻는 질문'),
]
CAT = {c[0]: c for c in CATEGORIES}

# Step-3 subpages under categories (file, cat_key, ko, en, icon, hero_img)
SUBPAGES = [
    ('about.html', 'brand', '브랜드 스토리', 'Brand Story', 'story', 'hero1.webp'),
    ('history.html', 'brand', '연혁', 'History', 'history', 'prog2-total.webp'),
    ('location.html', 'brand', '오시는 길', 'Location', 'location', 'hero2.webp'),
    ('program-face.html', 'program', '얼굴관리', 'Facial Care', 'face', 'prog2-face.webp'),
    ('program-body.html', 'program', '바디순환관리', 'Aroma Body', 'body', 'prog2-body.webp'),
    ('program-total.html', 'program', '얼굴·바디 종합관리', 'Face & Body', 'total', 'prog2-total.webp'),
    ('program-slim.html', 'program', '슬림바디관리', 'Slimming', 'slim', 'prog2-slim.webp'),
    ('program-maternity.html', 'program', '산전·산후관리', 'Maternity Care', 'maternity', 'prog2-maternity.webp'),
    ('program-wedding.html', 'program', '스페셜 웨딩케어', 'Wedding Care', 'wedding', 'prog2-wedding.webp'),
    ('homecare-basic.html', 'homecare', '베이직 라인', 'Basic Line', 'basic', 'prog2-face.webp'),
    ('homecare-functional.html', 'homecare', '고기능성 라인', 'Functional Line', 'functional', 'prog2-face.webp'),
    ('homecare-premium.html', 'homecare', '프리미엄 라인', 'Premium Line', 'premium', 'prog2-face.webp'),
]

# Unified page lookup: file -> dict(cat, ko, en, icon, hero, is_hub)
PAGE_INFO = {}
for key, hub, ko, en, ic, hero, desc, hint in CATEGORIES:
    PAGE_INFO[hub] = dict(cat=key, ko=ko, en=en, icon=ic, hero=hero, is_hub=True)
for f, key, ko, en, ic, hero in SUBPAGES:
    PAGE_INFO[f] = dict(cat=key, ko=ko, en=en, icon=ic, hero=hero, is_hub=False)


def subs_in(cat_key):
    return [s for s in SUBPAGES if s[1] == cat_key]


# =========================================================
# ICONS (24x24 line icons)
# =========================================================
IC = {
    'story': '<path d="M12 19c-3.6-3.7-4.1-8.5 0-15 4.1 6.5 3.6 11.3 0 15ZM8.6 9.7A11 11 0 0 0 4.5 7c-.1 5.2 1.5 9.5 7.5 12 6-2.5 7.6-6.8 7.5-12a11 11 0 0 0-4.1 2.7"/><path d="M5.1 12.1 1.5 11c1 5.7 4.2 8.4 10.5 8 6.3.4 9.5-2.3 10.5-8l-3.6 1.1"/><path class="accent" d="M5.5 21h13M12 1v.6"/>',
    'history': '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    'location': '<path d="M12 21s-6.5-6.2-6.5-11.2A6.5 6.5 0 0 1 12 3.3a6.5 6.5 0 0 1 6.5 6.5C18.5 14.8 12 21 12 21z"/><circle cx="12" cy="9.8" r="2.4"/>',
    'face': '<path d="M5.4 11.4C5.2 5.7 8.7 2.5 13 2.5c3.4 0 6 2.3 6 5.3 0 1.4-.7 2.9 1.2 5.3l-1.8.7-.5 2.2c-.2 1.9-.8 2.3-4 1.6-.6 1.3-.6 2.5 0 4M16.4 6c-1.5 2-5.6 1.9-6.8 4.9M15.8 10.9q.7.6 1.5.1M4 21.5c4.8-1.6 5.5-3.7 5.5-5.8"/><path class="accent" d="M6.1 12c0 2.3-.9 3.2-3.3 3.6 2.4.5 3.3 1.4 3.3 3.6 0-2.2.9-3.1 3.3-3.6C7 15.2 6.1 14.3 6.1 12Z"/>',
    'body': '<path d="M10 3h4v3h-4zM9 6h6l1 3v10a2 2 0 0 1-2 2h-4a2 2 0 0 1-2-2V9z"/><path d="M12 12.3c-1 1.2-1.6 2.1-1.6 2.8a1.6 1.6 0 0 0 3.2 0c0-.7-.6-1.6-1.6-2.8z"/>',
    'total': '<path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 12.5l9 5 9-5"/><path d="M3 16.5l9 5 9-5"/>',
    'slim': '<path d="M7 3c0 4 3 5.5 3 9s-3 5-3 9M17 3c0 4-3 5.5-3 9s3 5 3 9"/><path d="M4.5 12h3M16.5 12h3"/>',
    'maternity': '<path d="M12 20s-7.5-4.6-7.5-10.2A4.2 4.2 0 0 1 12 7.2a4.2 4.2 0 0 1 7.5 2.6C19.5 15.4 12 20 12 20z"/><path d="M9.5 12.5c1.3 1.4 3.7 1.4 5 0"/>',
    'wedding': '<circle cx="9" cy="14.5" r="5"/><circle cx="15" cy="14.5" r="5"/><path d="M10.2 5.8L12 3.2l1.8 2.6L12 7.6z"/>',
    'basic': '<path d="M12 3.5c-3.5 4.3-5.5 7.4-5.5 10a5.5 5.5 0 0 0 11 0c0-2.6-2-5.7-5.5-10z"/><path d="M9.6 14.2a2.5 2.5 0 0 0 2.4 2.3"/>',
    'functional': '<path d="M9.5 3h5M10.5 3v5.5L5.5 18a2 2 0 0 0 1.8 3h9.4a2 2 0 0 0 1.8-3l-5-9.5V3"/><path d="M7.6 14.5h8.8"/>',
    'premium': '<path d="M11.5 12V9.6c0-1.4-1.8-1.7-1.8-3.4h-5c0 1.7-1.8 2-1.8 3.4V20a1 1 0 0 0 1 1h4.6M4.7 6.2V4.5h5v1.7m-2.5-2V2h5v1M10.5 14h11v2.5h-11zM11 16.5V20a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1v-3.5"/><path class="accent" d="M3 11h8.4M3 17.8h5.3M17.7 4.4c-1 1.9-2.2 3.2-2.2 4.4a2.2 2.2 0 0 0 4.4 0c0-1.2-1.2-2.5-2.2-4.4Z"/>',
    'faq': '<path d="M10.3 3.3c-4.6 0-8.1 2.8-8.1 6.5 0 2.2 1.2 4 3.3 5.2l-.9 3.5 4.1-2.4 1.6.1c4.7 0 8.1-2.9 8.1-6.4 0-3.7-3.4-6.5-8.1-6.5Z"/><path d="M20.5 11.6a4.8 4.8 0 0 1-1 7l.7 2.9-3.5-1.9c-2.7.4-5-.1-6.4-1.6"/><path class="accent" stroke-width="1.6" d="M6.8 9.9h.1m3.4 0h.1m3.4 0h.1"/>',
    'gallery': '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m2 16 5-5 4 4 5-6 6 7"/><circle class="accent" cx="10.5" cy="8.5" r="1.5"/>',
    'event': '<path d="M2.8 8.4h18.4v3.5H2.8zM4.4 12v9h15.2v-9M12 8.4c0-6.7-6.8-7.8-6.8-3.5C5.2 7.5 9 8 12 8.4Zm0 0c0-6.7 6.8-7.8 6.8-3.5 0 2.6-3.8 3.1-6.8 3.5Z"/><path class="accent" d="M10.6 8.6V21m2.8-12.4V21"/>',
    'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
    'pause': '<path stroke-width="2.8" d="M8 6v12M16 6v12"/>',
    'play': '<path fill="currentColor" d="M7 5l11 7-11 7z"/>',
    'left': '<path d="M15 5l-7 7 7 7"/>',
    'right': '<path d="M9 5l7 7-7 7"/>',
    'down': '<path d="M6 9l6 6 6-6"/>',
    'phone': '<path d="M5 3.5h3.5l1.8 4.5-2.3 1.4a11 11 0 0 0 6.6 6.6l1.4-2.3 4.5 1.8V19a1.5 1.5 0 0 1-1.5 1.5A16.5 16.5 0 0 1 3.5 5 1.5 1.5 0 0 1 5 3.5z"/>',
    'grid': '<rect x="3.5" y="3.5" width="7" height="7"/><rect x="13.5" y="3.5" width="7" height="7"/><rect x="3.5" y="13.5" width="7" height="7"/><rect x="13.5" y="13.5" width="7" height="7"/>',
    'home': '<path d="M3.5 11L12 4l8.5 7M6 9.5V20h12V9.5"/>',
    'zoom': '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5M11 8v6M8 11h6"/>',
    'check': '<path d="M4.5 12.5l4.5 4.5 10-10"/>',
    'up': '<path d="M12 19V5M6 11l6-6 6 6"/>',
    'clock': '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    'mail': '<rect x="3" y="5.5" width="18" height="13"/><path d="M3 6l9 7 9-7"/>',
    'car': '<path d="M5 16.5V11l2-5h10l2 5v5.5M5 16.5h14M5 16.5V19h2.5v-2.5M16.5 16.5V19H19v-2.5M3.5 10.5H5M19 10.5h1.5"/><circle cx="8" cy="13.5" r=".8"/><circle cx="16" cy="13.5" r=".8"/>',
    'calendar': '<rect x="3.5" y="5" width="17" height="15.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    'chat': '<path d="M12 4.5c-4.7 0-8.5 3-8.5 6.7 0 2.4 1.6 4.5 4 5.7l-1 3.6 4.1-2.7c.5.1.9.1 1.4.1 4.7 0 8.5-3 8.5-6.7S16.7 4.5 12 4.5z"/>',
    'insta': '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".6"/>',
    'youtube': '<rect x="2.5" y="5.5" width="19" height="13" rx="3.5"/><path d="M10 9v6l5-3z"/>',
    'blog': '<path d="M4 4h16v16H4z"/><path d="M8.5 15.5v-7l7 7v-7"/>',
    'bag': '<path d="M5 8h14l-1 12.5H6z"/><path d="M9 8V6.5a3 3 0 0 1 6 0V8"/>',
}


def icon(name, cls=''):
    return ('<svg class="%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>') % (cls, IC[name])


# =========================================================
# DATA — programs
# =========================================================
# Aroma and slimming share the same coverage at each duration.
BODY_BACK = ['하체 후면(발바닥부터)', '상체 후면(목·어깨까지)']
BODY_90 = BODY_BACK + ['상체 전면']
BODY_120 = BODY_90 + ['하체 전면']

PROGRAMS = {
    'program-face.html': {
        'title': '얼굴관리', 'menu': '얼굴관리 (목·가슴 포함)', 'en': 'Facial Care', 'card': 'prog-face.webp',
        'headline': '피부 타입과 고민에 맞춘 케어로<br>피부 컨디션을 <em>회복 · 유지</em>시켜 드립니다.',
        'lead': '보습, 진정, 리프팅, 탄력 강화 등 다양한 효과로 건강한 피부 만들기를 도와드립니다. 아래 코스를 선택하시면 상세 순서와 가격을 보실 수 있습니다.',
        'short': '피부 타입과 고민에 맞춘 1:1 케어로 피부 컨디션을 회복·유지시켜 드립니다.',
        'from': '회원 7만원~',
        'cols': ['1회 이용가', '회원가'],
        'courses': [
            dict(name='기초유지관리', en='Basic Care', price=['8만원', '7만원'], time='50분', sheet='face-1.jpg',
                 rec='현재는 좋지만 꾸준히 기초관리를 하실 분',
                 kw=['건강한 피부 유지', '노화예방', '피로회복'],
                 desc=(
                     '세안 후 볼이 살짝 당기거나 유독 화장이 들뜨는 날이 있죠. 평소 피부에 큰 고민이 없다면, 기초유지관리로 들뜬 각질을 정돈하고 수분을 보충해 매끄러운 피부결을 지켜 보세요.',
                     '먼저 피부 상태를 살핀 뒤 효소 필링으로 들뜬 각질을 부드럽게 정돈합니다. 얼굴 순환 관리에 이어 고보습 콜라겐 마스크로 수분을 채우고, 긴장하기 쉬운 목까지 부드럽게 풀어드립니다.',
                 ),
                 steps=['클렌징', '피부진단', '효소필링', '활성강화 사전 부스터', '페이스 순환관리', '고보습 콜라겐마스크', '넥 림프관리', '마무리(토너, 크림, 선에센스)'],
                 icons=['수분 관리', '피부결 정리']),
            dict(name='맞춤개선관리', en='Custom Solution', price=['11만원', '9만원'], time='1시간', sheet='face-2.jpg',
                 rec='계절이나 컨디션에 따라 달라지는 피부 고민을 함께 관리하고 싶은 분',
                 kw=['미백', '탄력', '보습', '진정', '트러블'],
                 desc=(
                     '맞춤개선관리는 피부 타입과 계절, 그날의 피부 컨디션을 종합적으로 살피는 피부 맞춤 전문관리입니다. 미백·탄력·보습·트러블·진정 중 지금 내 피부에 필요한 관리를 함께 정합니다.',
                     '같은 피부라도 환절기에 볼이 붉고 당기는 날은 진정과 보습을, 피지가 늘고 턱에 트러블이 올라오는 날은 피지와 각질 관리를 우선합니다. 부위별 민감도에 맞춰 필링 강도를 조절하고, 칙칙한 피부 톤이나 탄력 저하 등 함께 고민되는 부분에 맞춰 앰플을 고릅니다.',
                 ),
                 steps=['클렌징', '피부진단', '피부타입별 필링', '활성강화 사전 부스터', '페이스 리프팅관리', '피부타입별 맞춤앰플', '고보습 콜라겐마스크', '가슴 데콜테', '넥 림프관리', '마무리(토너, 크림, 선에센스)'],
                 icons=['피부 타입', '계절 변화', '당일 컨디션', '맞춤 앰플']),
            dict(name='작은얼굴관리', en='Small Face', price=['13만원', '11만원'], time='1시간', sheet='face-3.jpg',
                 rec='작고 부드러운 입체 라인을 갖고 싶은 분',
                 kw=['피부관리 & 작은얼굴', '비대칭관리'],
                 desc=(
                     '아침마다 얼굴이 잘 붓거나 사진에서 양쪽 턱선이 다르게 보여 신경 쓰인다면 작은얼굴관리를 권해드립니다. 볼에서 턱으로 이어지는 선과 목, 어깨의 긴장을 함께 살피며 얼굴 윤곽을 중심으로 관리합니다.',
                     '저자극 필링 후에는 얼굴의 자연스러운 곡선을 따라 손으로 부드럽게 풀어드립니다. 피부 타입에 맞는 앰플과 고보습 콜라겐 마스크를 더해 윤곽과 보습을 함께 관리합니다.',
                 ),
                 steps=['클렌징', '피부진단', '스페셜 저자극 필링', '활성강화 사전 부스터', '특수 윤곽라인 관리', '피부타입별 맞춤앰플', '고보습 콜라겐마스크', '가슴 데콜테', '넥 림프관리', '마무리(토너, 크림, 선에센스)'],
                 icons=['작은 얼굴', '화이트닝', 'V리프팅', '탄력/리프팅']),
            dict(name='윤곽스페셜', en='Contour Special', price=['16만원', '13만원'], time='1시간 10분', sheet='face-4.jpg',
                 rec='생기 있고 볼륨감 있는 얼굴을 원하시는 분',
                 kw=['피부관리 & 작은얼굴', '꺼진 부위 볼륨업', '주름관리'],
                 desc=(
                     '사진 속 앞볼이 예전보다 밋밋해 보이거나 턱선이 흐릿해 보여 고민이신가요? 윤곽스페셜은 볼의 입체감과 턱선의 탄력을 함께 살피며 리프팅과 윤곽 관리를 병행합니다.',
                     '저자극 필링으로 피부결을 정돈한 뒤 얼굴 전체에 리프팅 관리를 진행합니다. 이어 볼에서 턱 끝까지 얼굴선을 따라 윤곽을 세심하게 다듬습니다. 고영양 시트 마스크로 피부에 촉촉함을 더하고 목과 쇄골 주변의 긴장까지 부드럽게 풀어드립니다.',
                 ),
                 steps=['클렌징', '피부진단', '스페셜 저자극 필링', '활성강화 사전 부스터', '페이스 리프팅관리', '특수 윤곽라인 관리', '고영양 시트마스크', '가슴 데콜테', '넥 림프관리', '마무리(토너, 크림, 선에센스)'],
                 icons=['꺼짐 볼륨업', '화이트닝', 'V리프팅', '작은 얼굴']),
        ],
    },
    'program-body.html': {
        'title': '바디순환관리', 'menu': '바디순환관리', 'en': 'Aroma Body', 'card': 'prog-body.webp',
        'headline': '지친 일상 속, 전문가의 손끝으로<br>깊은 <em>이완</em>을 선사하는 힐링 테라피',
        'lead': '어깨가 뭉치거나 다리가 붓고 근육이 뻐근할 때, 아로마 오일과 부드러운 손길로 긴장을 풀어드립니다. 모든 코스에서 발바닥부터 목과 어깨까지 관리하며, 코스에 따라 앞쪽 관리 범위가 달라집니다.',
        'short': '아로마 오일과 수기 관리로 뭉친 어깨와 붓고 무거운 다리를 부드럽게 풀어드립니다.',
        'from': '회원 9만원~',
        'cols': ['1회 이용가', '회원가'],
        'courses': [
            dict(name='아로마 부분집중 50', en='Aroma Focus 50', price=['11만원', '9만원'], time='50분', sheet='body-1.jpg',
                 rec='몸 뒷면을 고루 풀고 특히 뭉친 곳에 집중하고 싶은 분',
                 kw=['후면 관리', '부위 집중', '근육 이완'],
                 desc=(
                     '하루 종일 마우스를 잡고 일한 날에는 한쪽 어깨가 유난히 뭉치고, 오래 서서 손님을 맞은 날에는 종아리가 묵직할 때가 있습니다.',
                     '아로마 오일로 발바닥부터 다리 뒤쪽과 등을 거쳐 목과 어깨까지 몸의 뒷면을 관리합니다. 뒷면 전체를 고루 풀어드리되, 유독 뭉친 곳이 있다면 그 부위를 집중적으로 관리하는 것을 추천합니다.',
                 ),
                 steps=BODY_BACK,
                 icons=['발바닥', '종아리', '등', '목·어깨']),
            dict(name='아로마 전신 90', en='Aroma Full 90', price=['18만원', '15만원'], time='1시간 30분', sheet='body-2.jpg',
                 rec='다리 뒤쪽부터 등과 상체 앞쪽까지 관리받고 싶은 분',
                 kw=['하체 후면', '상체 후면', '상체 전면'],
                 desc=(
                     '장거리 운전을 마치고 차에서 내릴 때 다리가 무겁고 허리가 뻣뻣하신가요? 한참 운전대를 잡고 있다 보면 어깨가 앞으로 말려 기지개를 켤 때 가슴 앞쪽까지 당기는 날이 있습니다.',
                     '발바닥과 다리 뒤쪽부터 시작해 허리와 등, 목과 어깨까지 아로마 오일로 천천히 풀어드립니다. 이어서 편하게 돌아누우시면 복부를 비롯한 상체 앞쪽까지 함께 관리해 드립니다.',
                 ),
                 steps=BODY_90,
                 icons=['다리 뒤쪽', '등', '목·어깨', '복부']),
            dict(name='아로마 전신 120', en='Aroma Full 120', price=['27만원', '22만원'], time='2시간', sheet='body-3.jpg',
                 rec='다리 앞쪽까지 온몸을 여유 있게 관리받고 싶은 분',
                 kw=['전신 앞뒤', '다리 앞쪽', '깊은 휴식'],
                 desc=(
                     '배낭을 메고 한참 걸은 다음 날, 계단을 내려갈 때마다 허벅지 앞쪽이 뻐근하신가요? 배낭 끈이 닿았던 어깨도 뭉치고 발까지 부어 평소 신던 신발이 꽉 끼는 날이 있습니다.',
                     '상체와 하체의 앞뒤를 모두 관리합니다. 발바닥부터 다리 뒤쪽과 등을 거쳐 목과 어깨까지 아로마 오일로 풀어드린 뒤, 돌아누우시면 상체 앞쪽은 물론 허벅지를 비롯한 다리 앞쪽까지 천천히 관리해 드립니다.',
                 ),
                 steps=BODY_120,
                 icons=['상체 앞뒤', '하체 앞뒤', '목·어깨', '다리 앞쪽']),
        ],
    },
    'program-total.html': {
        'title': '얼굴·바디 종합관리', 'menu': '얼굴·바디 종합관리', 'en': 'Face & Body', 'card': 'prog-total.webp',
        'headline': '얼굴과 바디를 동시에,<br>목적에 따라 선택하는 <em>토탈 케어</em>',
        'lead': '등과 어깨 또는 몸 전체를 먼저 관리한 뒤, 얼굴은 보습 중심의 기초유지관리나 피부 상태에 맞춘 맞춤개선관리로 이어집니다.',
        'short': '등·어깨 관리부터 아로마 바디관리까지, 필요한 범위에 맞춰 얼굴관리를 함께 받으세요.',
        'from': '회원 10만원~',
        'cols': ['1회 이용가', '회원가'],
        'courses': [
            dict(name='힐링패키지', en='Healing Package', price=['12만원', '10만원'], time='1시간', sheet='total-1.jpg',
                 rec='등과 어깨를 풀고 얼굴 보습도 받고 싶은 분',
                 kw=['등·어깨', '허리선까지', '얼굴 보습'],
                 desc=(
                     '오후가 되면 어깨가 뻐근해 자꾸 기지개를 켜고, 아침에 크림을 발랐는데도 볼이 당길 때가 있습니다. 힐링패키지로 등과 어깨의 긴장을 풀고 건조한 얼굴에 수분을 채워 보세요.',
                     '먼저 어깨와 등을 허리선까지 손으로 부드럽게 풀어드립니다. 이어서 얼굴은 기초유지관리로 보습에 집중합니다. 효소 필링으로 들뜬 각질을 정돈한 뒤 고보습 콜라겐 마스크로 수분을 더해 드립니다.',
                 ),
                 steps=['등·어깨(허리선까지)', '기초유지관리', '클렌징', '피부진단', '효소필링', '활성강화 사전 부스터', '페이스 순환관리', '고보습 콜라겐마스크', '넥 림프관리', '마무리(토너, 크림, 선에센스)'],
                 icons=['등·어깨', '효소필링', '보습관리']),
            dict(name='스페셜포인트', en='Special Point', price=['19만원', '15만원'], time='1시간 30분', sheet='total-2.jpg',
                 rec='등 전체 관리와 맞춤 얼굴관리를 원하는 분',
                 kw=['힙 라인까지', '맞춤 앰플', '얼굴 리프팅'],
                 desc=(
                     '의자에서 일어날 때마다 허리와 등이 뻣뻣한데, 요즘은 피부까지 신경 쓰이시나요? 볼이 쉽게 건조해지거나 턱선의 탄력이 예전 같지 않다면 상담할 때 말씀해 주세요.',
                     '스페셜포인트는 어깨에서 허리를 지나 힙 라인까지 등 전체를 풀어드린 뒤 얼굴 맞춤개선관리로 이어집니다. 그날의 피부 상태에 맞춰 필링 제품과 앰플을 고르고, 얼굴선을 따라 리프팅 관리를 해 드립니다.',
                 ),
                 steps=['등 전체(힙 라인까지)', '맞춤개선관리', '클렌징', '피부진단', '피부타입별 필링', '활성강화 사전 부스터', '페이스 리프팅관리', '피부타입별 앰플', '고보습 콜라겐마스크', '가슴 데콜테', '넥 림프관리', '마무리(토너, 크림, 선에센스)'],
                 icons=['힙 라인까지', '맞춤 앰플', '리프팅관리']),
            dict(name='스페셜바디', en='Special Body', price=['24만원', '20만원'], time='2시간', sheet='total-3.jpg',
                 rec='발바닥부터 어깨까지 풀고 얼굴 보습도 받고 싶은 분',
                 kw=['발바닥·다리 뒤쪽', '상체 앞뒤', '얼굴 보습'],
                 desc=(
                     '여행 내내 많이 걸어 발바닥이 얼얼하고 가방을 멘 어깨까지 뻐근하신가요? 돌아오는 비행기 안에서 피부까지 건조해졌다면 몸을 충분히 풀면서 얼굴 보습도 함께 받으실 수 있습니다.',
                     '발바닥에서 다리 뒤쪽을 따라 올라가며 등과 목, 어깨를 풀어드리고 상체 앞쪽까지 아로마 오일로 관리합니다. 이어서 얼굴은 기초유지관리로 피부결을 정돈하고 고보습 콜라겐 마스크로 수분을 채워드립니다.',
                 ),
                 steps=BODY_90 + ['기초유지관리', '얼굴 클렌징', '피부진단', '효소필링', '활성강화 사전 부스터', '페이스 순환관리', '고보습 콜라겐마스크', '넥 림프관리', '마무리(토너, 크림, 선에센스)'],
                 icons=['다리 뒤쪽', '상체 앞뒤', '얼굴 보습관리']),
        ],
    },
    'program-slim.html': {
        'title': '슬림바디관리', 'menu': '슬림바디 (붓기·라인관리)', 'en': 'Slimming', 'card': 'prog-slim.webp',
        'headline': '부기와 바디라인을 함께 돌보는<br><em>슬리밍 관리</em>',
        'lead': '손으로 부드럽게 쓸어 순환을 돕고 부기를 관리합니다. 지방 분해를 돕기 위한 고주파 석션 기기 관리를 더해 다이어트 중 신경 쓰이는 부위의 라인을 집중적으로 관리합니다.',
        'short': '부기와 순환을 위한 수기 관리에 고주파 석션을 더한 바디라인 관리입니다.',
        'from': '회원 13만원~',
        'cols': ['1회 이용가', '회원가'],
        'courses': [
            dict(name='슬리밍 부분집중', en='Slim Focus 60', price=['16만원', '13만원'], time='1시간', sheet='slim-1.jpg',
                 rec='몸 뒷면을 중심으로 다리 부기와 라인을 관리하고 싶은 분',
                 kw=['몸 뒷면', '다리 부기', '부위 집중'],
                 desc=(
                     '오래 서서 일하면 종아리가 묵직하고 양말 자국이 깊게 남으시나요? 다이어트 중에 허벅지 뒤쪽 라인도 신경 쓰인다면 다리를 중심으로 관리받아 보세요.',
                     '발바닥부터 다리 뒤쪽과 등을 거쳐 목·어깨까지 몸의 뒷면을 관리합니다. 유독 피로한 곳이 있다면 그 부위에 집중하는 편을 권합니다. 손으로 순환을 돕고 부기를 관리하며 고주파 석션으로 라인을 다듬어 드립니다.',
                 ),
                 steps=BODY_BACK,
                 icons=['종아리', '허벅지 뒤쪽', '허리', '등']),
            dict(name='슬리밍 전신 90', en='Slim Full 90', price=['22만원', '18만원'], time='1시간 30분', sheet='slim-2.jpg',
                 rec='다리 부기와 등·복부 라인을 함께 관리하고 싶은 분',
                 kw=['하체 뒷면', '상체 앞뒤', '복부 라인'],
                 desc=(
                     '오래 앉아 일한 날에는 다리가 붓고 아침에 잘 맞던 바지도 허리께가 답답하게 느껴지곤 합니다. 다리 부기도 신경 쓰이고 옷을 입었을 때 드러나는 등과 복부 라인도 함께 관리하고 싶을 때 추천합니다.',
                     '발바닥부터 다리 뒤쪽과 등, 목·어깨까지 관리한 뒤 복부를 포함한 상체 앞쪽까지 이어집니다. 손으로 다리를 부드럽게 쓸어 순환을 돕고, 고주파 석션으로 허리와 복부 라인을 관리해 드립니다.',
                 ),
                 steps=BODY_90,
                 icons=['허벅지 뒤쪽', '등', '허리·복부', '팔뚝']),
            dict(name='슬리밍 전신 120', en='Slim Full 120', price=['29만원', '24만원'], time='2시간', sheet='slim-3.jpg',
                 rec='다이어트와 함께 전신의 부기와 라인을 관리하고 싶은 분',
                 kw=['전신 앞뒤', '허벅지 앞쪽', '다이어트 보조'],
                 desc=(
                     '식단을 조절하고 꾸준히 걸으면서 몸매 관리도 함께 시작해 보고 싶으신가요? 바지를 입을 때 허리와 허벅지 앞쪽이 모두 신경 쓰이고 저녁이면 발목까지 잘 붓는 분께 추천합니다.',
                     '발바닥부터 목·어깨까지 상체와 하체의 앞뒤를 모두 관리합니다. 손으로 부드럽게 쓸어 순환을 돕고 부기를 관리한 뒤, 고주파 석션으로 복부와 허벅지처럼 평소 신경 쓰이던 부위의 라인을 꼼꼼히 다듬어 드립니다.',
                 ),
                 steps=BODY_120,
                 icons=['허리·복부', '허벅지', '팔뚝', '종아리']),
        ],
    },
    'program-maternity.html': {
        'title': '산전·산후관리', 'menu': '산전·산후관리', 'en': 'Maternity Care', 'card': 'prog-maternity.webp',
        'headline': '가장 예민한 시기의 몸과 마음을<br>부드럽게 감싸주는 <em>맞춤 케어</em>',
        'lead': '붓기 완화부터 체형 회복까지, 건강하고 아름다운 엄마의 시간을 함께 만들어드립니다.',
        'short': '붓기 완화부터 체형 회복까지, 엄마의 몸과 마음을 감싸는 림프 부종 케어.',
        'from': '회원 15만원~',
        'cols': ['1회 이용가', '회원가'],
        'note': '임신 주수와 개인의 특이사항에 따라 관리가 제한될 수 있으니 예약 전 꼭 말씀해 주세요. (임신 12주까지는 모든 관리를 추천하지 않습니다.)',
        'courses': [
            dict(name='산모산전관리', en='Prenatal Care', price=['18만원', '15만원'], time='1시간 30분', sheet='maternity-1.jpg',
                 rec='임신 중 붓기와 피로, 몸의 무거움을 부드럽게 완화하고 싶은 예비맘', kw=['허리·골반 완화', '다리 부종', '혈액순환'],
                 desc=(
                     '임신 중에는 아침에 잘 맞던 신발이 저녁이면 꽉 끼거나 잠깐만 앉아 있어도 허리가 뻐근할 때가 있습니다. 상담할 때 요즘 어떤 순간에 몸이 가장 불편한지 편하게 말씀해 주세요.',
                     '산전관리는 다리에서 시작해 전신으로 이어지는 부드러운 순환 관리로, 허리와 골반 주변을 특히 세심하게 돌봐 드립니다. 임신 중 달라진 피부 상태에 맞춘 얼굴 관리까지 받으며 편안하게 쉬어 보세요.',
                 ),
                 steps=['하체 순환관리', '허리·골반 통증 완화 케어', '상체 순환관리', '얼굴 피부관리'], icons=['트러블관리', '심신안정', '전신순환관리', '하체부종관리']),
            dict(name='출산산후관리', en='Postnatal Care', price=['18만원', '15만원'], time='1시간 30분', sheet='maternity-2.jpg',
                 rec='출산 후 붓기, 체형 변화와 육아로 지친 몸에 회복이 필요하신 분', kw=['골반 균형', '부종 제거', '체형 교정'],
                 desc=(
                     '잠든 아기를 조심스레 내려놓고 나서야 등에 잔뜩 힘이 들어가 있었다는 걸 느끼는 날이 있습니다. 산후관리에서는 아기를 오래 안느라 긴장한 등과 출산 후 변화가 큰 골반 주변을 함께 돌봅니다.',
                     '몸의 앞쪽은 출산 후 탄력이 신경 쓰이는 복부와 가슴을 중심으로 관리해 드립니다. 얼굴 보습 관리로 마무리하는 동안 잠시 눈을 감고 어깨에 힘을 빼 보세요.',
                 ),
                 steps=['하체 후면관리', '골반관리 & 상체 후면관리', '상체 전면관리', '얼굴 보습관리'], icons=['체형관리', '가슴관리', '피부색소관리', '복부관리']),
        ],
    },
    'program-wedding.html': {
        'title': '스페셜 웨딩케어', 'menu': '스페셜 웨딩케어', 'en': 'Wedding Care', 'card': 'prog-wedding.webp',
        'headline': '특별한 날을 앞둔 당신을 위한<br>세레니끄의 <em>웨딩 관리 선물</em>',
        'lead': '얼굴에 집중하는 페이스핏, 전신을 관리하는 드레스핏, 얼굴과 바디를 같은 비중으로 관리하는 토탈케어 중 촬영과 예식 준비에 맞는 코스를 골라 보세요.',
        'short': '얼굴 윤곽부터 드레스 핏까지, 예비 신부·신랑을 위한 웨딩 패키지.',
        'from': '4회 72만원~',
        'cols': ['1회', '4회', '8회', '10회'],
        'courses': [
            dict(name='웨딩 페이스핏', en='Wedding Face Fit', price=['18만원', '72만원', '136만원', '160만원'], time='1시간 30분', sheet='wedding-1.jpg',
                 rec='얼굴을 중심으로 바디 한 부위도 관리받고 싶은 분',
                 kw=['얼굴 관리 중심', '얼굴 윤곽', '바디 1부위 선택'],
                 desc=(
                     '웨딩 촬영을 앞두고 가장 신경 쓰이는 건 턱선인데, 드레스를 입어 보니 어깨도 눈에 들어오시나요? 얼굴 관리에 집중하면서 드레스 밖으로 드러나는 한 부위도 함께 챙기고 싶은 분께 추천합니다.',
                     '얼굴 윤곽과 리프팅을 중심으로 관리합니다. 바디는 오프숄더 드레스라면 목과 어깨를 잇는 승모근, 민소매라면 팔뚝처럼 원하시는 한 부위를 정해 관리해 드립니다.',
                 ),
                 steps=[],
                 points=['옆모습을 찍을 때 볼에서 턱 끝까지 이어지는 선이 신경 쓰이는 분', '얼굴 관리에 승모근이나 팔뚝 등 한 부위만 더하고 싶은 분'],
                 icons=['얼굴 윤곽', '리프팅관리', '승모근 또는 팔뚝 등 1부위']),
            dict(name='웨딩 드레스핏', en='Wedding Dress Fit', price=['18만원', '72만원', '136만원', '160만원'], time='1시간 30분', sheet='wedding-2.jpg',
                 rec='전신 관리에 얼굴 보습을 더하고 싶은 분',
                 kw=['전신 관리 중심', '드레스 라인', '기초유지관리'],
                 desc=(
                     '드레스를 입고 부케를 들었을 때는 팔뚝이, 뒤돌아섰을 때는 어깨와 등이 눈에 들어오시나요? 허리부터 허벅지까지 몸에 꼭 맞는 드레스라면 옆에서 본 실루엣도 신경 쓰이실 수 있습니다.',
                     '전신을 고루 관리하면서 드레스를 입었을 때 신경 쓰였던 부위는 더 세심하게 살핍니다. 이어서 얼굴은 기초유지관리로 피부결을 정돈하고 보습에 집중합니다.',
                 ),
                 steps=['전신 바디관리', '기초유지관리'],
                 points=['팔뚝과 등부터 허리와 허벅지까지 전반적으로 관리받고 싶은 분', '전신 관리에 얼굴 기초 보습을 더하고 싶은 분'],
                 icons=['전신 바디관리', '기초유지관리', '보습관리']),
            dict(name='웨딩 토탈케어', en='Wedding Total Care', price=['24만원', '96만원', '184만원', '220만원'], time='2시간', sheet='wedding-3.jpg',
                 rec='얼굴과 상·하체 뒷면을 같은 비중으로 관리받고 싶은 분',
                 kw=['얼굴 윤곽', '얼굴·바디 반반', '상·하체 후면만'],
                 desc=(
                     '웨딩 앨범에 담길 두 분의 모습을 떠올려 보세요. 얼굴을 가까이 맞댄 사진에서는 볼과 턱선이, 나란히 걸어가는 뒷모습에서는 어깨부터 등으로 이어지는 선이 신경 쓰이시나요?',
                     '바디와 얼굴을 절반씩 나누어 관리합니다. 먼저 어깨와 등, 허벅지 뒤쪽과 종아리까지 상·하체 뒷면을 풀어드립니다. 이어서 볼과 턱선을 따라 얼굴 윤곽을 관리하고 피부에 촉촉함을 더해 드립니다.',
                 ),
                 steps=['상·하체 후면', '얼굴 관리'],
                 points=['촬영 전에 얼굴 윤곽과 뒷모습을 같은 비중으로 챙기고 싶은 분', '등과 어깨뿐 아니라 허벅지 뒤쪽과 종아리도 관리받고 싶은 분'],
                 icons=['상·하체 후면', '얼굴 윤곽', '보습관리']),
        ],
    },
}

# =========================================================
# DATA — homecare products
# =========================================================
HOMECARE = {
    'homecare-basic.html': {
        'tag': 'BASIC LINE', 'title': '베이직 라인', 'img': 'basic',
        'headline': '매일의 피부를 위한<br><em>기본</em>에 충실한 데일리 케어',
        'lead': '클렌징부터 토너, 미스트, 선케어까지. 제품을 클릭하시면 상세 성분과 설명을 확인하실 수 있습니다.',
        'short': '클렌징 · 토너 · 미스트 · 선케어 · 비비 등 매일 사용하는 기초 데일리 라인',
        'items': [
            ('퓨어셀 부스팅 토너', '200ml', '45,000', '65,000', '알프스 로즈 스템셀 성분으로 피부 보습은 물론 부스팅 효과까지 선사하는 토너'),
            ('퓨어셀 워터', '120ml', '35,000', '50,000', '해수 미네랄 성분을 다량 함유하여 촉촉함과 생기를 부여하는 안개 분사 미스트'),
            ('클렌징 로션', '250ml', '30,000', '38,000', '천연 효소를 더한 발효 녹두 성분이 부드러운 클렌징을 도와주는 로션'),
            ('녹두 클렌징 폼', '150ml', '25,000', '32,000', '효소를 더한 발효 녹두의 미세한 거품으로 깨끗함을 선사하는 클렌징 폼'),
            ('마일드 선 에센스', '70ml', '40,000', '57,000', '자외선(태양빛)과 태양열(근적외선)을 동시에 차단해주는 주름개선 에센스'),
            ('하이퍼펙션 수퍼 아쿠아비비', '50ml', '20,000', '30,000', '우수한 보습력과 윤광 효과로 오랜 시간 촉촉하게 물찬 피부로 연출해주는 비비크림'),
        ],
    },
    'homecare-functional.html': {
        'tag': 'FUNCTIONAL LINE', 'title': '고기능성 라인', 'img': 'func',
        'headline': '피부 고민별로 선택하는<br><em>고기능성</em> 집중 솔루션',
        'lead': '보습 · 탄력 · 미백 · 피지 · 진정. 제품을 클릭하시면 상세 성분과 설명을 확인하실 수 있습니다.',
        'short': '보습 · 탄력 · 미백 · 피지 · 진정 등 피부 고민별 맞춤 앰플 & 크림 라인',
        'items': [
            ('히아루론 앰플', '40ml', '65,000', '94,000', '고농도의 히아루론산 복합체(히아루론산액 85%)가 건조하고 지친 피부에 수분을 채워주는 고보습 앰플'),
            ('워터풀 젤 크림', '55ml', '60,000', '86,000', '석류 추출물과 보습 성분이 수분 방울이 터지는 듯 상쾌함을 부여하는 젤 타입 수분크림'),
            ('콜라겐 엑스퍼트 88앰플', '40ml', '90,000', '130,000', '하이드로라이즈드 콜라겐 추출 성분이 88% 함유되어 뛰어난 탄력성을 가진 신개념 콜라겐 앰플'),
            ('리프팅 크림', '55ml', '65,000', '94,000', '펩타이드 성분이 함유되어 생기를 잃은 피부를 더욱 탄탄하고 매끄럽게 가꾸어 주는 크림'),
            ('천녀목란 미백 앰플', '40ml', '90,000', '130,000', '칙칙한 피부를 맑고 투명하게 가꾸어 주며, 고농축 보습 성분이 피부에 촉촉함과 생기를 부여해 주는 집중 미백 기능성 앰플'),
            ('천녀목란 미백 크림', '50ml', '90,000', '130,000', '마치 진주를 녹여 놓은 듯, 크림 입자를 미세하게 쪼개어 은은한 진주 빛 광채 피부를 선사하는 미백 기능성 크림'),
            ('안티세범에이씨 컨트롤 앰플', '30ml', '35,000', '50,000', '피지 컨트롤에 도움을 주는 특허원료 에버매트와 각질케어에 도움을 주는 BHA, PHA, LHA 콤플렉스 성분이 피부를 깨끗하게 관리하는 데 도움을 주는 앰플'),
            ('안티세범에이씨 컨트롤 케어 겔', '20ml', '40,000', '57,000', '피지 관리에 도움을 주고 각질과 모공 케어에 도움을 주는 집중 케어 겔'),
            ('센시티브 릴리프 크림', '55ml', '60,000', '94,000', '자극받고 민감해진 피부 진정에 도움을 주는 진정 크림'),
        ],
    },
    'homecare-premium.html': {
        'tag': 'PREMIUM LINE', 'title': '프리미엄 라인', 'img': 'premium',
        'headline': '고농축 유효 성분으로 완성하는<br><em>프리미엄</em> 리커버리',
        'lead': '로얄젤리, 셀 리커버리, 토탈 리커버리 라인과 마스크. 제품을 클릭하시면 상세 설명을 보실 수 있습니다.',
        'short': '로얄젤리 · 셀 리커버리 · 토탈 리커버리 & 스페셜 마스크 고농축 라인',
        'items': [
            ('로얄젤리 앰플', '30ml', '100,000', '150,000', '아미노산, 비타민, 미네랄이 풍부한 로얄젤리 성분이 고농축된 집중 보습 앰플'),
            ('셀 리커버리 앰플', '35ml', '150,000', '200,000', '고농도의 유효 성분이 피부 보습력을 높이고 풍부한 영양감을 선사하는 고품격 주름개선 기능성 앰플'),
            ('토탈 리커버리 크림', '60ml', '200,000', '250,000', '여러 가지 피부 고민을 케어해 주는 탄탄한 사용감의 토탈 리커버리 크림'),
            ('토탈 리커버리 아이크림', '30ml', '150,000', '200,000', '눈가 주름, 처짐, 건조함 등 다양한 눈가 고민을 케어해 주는 토탈 리커버리 아이크림'),
            ('비타민C 콜라겐 파우더 에센스', '4g × 5ea', '110,000', '160,000', '도포 시 파우더에서 에센스로 변하는 체인저블 제형의 주름, 미백 이중 기능성 앰플 에센스'),
            ('히아루론 앰플 마스크', '31ml', '10,000', '20,000', '고농도 히아루론산 앰플을 담아 건조한 피부에 깊은 수분을 채워주는 앰플 마스크'),
            ('화이트 퍼펙션 듀얼 마스크', '34ml', '10,000', '20,000', '미백 성분과 피부 활성 성분을 고농축 함유하고 상, 하단 분리되어 사용이 편리한 미백 기능성 마스크'),
            ('토탈 리커버리 마스크', '30ml', '20,000', '30,000', '우수한 밀착력과 보습력으로 피부를 가꾸는 데 도움을 주는 코코넛 발효수로 만든 셀룰로오스 마스크'),
        ],
    },
}

# =========================================================
# DATA — FAQ / history / brand
# =========================================================
# (question, answer, extra, topic)
FAQ = [
    ('첫 방문인데 어떤 관리를 받아야 할지 모르겠어요. 상담은 어떻게 진행되나요?',
     '첫 방문 시 고객님의 피부 고민과 상태를 정확히 파악하기 위해 1:1 심층 피부 진단 및 맞춤 상담을 진행합니다. 부담 없이 방문하셔서 전문가와 상담 후 가장 적합한 프로그램을 선택하실 수 있습니다.', None, 'consult'),
    ('회원가와 1회 이용가가 다른데, 회원은 어떻게 되나요?',
     '세레니끄는 멤버십 제도를 운영하고 있습니다. 일정 금액을 적립하고 매 관리 때 적립금을 차감하는 형식으로 진행됩니다.', 'membership', 'price'),
    ('프로그램 가격표를 볼 수 있나요?',
     '각 프로그램의 가격은 관리 시간, 사용 제품, 특수 기기 사용 여부 등에 따라 다양합니다. 정확한 가격은 상담 후 안내해 드리며, 아래 가격표와 홈페이지 [관리 프로그램] 메뉴에서도 확인하실 수 있습니다.', 'prices', 'price'),
    ('예약은 어떻게 하나요? 당일 예약도 가능한가요?',
     '예약은 전화(031-395-1580), 네이버 예약, 카카오톡 채널 등을 통해 가능합니다. 당일 예약은 원하시는 시간대에 예약이 어려울 수 있으니, 미리 예약하시는 것을 권장합니다.', None, 'consult'),
    ('주차는 가능한가요? 주차권은 제공되나요?',
     '네, 매장 건물 전용 주차장을 이용하실 수 있습니다. 관리 시간 동안 무료 주차권을 제공해 드리니, 방문 시 말씀해 주세요. (3시간 무료 주차)', None, 'guide'),
    ('관리 시간은 얼마나 걸리나요?',
     '얼굴관리는 기초유지관리 50분부터 윤곽스페셜 70분까지, 아로마는 50~120분, 슬리밍은 60~120분입니다. 첫 방문 시에는 상담 시간도 고려해 주세요.', None, 'guide'),
    ('세레니끄만의 차별점은 무엇이고, 어떤 제품을 사용하나요?',
     '세레니끄는 코리아나화장품의 30년 에스테틱 노하우를 바탕으로 한 전문 시스템과 독자적인 기술력, 그리고 고품격 프리미엄 제품만을 사용합니다. 고객님의 피부 타입과 고민에 맞춰 세레니끄 전문 제품을 활용하여 최상의 효과를 제공합니다.', None, 'guide'),
    ('특정 피부 고민(여드름, 건조함, 탄력 등)에 맞는 관리가 있나요?',
     '네, 여드름/트러블, 건조/민감성, 탄력/리프팅, 미백 등 다양한 피부 고민에 특화된 맞춤형 프로그램을 운영하고 있습니다. 상담 시 고객님의 고민을 상세히 말씀해 주시면 가장 적합한 솔루션을 제안해 드립니다.', None, 'consult'),
    ('임산부도 관리를 받을 수 있나요?',
     '임산부 고객님들을 위한 별도 프로그램이 마련되어 있으며, 일반 프로그램에서도 안전하게 받으실 수 있습니다. 다만, 임신 주수와 개인의 특이사항에 따라 제한될 수 있으니, 반드시 예약 전 또는 상담 시 미리 말씀해 주시기 바랍니다. (임신 12주까지는 모든 관리를 추천하지 않습니다.)', None, 'guide'),
    ('관리를 받기 전에 특별히 준비해야 할 것이 있나요? 화장은 지우고 가야 하나요?',
     '특별히 준비하실 것은 없지만, 편안한 복장으로 오시는 것이 좋습니다. 관리 시 항상 클렌징이 선행되기 때문에 화장을 지우고 오지 않으셔도 괜찮습니다.', None, 'guide'),
    ('관리 후 주의할 점이나 홈케어 팁이 있나요?',
     '관리 후에는 피부가 민감해질 수 있으므로 자외선 차단에 신경 써 주시고, 보습 관리를 충분히 해주시는 것이 좋습니다. 담당 테라피스트가 고객님의 피부 상태에 맞는 홈케어 팁과 제품을 상세히 안내해 드립니다.', None, 'guide'),
]

HISTORY = [
    ('1988', '코리아나화장품 설립', '피부과학 기반의 기능성 화장품 개발 시작'),
    ('1993', '코리아나 미용아카데미 운영 (강남 신사동)', '미용 전문가 양성 시스템 구축'),
    ('2007', "에스테틱 프랜차이즈 '세레니끄' 론칭", "'피부 본연의 건강한 아름다움' 실현 목표"),
    ('2009', '세레니끄 천녀목란 성분 프랑스 수출', '세계적으로 인정받은 독보적인 기술력'),
    ('2017', '전국 77호점 운영', '개인 맞춤형 관리 시스템으로 고객 신뢰도 상승'),
    ('2019', '웨딩케어 & 산전케어 전문 프로그램 리뉴얼', '생애 전반을 케어하는 뷰티 브랜드로 확장'),
    ('2020', '피부 측정기 기반 분석 시스템 운영', '체계적이고 정확한 고객 분석 시스템 운영'),
    ('2025', '퍼스트브랜드 9년 연속 1위', '소비자가 직접 뽑는 퍼스트브랜드 에스테틱 부문'),
]

SYSTEM = [
    ('01', '과학적 피부진단', ['전문 피부관리 과정을 이수한 경험 많은 컨설턴트의 피부 진단 서비스', '디지털 피부측정 장비, 피부 사진 촬영 등 과학적이고 체계적인 피부 분석과 개선 방향 컨설팅']),
    ('02', '맞춤형 프로그램', ['개인별 피부 고민 특성에 맞는 에스테틱 전문 프로그램 제안', '확실한 피부 개선 및 증진을 위한 맞춤형 홈케어 컨설팅 서비스 제공']),
    ('03', '시스템 사후관리', ['단계별 테크닉 전후의 피부 상태를 촬영, 측정하여 본인의 피부 개선 정보를 제공', '분석된 피부 개선 데이터를 기반으로 새로운 프로그램 제안']),
]

FEATURES = [
    ('01', '코리아나에서 개발한<br>믿을 수 있는 제품', ['코리아나 송파 연구소에서 연구, 개발한 에스테틱 전용 제품', '피부 고민과 피부 타입에 꼭 맞는 제품', '믿을 수 있는 제품']),
    ('02', '과학적인 System을 이용한<br>맞춤형 프로그램', ['과학적이고 체계적인 피부 분석과 진단', '개인별 피부 고민 특성에 맞는 전문 프로그램', '변화된 피부에 맞춰 새로운 프로그램 제안']),
    ('03', '수준이 다른<br>에스테티션의 전문 관리', ['코리아나 뷰티 인스티튜트의 전문가 교육과정을 이수한 전문 에스테티션', '철저한 교육을 통한 표준화된 관리', '제품, 피부지식, 고객 응대 매너까지 교육받은 피부관리 전문가']),
]

MEMBERSHIP_NEW = [('트라이얼', '40만원', '—', '1회 이용가 10% 할인'), ('웰컴', '100만원', '0~10만원', '회원가'),
                  ('실버', '200만원', '5~25만원', '회원가'), ('골드', '300만원', '10~40만원', '회원가'), ('로얄', '500만원', '20~70만원', '회원가')]
MEMBERSHIP_RE = [('베이직', '50만원', '—', '회원가'), ('웰컴', '100만원', '5~15만원', '회원가'),
                 ('실버', '200만원', '10~30만원', '회원가'), ('골드', '300만원', '15~45만원', '회원가'), ('로얄', '500만원', '20~70만원', '회원가')]


# =========================================================
# TEMPLATE PARTS
# =========================================================
def logo():
    return ('<a href="index.html" class="logo" aria-label="세레니끄 산본점 홈">'
            '<span class="logo__mark"></span><span class="logo__text"><span class="logo__tag">Everyday Esthetic</span>'
            '<span class="logo__name">CELLENIQUE</span></span><span class="logo__branch">SANBON</span></a>')


def header(cur):
    cur_cat = PAGE_INFO[cur]['cat'] if cur in PAGE_INFO else None
    items = []
    for key, hub, ko, en, ic, hero, desc, hint in CATEGORIES:
        items.append('<li class="gnb__item%s"><a class="gnb__link" href="%s">%s</a></li>'
                     % (' is-current' if key == cur_cat else '', hub, E(ko)))
    return '''
<header class="header">
  <div class="container header__inner">
    %s
    <nav aria-label="주 메뉴"><ul class="gnb">%s</ul></nav>
    <div class="header__util">
      <a class="header__tel" href="tel:%s">%s%s</a>
      <a class="btn btn--dark btn--sm" href="%s" target="_blank" rel="noopener">예약하기</a>
      <a class="header__map" href="location.html" aria-label="오시는 길">%s</a>
      <button class="menu-btn" type="button" aria-controls="overlay" aria-haspopup="dialog" aria-label="전체 메뉴" data-open-overlay><span></span><span></span><span></span></button>
    </div>
  </div>
</header>''' % (logo(), ''.join(items), SITE['tel'], icon('phone'), SITE['tel'], SITE['booking'], icon('location'))


def overlay():
    cards = []
    for idx, (key, hub, ko, en, ic, hero, desc, hint) in enumerate(CATEGORIES, 1):
        subs = subs_in(key)
        if subs:
            sub_links = ''.join('<a href="%s">%s%s</a>' % (s[0], E(s[2]), icon('arrow')) for s in subs)
            cards.append('''
        <div class="omenu__item">
          <div class="omenu__row">
            <a class="omenu__main" href="%s"><span class="omenu__num">0%d</span><span><b>%s</b><small>%s</small></span></a>
            <button class="omenu__toggle" type="button" data-omenu-toggle aria-expanded="false" aria-label="%s 세부 메뉴">세부 메뉴 %s</button>
          </div>
          <div class="omenu__sub" inert><div><div class="omenu__sub-inner"><a class="omenu__hub" href="%s">%s 전체 보기 %s</a>%s</div></div></div>
        </div>''' % (hub, idx, E(ko), en, E(ko), icon('down'), hub, E(ko), icon('arrow'), sub_links))
        else:
            cards.append('''
        <div class="omenu__item">
          <div class="omenu__row">
            <a class="omenu__main" href="%s"><span class="omenu__num">0%d</span><span><b>%s</b><small>%s</small></span></a>
            <a class="omenu__go" href="%s" aria-label="%s 이동">%s</a>
          </div>
        </div>''' % (hub, idx, E(ko), en, hub, E(ko), icon('arrow')))
    return '''
<div class="overlay" id="overlay" role="dialog" aria-modal="true" aria-label="카테고리 바로가기" aria-hidden="true">
  <div class="container">
    <div class="overlay__top">%s<button class="overlay__close" type="button" aria-label="닫기" data-close-overlay></button></div>
    <div class="overlay__body">
      <div class="overlay__head"><span class="eyebrow">Menu</span><h2 class="title">원하시는 <em>카테고리</em>를 선택하세요</h2></div>
      <div class="omenu">%s</div>
      <div class="overlay__contact">
        <a class="ch-btn ch-btn--store" href="tel:%s">%s %s</a>
        <a class="ch-btn ch-btn--naver" href="%s" target="_blank" rel="noopener">%s 네이버 예약</a>
        <a class="ch-btn ch-btn--kakao" href="%s" target="_blank" rel="noopener"><img src="assets/img/btn-kakao.png" alt=""> 카카오톡 상담</a>
      </div>
    </div>
  </div>
</div>''' % (logo(), ''.join(cards), SITE['tel'], icon('phone'), SITE['tel'],
             SITE['booking'], icon('calendar'), SITE['kakao'])


def footer():
    return '''
<footer class="footer">
  <div class="container">
    <div class="footer__bar">
      %s
      <a class="footer__map" href="location.html">%s 오시는 길</a>
    </div>
    <div class="footer__meta">
      <div class="footer__info">
        <p><b>세레니끄 산본점</b> <span>%s</span></p>
        <p class="footer__contact">
          <span><b>TEL</b><a href="tel:%s">%s</a></span>
          <span><b>E-MAIL</b><a href="mailto:%s">%s</a></span>
          <span><b>HOURS</b>평일 11:00–21:00 · 토/공휴일 10:00–19:00</span>
        </p>
      </div>
    </div>
    <div class="footer__bottom">
      <p>© CELLENIQUE SANBON. All rights reserved.</p>
    </div>
  </div>
</footer>''' % (logo(), icon('location'), E(SITE['addr']), SITE['tel'], SITE['tel'], SITE['email'], SITE['email'])


def dock():
    return '''
<nav class="dock" aria-label="빠른 문의 및 예약">
  <button class="dock__btn dock__btn--quick" type="button" data-open-overlay data-tip="바로가기" aria-label="전체 메뉴 바로가기">%s</button>
  <label class="dock__btn dock__language" lang="en">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4.3" ry="9.5"/><path d="M2.5 12h19"/></svg>
    <span aria-hidden="true">KO</span>
    <select id="language" aria-label="언어 선택 / Language">
      <option lang="ko" value="ko">한국어</option>
      <option lang="en" value="en">English</option>
      <option lang="ja" value="ja">日本語</option>
      <option lang="zh-Hans" value="zh">简体中文</option>
      <option lang="es" value="es">Español</option>
    </select>
  </label>
  <a class="dock__btn dock__btn--tel" href="tel:%s" data-tip="전화 문의" aria-label="전화 문의">%s<span>전화 문의</span></a>
  <a class="dock__btn dock__btn--kakao" href="%s" target="_blank" rel="noopener" data-tip="카카오톡 상담" aria-label="카카오톡 상담"><img src="assets/img/btn-kakao.png" alt=""><span>카톡 상담</span></a>
  <a class="dock__btn dock__btn--naver" href="%s" target="_blank" rel="noopener" data-tip="네이버 예약" aria-label="네이버 예약">
    <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
      <path fill-rule="evenodd" d="M5 3V1h2v2h10V1h2v2h3v19H2V3zM4.5 8v11.5h15V8z"/>
      <path d="M8.5 10H11l2 3.5V10h2.5v7.5H13l-2-3.6v3.6H8.5z"/>
    </svg>
    <span>네이버 예약</span></a>
  <button class="dock__top" type="button" aria-label="맨 위로">%s TOP</button>
</nav>''' % (icon('grid'), SITE['tel'], icon('phone'), SITE['kakao'], SITE['booking'], icon('up'))


def layout(cur, content, is_home=False):
    title, desc = seo.PAGES[cur[:-5]]
    title += ' | ' + SITE['name']
    image = 'hero1.webp' if is_home else PAGE_INFO[cur]['hero']
    social = seo.metadata(cur, SITE, title, desc, image)
    return '''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%s</title>
<meta name="description" content="%s">
%s
<link rel="icon" href="assets/img/favicon.webp">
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
          <a class="btn btn--wine btn--sm" href="%s" target="_blank" rel="noopener">스마트스토어 구매 %s</a>
          <a class="btn btn--line btn--sm" href="%s" target="_blank" rel="noopener">카카오톡 제품 문의</a>
        </div>
      </div>
    </div>
  </div>
</div>
<script src="assets/js/analytics.js"></script>
<script src="assets/js/main.js"></script>
</body>
</html>
''' % (E(title), E(desc), social, 'is-home' if is_home else 'is-sub', header(cur), content, footer(), dock(), overlay(),
       SITE['store'], icon('arrow'), SITE['kakao'])


PHOTO_ALT = {
    'hero1.webp': '손으로 볼을 감싼 여성',
    'hero2.webp': '관리사가 등과 어깨를 마사지하는 모습',
    'hero3.webp': '함께 책을 살펴보는 두 사람',
    'hero4.webp': '옆으로 누워 어깨 관리를 받는 모습',
    'prog2-face.webp': '얼굴선을 따라 양손으로 마사지하는 모습',
    'prog2-body.webp': '종아리와 발목을 풀어주는 아로마 바디관리',
    'prog2-total.webp': '전신 관리 침대에서 받는 하체 관리',
    'prog2-slim.webp': '줄자로 허리둘레를 측정하는 모습',
    'prog2-wedding.webp': '부케를 든 웨딩드레스 차림의 신부',
    'prog2-maternity.webp': '옆으로 누워 편안하게 등 관리를 받는 모습',
}


def page_hero(cur, title=None):
    info = PAGE_INFO[cur]
    cat = CAT[info['cat']]
    if info['is_hub']:
        crumb = '<a href="index.html">%s 홈</a><i></i><span>%s</span>' % (icon('home'), E(info['ko']))
    else:
        crumb = '<a href="index.html">%s 홈</a><i></i><a href="%s">%s</a><i></i><span>%s</span>' % (
            icon('home'), cat[1], E(cat[2]), E(info['ko']))
    return '''
<section class="phero">
  <div class="phero__bg"><img src="assets/img/%s" alt="%s" fetchpriority="high"></div>
  <div class="container phero__content">
    <nav class="crumb" aria-label="현재 위치">%s</nav>
    <h1 class="phero__title">%s</h1>
    <p class="phero__en">%s</p>
  </div>
</section>''' % (info['hero'], E(PHOTO_ALT[info['hero']]), crumb, E(title or info['ko']), info['en'])


def subnav(cur):
    info = PAGE_INFO[cur]
    cat = CAT[info['cat']]
    subs = subs_in(info['cat'])
    if subs:
        links = '<a href="%s"%s>전체</a>' % (
            cat[1], ' class="is-current" aria-current="page"' if cur == cat[1] else '')
        links += ''.join('<a href="%s"%s>%s</a>' % (
            s[0], ' class="is-current" aria-current="page"' if s[0] == cur else '', E(s[2])) for s in subs)
    elif info['cat'] == 'event':
        links = ('<a href="#monthly-event" class="is-current">이달의 이벤트</a>'
                 '<a href="#membership-benefit">멤버십 상시 혜택</a>')
    elif info['cat'] == 'inquiry':
        links = ('<a href="#contact" class="is-current">1:1 상담 · 예약</a>'
                 '<a href="#faq-list">자주 묻는 질문</a>')
    elif info['cat'] == 'gallery':
        links = ('<a href="#skin-gallery" class="is-current">피부 관리</a>'
                 '<a href="#slim-gallery">슬리밍</a>'
                 '<a href="#channels">공식 채널</a>')
    else:
        return ''
    return '''
<nav class="subnav" aria-label="하위 카테고리"><div class="container subnav__inner">
  %s
</div></nav>''' % links


def back_strip(cur):
    info = PAGE_INFO[cur]
    cat = CAT[info['cat']]
    if info['is_hub']:
        back_href, back_label = 'index.html', '홈 화면 (전체 카테고리)으로 돌아가기'
    else:
        back_href, back_label = cat[1], '%s 목록으로 돌아가기' % cat[2]
    return '''
<div class="step-back">
  <div class="container step-back__inner">
    <a class="step-back__link" href="%s">%s %s</a>
    <div class="step-back__cta">
      <a class="btn btn--wine btn--sm" href="%s" target="_blank" rel="noopener">네이버 예약 %s</a>
      <a class="btn btn--line btn--sm" href="%s" target="_blank" rel="noopener">카카오톡 문의</a>
    </div>
  </div>
</div>''' % (back_href, icon('left'), E(back_label), SITE['booking'], icon('arrow'), SITE['kakao'])


def channel_btns():
    return '''<div class="channel-btns">
  <a class="ch-btn ch-btn--kakao" href="%s" target="_blank" rel="noopener"><img src="assets/img/btn-kakao.png" alt="">카카오톡 상담</a>
  <a class="ch-btn ch-btn--naver" href="%s" target="_blank" rel="noopener">%s네이버 예약</a>
  <a class="ch-btn ch-btn--store" href="%s" target="_blank" rel="noopener">%s스마트스토어</a>
</div>''' % (SITE['kakao'], SITE['booking'], icon('calendar'), SITE['store'], icon('bag'))


def subpage(cur, inner, title=None):
    content = page_hero(cur, title) + subnav(cur) + inner + back_strip(cur)
    return layout(cur, content)


# =========================================================
# STEP 1 : HOME
# =========================================================
def build_home():
    slides = ''.join('<div class="hero__slide%s"><img src="assets/img/hero%d.webp" alt="%s"%s></div>'
                     % (' is-active' if i == 1 else '', i, E(PHOTO_ALT['hero%d.webp' % i]), ' fetchpriority="high"' if i == 1 else ' loading="lazy" fetchpriority="low"') for i in range(1, 5))

    cards = ''
    for idx, (key, hub, ko, en, ic, hero, desc, hint) in enumerate(CATEGORIES, 1):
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
      </a>''' % ((idx - 1) % 3 + 1, hub, idx, en, icon(ic), E(ko), E(desc), E(hint), icon('arrow'))

    content = '''
<section class="hero hero--compact" aria-label="메인 비주얼">
  %s
  <div class="hero__content"><div class="container">
    <div class="hero__copy">
      <span class="eyebrow">Everyday Esthetic<span> · Sanbon</span></span>
      <h1 class="hero__title">아름다움과 균형이<br><strong>머무는 공간</strong></h1>
      <p class="hero__sub">군포 산본에서 만나는 <br>맞춤 피부관리와 바디케어</p>
    </div>
  </div></div>
  <div class="hero__ctrl"><div class="container">
    <span class="hero__count"><b>01</b> / 04</span><span class="hero__bar"><i></i></span>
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
''' % (slides, icon('left'), icon('pause'), icon('play'), icon('right'), cards)
    content += comparison_gallery(preview=True)
    return layout('index.html', content, is_home=True)


# =========================================================
# STEP 2 : CATEGORY HUB PAGES (brand / programs / homecare)
# =========================================================
def build_brand_hub():
    items = [
        ('about.html', 'hero2.webp', 'Brand Story', '브랜드 스토리',
         '피부 본연의 건강한 아름다움을 약속하는 세레니끄의 철학과 에스테틱의 특별함, 3단계 과학적 관리 시스템을 소개합니다.'),
        ('history.html', 'prog2-total.webp', 'Since 1988', '연혁',
         '1988년 코리아나화장품 설립부터 세레니끄 론칭, 퍼스트브랜드 9년 연속 1위까지 걸어온 발자취입니다.'),
        ('location.html', 'prog-face.webp', 'Location & Hours', '오시는 길',
         '군포시 산본천로 43-6 한숲스포츠센터 매장 위치와 운영시간, 3시간 무료 주차 안내입니다.'),
    ]
    cards = ''
    for n, (href, img, en, ko, desc) in enumerate(items, 1):
        cards += '''
      <a class="pcard reveal reveal-d%d" href="%s">
        <div class="pcard__img"><img src="assets/img/%s" alt="%s" loading="lazy"><span class="pcard__num">0%d</span></div>
        <div class="pcard__body">
          <p class="pcard__en">%s</p>
          <h2 class="pcard__name">%s</h2>
          <p class="pcard__desc">%s</p>
          <div class="pcard__meta"><span>자세히 보기</span><span class="pcard__go">%s</span></div>
        </div>
      </a>''' % (n, href, img, E(ko), n, en, E(ko), E(desc), icon('arrow'))
    inner = '''
<section class="section">
  <div class="container">
    <div class="sec-head sec-head--center reveal">
      <span class="eyebrow eyebrow--center">Cellenique Sanbon</span>
      <h2 class="title">건강하고 젊은 피부에 대한 약속,<br>고품격 에스테틱 <em>세레니끄</em></h2>
      <p class="lead">원하시는 소개 항목을 선택해 상세 내용을 확인해 보세요.</p>
    </div>
    <div class="programs">%s
    </div>
  </div>
</section>''' % cards
    return subpage('brand.html', inner)


def build_programs_hub():
    pcards = ''
    for n, (f, _, _, _, _, _) in enumerate(subs_in('program'), 1):
        d = PROGRAMS[f]
        pcards += '''
      <a class="pcard reveal reveal-d%d" href="%s">
        <div class="pcard__img"><img src="assets/img/%s" alt="%s" loading="lazy"><span class="pcard__num">0%d</span></div>
        <div class="pcard__body">
          <p class="pcard__en">%s</p>
          <h2 class="pcard__name">%s</h2>
          <p class="pcard__desc">%s</p>
          <div class="pcard__meta"><span>%d개 코스 · <b>%s</b></span><span class="pcard__go">%s</span></div>
        </div>
      </a>''' % ((n - 1) % 3 + 1, f, d['card'], E(d['title']), n, d['en'], E(d['menu']), E(d['short']), len(d['courses']), E(d['from']), icon('arrow'))
    inner = '''
<section class="section">
  <div class="container">
    <div class="sec-head sec-head--center reveal">
      <span class="eyebrow eyebrow--center">Signature Programs</span>
      <h2 class="title">1:1 맞춤 상담으로 완성하는<br>세레니끄 <em>관리 프로그램</em></h2>
      <p class="lead">세레니끄 산본점의 얼굴관리, 아로마 바디, 슬리밍과 웨딩케어 등 6개 분야에서 코스별 가격과 관리 순서를 비교해 보세요.</p>
    </div>
    <div class="programs">%s
    </div>
  </div>
</section>''' % pcards
    return subpage('programs.html', inner)


def build_homecare_hub():
    lines = ''
    for i, f in enumerate(['homecare-basic.html', 'homecare-functional.html', 'homecare-premium.html']):
        d = HOMECARE[f]
        imgs = ''.join('<img src="assets/img/prod-%s-%d.jpg" alt="%s" loading="lazy">' % (d['img'], k, E(d['items'][k-1][0])) for k in (1, 2, 3))
        lines += '''
      <a class="line-card reveal reveal-d%d" href="%s">
        <span class="line-card__tag">%s</span>
        <h2>%s</h2>
        <p>%s</p>
        <div class="line-card__prods">%s</div>
        <div class="line-card__foot"><span><b>%d개 제품</b> 보기</span><span class="text-link">라인 선택 %s</span></div>
      </a>''' % (i + 1, f, d['tag'], E(d['title']), E(d['short']), imgs, len(d['items']), icon('arrow'))
    inner = '''
<section class="section">
  <div class="container">
    <div class="sec-head sec-head--split reveal">
      <div>
        <span class="eyebrow">Homecare Cosmetics</span>
        <h2 class="title">관리 효과를 집에서도,<br>세레니끄 <em>홈케어 라인</em></h2>
        <p class="lead">피부 컨디션과 관리 목적에 따라 3가지 라인으로 구성되어 있습니다. 라인을 선택해 제품별 상세 정보를 확인하세요.</p>
      </div>
      <a class="btn btn--line" href="%s" target="_blank" rel="noopener">스마트스토어 바로가기 %s</a>
    </div>
    <div class="lines">%s
    </div>
  </div>
</section>''' % (SITE['store'], icon('arrow'), lines)
    return subpage('homecare.html', inner)


# =========================================================
# STEP 3 & 4 : DETAIL PAGES
# =========================================================
def build_program(f):
    d = PROGRAMS[f]
    cols = d['cols']
    has_membership = cols[1] == '회원가'
    note = '<p class="lead" style="font-size:14px;margin-top:16px">※ %s</p>' % E(d['note']) if d.get('note') else ''
    if f == 'program-slim.html':
        note += '<a class="text-link slim-gallery-link" href="sns.html#slim-gallery">슬리밍 전후 사진 보기 %s</a>' % icon('arrow')

    selector_cards = ''
    tabs = ''
    courses = ''
    for i, c in enumerate(d['courses']):
        selected = ' is-on' if i == 0 else ''
        active = 'true' if i == 0 else 'false'
        main_price = ('회원 ' if has_membership else '4회 ') + c['price'][1]
        selector_cards += '''
      <button class="csel%s" type="button" data-course="%d" aria-pressed="%s" aria-controls="course-%d">
        <strong class="csel__name">%s</strong>
        <span class="csel__time">%s</span>
        <span class="csel__rec">%s</span>
        <span class="csel__price"><b>%s</b> <small>1회 %s</small></span>
      </button>''' % (selected, i, active, i, E(c['name']), E(c['time']), E(c['rec']), E(main_price), E(c['price'][0]))
        tabs += '''
      <button type="button" role="tab" id="tab-%d" data-course="%d" class="course-tab%s"
              aria-controls="course-%d" aria-selected="%s" tabindex="%d">%s</button>''' % (
            i, i, selected, i, active, 0 if i == 0 else -1, E(c['name']))
        prices = ''.join('<div%s><dt>%s</dt><dd>%s</dd></div>' % (
            ' class="m"' if col == '회원가' else '', E(col), E(price))
            for col, price in zip(cols, c['price']))
        steps = ''
        if c['steps']:
            steps = '<p class="course__steps-title">관리 순서</p><ol class="flow">%s</ol>' % ''.join('<li>%s</li>' % E(s) for s in c['steps'])
        if c.get('points'):
            steps += '<p class="course__steps-title">이런 분께 추천</p><ul class="checklist">%s</ul>' % ''.join('<li>%s%s</li>' % (icon('check'), E(s)) for s in c['points'])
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
        <div class="course__cta">
          <a class="btn btn--wine" href="%s" target="_blank" rel="noopener">이 코스 예약하기 %s</a>
          <a class="btn btn--line" href="%s" target="_blank" rel="noopener">카카오톡 문의</a>
        </div>
    </article>''' % (selected, i, i, icon('clock'), E(c['time']), prices,
                     ''.join('<span>#%s</span>' % E(k) for k in c['kw']),
                     E(c['rec']), ''.join('<p>%s</p>' % E(paragraph) for paragraph in c['desc']), steps,
                     ''.join('<span>%s%s</span>' % (icon('check'), E(x)) for x in c['icons']),
                     SITE['booking'], icon('arrow'), SITE['kakao'])

    inner = '''
<section class="section--tight program-detail">
  <div class="container">
    <div class="sec-head reveal">
      <h2 class="title">%s</h2>
      <p class="lead">%s</p>
%s
    </div>
    <div class="csel-grid" role="group" aria-label="코스별 시간과 가격">%s
    </div>
    <div id="courses">
      <div class="course-tabs" role="tablist" aria-label="코스 상세 보기">%s
      </div>
%s
    </div>
  </div>
</section>''' % (d['headline'], E(d['lead']), note, selector_cards, tabs, courses)
    return subpage(f, inner)


def build_homecare(f):
    d = HOMECARE[f]
    cards = ''
    for i, (name, vol, m, n, desc) in enumerate(d['items'], 1):
        img_src = 'assets/img/prod-%s-%d.jpg' % (d['img'], i)
        cards += '''
      <button class="prod prod--btn reveal reveal-d%d" type="button"
        data-pmodal-name="%s" data-pmodal-vol="%s" data-pmodal-m="%s원" data-pmodal-n="정상가 %s원"
        data-pmodal-desc="%s" data-pmodal-img="%s">
        <div class="prod__img"><span class="prod__vol">%s</span><img src="%s" alt="세레니끄 %s" loading="lazy"></div>
        <div class="prod__body">
          <h3>%s</h3>
          <div class="prod__price"><span class="m"><small>회원가</small>%s원</span><span class="prod__more">상세보기 %s</span></div>
        </div>
      </button>''' % ((i - 1) % 3 + 1, E(name), E(vol), E(m), E(n), E(desc), img_src,
                      E(vol), img_src, E(name), E(name), E(m), icon('arrow'))
    inner = '''
<section class="section">
  <div class="container">
    <div class="sec-head sec-head--split reveal">
      <div><span class="eyebrow">%s</span><h2 class="title">%s</h2><p class="lead">%s</p></div>
      <a class="btn btn--dark" href="%s" target="_blank" rel="noopener">스마트스토어에서 구매 %s</a>
    </div>
    <div class="prod-grid">%s
    </div>
    <p class="lead" style="font-size:14px;margin-top:40px">※ 회원가는 세레니끄 멤버십 회원에게 적용됩니다. 제품을 클릭하시면 정상가와 상세 효능을 확인하실 수 있습니다.</p>
  </div>
</section>''' % (d['tag'].title(), d['headline'], E(d['lead']), SITE['store'], icon('arrow'), cards)
    return subpage(f, inner)


def build_about():
    feats = ''.join('<div class="feature reveal reveal-d%d"><span class="feature__num">POINT %s</span><h3>%s</h3><ul>%s</ul></div>'
                    % (i + 1, n, t, ''.join('<li>%s%s</li>' % (icon('check'), E(x)) for x in items)) for i, (n, t, items) in enumerate(FEATURES))
    steps = ''.join('<div class="step reveal reveal-d%d"><div class="step__num">%s</div><h3>%s</h3><ul>%s</ul></div>'
                    % (i + 1, n, E(t), ''.join('<li>%s</li>' % E(x) for x in items)) for i, (n, t, items) in enumerate(SYSTEM))
    inner = '''
<section class="section">
  <div class="container story">
    <div class="reveal"><img src="assets/img/hero2.webp" alt="관리사가 등과 어깨를 마사지하는 모습" style="object-position:75%% center"></div>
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
</section>''' % (icon('arrow'), feats, steps)
    return subpage('about.html', inner)


def build_history():
    tl = ''.join('<div class="tl reveal"><div class="tl__year">%s</div><div class="tl__body"><h3>%s</h3><p>%s</p></div></div>'
                 % (y, E(t), E(s)) for y, t, s in HISTORY)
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
    return subpage('history.html', inner)


def build_location():
    inner = '''
<section class="section">
  <div class="container">
    <div class="sec-head sec-head--split reveal">
      <div><span class="eyebrow">Location</span><h2 class="title">세레니끄 산본점<br><em>오시는 길</em></h2></div>
      <a class="btn btn--line" href="https://map.naver.com/p/search/%%EC%%84%%B8%%EB%%A0%%88%%EB%%8B%%88%%EB%%81%%84%%20%%EC%%82%%B0%%EB%%B3%%B8%%EC%%A0%%90" target="_blank" rel="noopener">네이버 지도로 보기 %s</a>
    </div>
    <div class="map-wrap reveal"><iframe src="%s" loading="lazy" title="세레니끄 산본점 지도" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
    <div class="loc-cards">
      <div class="loc-card reveal">%s<h3>매장 위치</h3><p>%s</p></div>
      <div class="loc-card reveal reveal-d1">%s<h3>운영 시간</h3><ul>%s</ul><p style="font-size:14px">%s</p></div>
      <div class="loc-card reveal reveal-d2">%s<h3>연락처</h3><ul><li><b>전화</b><a href="tel:%s">%s</a></li><li><b>이메일</b><a href="mailto:%s">%s</a></li></ul></div>
    </div>
    <div class="reveal" style="margin-top:50px">%s</div>
  </div>
</section>''' % (icon('arrow'), SITE['map'], icon('location'), E(SITE['addr']),
                 icon('clock'), ''.join('<li><b>%s</b>%s</li>' % (E(a), E(b)) for a, b in SITE['hours']), E(SITE['parking']),
                 icon('phone'), SITE['tel'], SITE['tel'], SITE['email'], SITE['email'], channel_btns())
    return subpage('location.html', inner)


def membership_tables_html():
    def mtable(rows, first):
        head = '<tr><th>등급</th><th>적립금</th><th>추가 서비스</th><th>이용가</th></tr>'
        body = ''.join('<tr style="cursor:default"><td class="n">%s</td><td class="p">%s</td><td>%s</td><td>%s</td></tr>' % r for r in rows)
        return '<div><p style="font-weight:600;color:var(--ink)">%s</p><div class="table-scroll"><table class="price-table price-table--membership" style="margin-top:12px"><thead>%s</thead><tbody>%s</tbody></table></div></div>' % (first, head, body)
    return (mtable(MEMBERSHIP_NEW, '신규 멤버십') + mtable(MEMBERSHIP_RE, '재연장 혜택 (잔액 30만원 이상일 때 충전)') +
            '<p style="font-size:14px">※ 현금 사용 시 결제액의 10%%가 적립됩니다. &nbsp;<a class="text-link" href="#" data-lightbox="assets/img/faq-1.jpg">원본 안내 이미지 보기 %s</a></p>' % icon('zoom'))


def build_faq():
    def ptable():
        out = ''
        for f, _, _, _, _, _ in subs_in('program'):
            d = PROGRAMS[f]
            out += '<tr style="cursor:default"><td colspan="3" style="font-weight:700;color:var(--wine);background:var(--cream)"><a href="%s">%s →</a></td></tr>' % (f, E(d['title']))
            for c in d['courses']:
                if d['cols'][1] == '회원가':
                    out += '<tr style="cursor:default"><td>%s <small style="color:var(--taupe)">(%s)</small></td><td class="p"><del>%s</del></td><td class="p m">%s</td></tr>' % (E(c['name']), E(c['time']), c['price'][0], c['price'][1])
                else:
                    packages = ''.join('<span>%s %s</span>' % (E(label), E(price))
                                       for label, price in zip(d['cols'][1:], c['price'][1:]))
                    out += '<tr style="cursor:default"><td>%s <small style="color:var(--taupe)">(%s)</small></td><td colspan="2" class="packages">%s</td></tr>' % (E(c['name']), E(c['time']), packages)
        return '<div class="table-scroll"><table class="price-table"><thead><tr><th>프로그램</th><th>1회 이용가</th><th>회원가</th></tr></thead><tbody>%s</tbody></table></div>' % out

    items = ''
    for i, (q, a, extra, topic) in enumerate(FAQ):
        ex = ''
        if extra == 'membership':
            ex = membership_tables_html()
        elif extra == 'prices':
            ex = ptable() + '<p style="font-size:14px"><a class="text-link" href="programs.html">프로그램별 상세 안내 %s</a></p>' % icon('arrow')
        items += '''
      <div class="acc__item" data-faq-topic="%s">
        <button class="acc__q" type="button" aria-expanded="false"><span class="q">Q%02d</span><span>%s</span><span class="pm"></span></button>
        <div class="acc__a"><div><div class="acc__a-inner"><p>%s</p>%s</div></div></div>
      </div>''' % (topic, i + 1, E(q), E(a), ex)

    inner = '''
<section class="section--tight" id="contact">
  <div class="container">
    <div class="sec-head sec-head--center reveal">
      <span class="eyebrow eyebrow--center">Contact & Reservation</span>
      <h2 class="title">1:1 상담 및 예약 채널</h2>
      <p class="lead">편하신 방법으로 문의해 주시면 전문 컨설턴트가 친절히 안내해 드립니다.</p>
    </div>
    <div class="loc-cards reveal" style="margin-top:0">
      <a class="loc-card loc-card--link" href="%s" target="_blank" rel="noopener">
        %s<h3>카카오톡 1:1 상담</h3>
        <p>관리 추천, 가격, 이벤트 등 궁금한 점을 카톡으로 편하게 문의하세요.</p>
        <p><span class="text-link">카카오톡 상담 열기 %s</span></p>
      </a>
      <a class="loc-card loc-card--link" href="%s" target="_blank" rel="noopener">
        %s<h3>네이버 실시간 예약</h3>
        <p>원하시는 날짜와 시간대를 선택해 간편하게 예약하실 수 있습니다.</p>
        <p><span class="text-link">네이버 예약 바로가기 %s</span></p>
      </a>
      <div class="loc-card">
        %s<h3>전화 문의 · 매장 안내</h3>
        <p><b style="font-size:20px;color:var(--ink)"><a href="tel:%s">%s</a></b></p>
        <p style="font-size:14.5px">평일 11:00–21:00 · 토/공휴일 10:00–19:00</p>
        <p><a class="text-link" href="location.html">오시는 길 · 주차 안내 %s</a></p>
      </div>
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
</section>''' % (SITE['kakao'], icon('chat'), icon('arrow'),
                 SITE['booking'], icon('calendar'), icon('arrow'),
                 icon('phone'), SITE['tel'], SITE['tel'], icon('arrow'),
                 items)
    return subpage('faq.html', inner)


# Each image contains two equally sized panels, before on the left and after on the right.
SKIN_EXAMPLES = [
    ('dry', '건조함과 각질', '세안 뒤 입가가 당기고 화장이 들뜬다면, 입술 옆의 잔각질과 볼의 윤기를 살펴보세요.'),
    ('pores', '피지와 모공', '코 주변이 번들거릴 때 눈에 띄는 피지와 콧방울 옆 피부결을 비교해 보세요.'),
    ('tone', '고르지 않은 피부 톤', '광대 위에 작은 잡티가 모여 보일 때, 주변 피부와의 색 차이를 살펴보세요.'),
    ('lines', '눈가 잔주름', '건조한 날 더 도드라져 보이는 눈꼬리 주변의 가는 선과 피부결을 비교해 보세요.'),
    ('redness', '볼의 붉은기', '온도 변화에 볼이 쉽게 붉어질 때, 광대 주변의 붉은 기가 도는 범위와 색을 비교해 보세요.'),
    ('blemishes', '턱 주변 트러블', '턱선에 작은 트러블이 올라왔을 때 보이는 붉은 자국과 피부 표면을 살펴보세요.'),
]


SLIM_EXAMPLES = [
    ('waist', '복부와 허리', '옆모습에서 허리선과 아랫배를 따라 티셔츠가 어떻게 떨어지는지 살펴보세요.'),
    ('arms', '팔뚝과 등', '팔을 편하게 내린 뒷모습에서 어깨부터 팔꿈치까지 이어지는 선과 등 쪽 옷의 주름을 비교해 보세요.'),
    ('legs', '허벅지와 종아리', '정면에서 허벅지 바깥쪽부터 무릎을 지나 종아리로 이어지는 다리 라인을 살펴보세요.'),
]


def gallery_cards(group, items):
    before, after = ('슬리밍 전', '슬리밍 후') if group == 'slim' else ('관리 전', '관리 후')
    return ''.join(f'''
      <figure class="skin-card">
        <button type="button" class="skin-pair" aria-haspopup="dialog" aria-labelledby="{group}-{key} skin-zoom">
          <img src="assets/img/{group}-{key}.webp" width="1536" height="1024" loading="lazy" decoding="async" alt="{E(label)}">
          {icon('zoom')}
          <span class="skin-labels"><span>{before}</span><span>{after}</span></span>
        </button>
        <figcaption><h3 id="{group}-{key}">{E(label)}</h3><p>{E(detail)}</p></figcaption>
      </figure>''' for key, label, detail in items)


def comparison_gallery(preview=False):
    title = 'Before- after 갤러리' if preview else '피부 고민별 관리 전후 예시'
    cards = gallery_cards('skin', SKIN_EXAMPLES[:2] if preview else SKIN_EXAMPLES)
    if preview:
        cards += gallery_cards('slim', SLIM_EXAMPLES[:1])
    more = ('<a href="sns.html#skin-gallery" class="text-link">갤러리 전체 보기 %s</a>'
            % icon('arrow')) if preview else ''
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
    if not preview:
        sections += f'''
<section class="skin-gallery" id="slim-gallery" aria-labelledby="slim-title">
  <div class="container">
    <div class="skin-heading">
      <h2 class="title" id="slim-title">부위별 슬리밍 전후 예시</h2>
      <a href="program-slim.html" class="text-link">슬리밍 프로그램 보기 {icon('arrow')}</a>
    </div>
    <div class="skin-grid">{gallery_cards('slim', SLIM_EXAMPLES)}
    </div>
  </div>
</section>'''
    return sections + f'''
    <dialog class="skin-viewer" aria-labelledby="skin-title">
      <div class="skin-toolbar">
        <button type="button" data-dir="-1" aria-label="이전 사진">{icon('left')}</button>
        <span class="skin-index"></span>
        <button type="button" data-dir="1" aria-label="다음 사진">{icon('right')}</button>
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


def build_gallery():
    cards = [
        ('channel-blog.png', '블로그 채널', 'Naver Blog', '관리 후기와 피부 정보를 전해드립니다.', SITE['blog']),
        ('channel-youtube.svg', '유튜브 채널', 'YouTube', '셀크리닉TV에서 관리 영상을 만나보세요.', SITE['youtube']),
        ('channel-instagram.png', '인스타그램', 'Instagram', '산본점의 일상과 이벤트 소식', SITE['insta']),
    ]
    html_cards = ''.join('<a class="sns-card reveal reveal-d%d" href="%s" target="_blank" rel="noopener"><img src="assets/img/%s" alt=""><h3>%s</h3><p class="en">%s</p><p>%s</p><span class="text-link">채널 바로가기 %s</span></a>'
                         % (i + 1, u, img, E(t), en, E(d), icon('arrow')) for i, (img, t, en, d, u) in enumerate(cards))
    html_cards += '<a class="sns-card reveal reveal-d4" href="%s" target="_blank" rel="noopener"><img src="assets/img/channel-kakao.png" alt=""><h3>카카오톡 채널</h3><p class="en">Kakao Channel</p><p>1:1 상담 및 예약 문의</p><span class="text-link">상담 시작하기 %s</span></a>' % (SITE['kakao'], icon('arrow'))
    inner = comparison_gallery() + '''
<section class="section--tight" id="channels">
  <div class="container">
    <div class="sec-head sec-head--center reveal">
      <span class="eyebrow eyebrow--center">Follow Us</span>
      <h2 class="title">세레니끄 산본점 공식 채널</h2>
    </div>
    <div class="sns-grid">%s</div>
  </div>
</section>''' % html_cards
    # Preserve links to the former social channels page.
    return subpage('sns.html', inner)


def build_event():
    inner = '''
<section class="section" id="monthly-event">
  <div class="container">
    <div class="event-hero reveal">
      <img src="assets/img/event-bg.webp" alt="이달의 이벤트">
      <div class="event-hero__body">
        <span class="eyebrow">Monthly Event</span>
        <h2 class="title">이달의 <em>이벤트</em></h2>
        <p class="lead">매월 새롭게 준비되는 세레니끄 산본점만의 특별한 혜택을 만나보세요. 진행 중인 이벤트는 카카오톡 채널과 인스타그램에서 가장 빠르게 안내해 드립니다.</p>
        <div class="channel-btns">
          <a class="ch-btn ch-btn--kakao" href="%s" target="_blank" rel="noopener"><img src="assets/img/btn-kakao.png" alt="">이벤트 문의</a>
          <a class="ch-btn ch-btn--store" href="%s" target="_blank" rel="noopener">%s인스타그램</a>
        </div>
      </div>
    </div>
  </div>
</section>
<section class="section bg-cream" id="membership-benefit">
  <div class="container">
    <div class="sec-head sec-head--center reveal"><span class="eyebrow eyebrow--center">Membership Benefit</span><h2 class="title">멤버십 회원 <em>상시 혜택</em></h2></div>
    <div class="features">
      <div class="feature reveal"><span class="feature__num">BENEFIT 01</span><h3>전 프로그램<br>회원가 적용</h3><ul><li>%s웰컴 등급 이상 모든 관리 회원가</li><li>%s트라이얼 멤버십은 1회 이용가 10%% 할인</li></ul></div>
      <div class="feature reveal reveal-d1"><span class="feature__num">BENEFIT 02</span><h3>등급별<br>추가 서비스 적립</h3><ul><li>%s웰컴 0~10만원부터 로얄 20~70만원까지</li><li>%s재연장 시 추가 혜택 (잔액 30만원 이상 충전)</li></ul></div>
      <div class="feature reveal reveal-d2"><span class="feature__num">BENEFIT 03</span><h3>현금 결제 시<br>10%% 적립</h3><ul><li>%s현금 사용 시 결제액의 10%% 적립</li><li>%s매 관리 시 적립금에서 차감</li></ul></div>
    </div>
    <div class="acc acc--card reveal" style="margin-top:36px">
      <div class="acc__item">
        <button class="acc__q" type="button" aria-expanded="false"><span class="q q--guide">GUIDE</span><span>멤버십 등급별 상세 적립 · 혜택표 보기</span><span class="pm"></span></button>
        <div class="acc__a"><div><div class="acc__a-inner">%s</div></div></div>
      </div>
    </div>
  </div>
</section>''' % (SITE['kakao'], SITE['insta'], icon('insta'),
                 icon('check'), icon('check'), icon('check'), icon('check'), icon('check'), icon('check'),
                 membership_tables_html())
    return subpage('event.html', inner)


# =========================================================
def main():
    out = {
        'index.html': build_home(),
        'brand.html': build_brand_hub(),
        'programs.html': build_programs_hub(),
        'homecare.html': build_homecare_hub(),
        'about.html': build_about(),
        'history.html': build_history(),
        'location.html': build_location(),
        'faq.html': build_faq(),
        'sns.html': build_gallery(),
        'event.html': build_event(),
    }
    for f in PROGRAMS:
        out[f] = build_program(f)
    for f in HOMECARE:
        out[f] = build_homecare(f)
    seo.write_discovery(ROOT, out)
    for name, src in out.items():
        with open(os.path.join(ROOT, name), 'w', encoding='utf-8') as fp:
            fp.write(src)
        print('wrote', name)


if __name__ == '__main__':
    main()
