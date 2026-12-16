# -*- coding: utf-8 -*-
"""
CELLENIQUE SANBON — static site generator (Step-by-step progressive hierarchy).
Run:  python build.py   -> writes all *.html files next to this script.
"""
import os, html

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
    'addr2': '(군포시 광정로 11 · 한숲스포츠센터 지하 1층 운동센터)',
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
    ('sns', 'sns.html', 'SNS', 'Official Channels', 'sns', 'hero3.webp',
     '블로그, 유튜브, 인스타그램에서 산본점의 새로운 소식을 만나보세요.', '블로그 · 유튜브 · 인스타그램'),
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
    'sns': '<rect x="3.2" y="3.2" width="17.6" height="17.6" rx="5"/><circle cx="12" cy="12" r="4.6"/><circle class="accent" cx="17.4" cy="6.7" r=".65"/>',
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
PROGRAMS = {
    'program-face.html': {
        'title': '얼굴관리', 'menu': '얼굴관리 (목·가슴 포함)', 'en': 'Facial Care', 'card': 'prog-face.webp',
        'headline': '피부 타입과 고민에 맞춘 케어로<br>피부 컨디션을 <em>회복 · 유지</em>시켜 드립니다.',
        'lead': '보습, 진정, 리프팅, 탄력 강화 등 다양한 효과로 건강한 피부 만들기를 도와드립니다. 아래 코스를 선택하시면 상세 순서와 가격을 보실 수 있습니다.',
        'short': '피부 타입과 고민에 맞춘 1:1 케어로 피부 컨디션을 회복·유지시켜 드립니다.',
        'from': '회원 7만원~',
        'cols': ['1회 이용가', '회원가'],
        'courses': [
            dict(name='기초유지관리', en='Basic Care', price=['8만원', '7만원'], time='40분', sheet='face-1.jpg',
                 rec='현재는 좋지만 꾸준히 기초관리를 하실 분',
                 kw=['건강한 피부 유지', '노화예방', '피로회복'],
                 desc='건강한 피부 유지를 위한 기초 보습 케어 프로그램으로, 꾸준한 관리를 통해 피부 노화의 속도를 늦추고 더욱 생기 있는 피부를 유지할 수 있게 도와 드립니다.',
                 steps=['클렌징', '피부진단', '효소필링', '활성강화 사전 부스터', '페이스 순환관리', '고보습 콜라겐마스크', '넥 림프관리', '마무리(토너, 크림, 선에센스)'],
                 icons=['수분 관리', '피부결 정리']),
            dict(name='맞춤개선관리', en='Custom Solution', price=['11만원', '9만원'], time='1시간', sheet='face-2.jpg',
                 rec='요즘 피부가 많이 안 좋아져서 고민인 분',
                 kw=['건조·칙칙', '주름·탄력', '미백·잡티', '민감·자극', '트러블'],
                 desc='건조함, 주름, 탄력 저하, 붉은 피부 등 피부 전반적인 고민 개선에 도움을 주는 집중 케어입니다. 피부 진피층까지 흡수되는 코리아나만의 특화 제품과 숙련된 리프팅 테크닉으로 건강한 피부 회복을 도와드립니다.',
                 steps=['클렌징', '피부진단', '피부타입별 필링', '활성강화 사전 부스터', '페이스 리프팅관리', '피부타입별 맞춤앰플', '고보습 콜라겐마스크', '가슴 데콜테', '넥 림프관리', '마무리(토너, 크림, 선에센스)'],
                 icons=['미백/보습', '탄력/리프팅', '진정/시술 후', '트러블(홍조·여드름·블랙헤드)']),
            dict(name='작은얼굴관리', en='Small Face', price=['13만원', '11만원'], time='1시간', sheet='face-3.jpg',
                 rec='작고 부드러운 입체 라인을 갖고 싶은 분',
                 kw=['피부관리 & 작은얼굴', '비대칭관리'],
                 desc='얼굴의 부기와 노폐물 배출을 도와 한층 가벼워진 페이스라인, 목 · 어깨 · 등의 긴장을 풀어 얼굴선의 균형과 입체감을 주는 프로그램입니다. 뭉친 근육과 림프 순환을 케어해 매끄럽고 탄력 있는 얼굴 라인 완성을 도와드립니다.',
                 steps=['클렌징', '피부진단', '스페셜 저자극 필링', '활성강화 사전 부스터', '특수 윤곽라인 관리', '피부타입별 맞춤앰플', '고보습 콜라겐마스크', '가슴 데콜테', '넥 림프관리', '마무리(토너, 크림, 선에센스)'],
                 icons=['작은 얼굴', '화이트닝', 'V리프팅', '탄력/리프팅']),
            dict(name='윤곽스페셜', en='Contour Special', price=['16만원', '13만원'], time='1시간 10분', sheet='face-4.jpg',
                 rec='생기 있고 볼륨감 있는 얼굴을 원하시는 분',
                 kw=['피부관리 & 작은얼굴', '꺼진 부위 볼륨업', '주름관리'],
                 desc='시간의 흐름으로 인한 볼륨 꺼짐, 탄력 저하, 얼굴 비대칭 등 복합적인 고민을 효과적으로 케어해주는 프로그램입니다. 작은 얼굴, 동안 얼굴, 피부 톤 개선, V라인 리프팅을 위한 특수 테크닉으로 눈에 띄는 변화를 경험하실 수 있습니다.',
                 steps=['클렌징', '피부진단', '스페셜 저자극 필링', '활성강화 사전 부스터', '페이스 리프팅관리', '특수 윤곽라인 관리', '고영양 시트마스크', '가슴 데콜테', '넥 림프관리', '마무리(토너, 크림, 선에센스)'],
                 icons=['꺼짐 볼륨업', '화이트닝', 'V리프팅', '작은 얼굴']),
        ],
    },
    'program-body.html': {
        'title': '바디순환관리', 'menu': '바디순환관리', 'en': 'Aroma Body', 'card': 'prog-body.webp',
        'headline': '지친 일상 속, 전문가의 손끝으로<br>깊은 <em>이완</em>을 선사하는 힐링 테라피',
        'lead': '피부에 좋은 오일과 1:1 수기 림프순환 케어. 부분 집중부터 전신까지, 원하시는 코스를 선택해 상세 내용을 확인하세요.',
        'short': '피부에 좋은 오일과 전문가의 손끝으로 깊은 이완을 선사하는 아로마 힐링 테라피.',
        'from': '회원 9만원~',
        'cols': ['1회 이용가', '회원가'],
        'courses': [
            dict(name='아로마 부분집중 50', en='Aroma Focus 50', price=['11만원', '9만원'], time='50분', sheet='body-1.jpg',
                 rec='짧은 시간 안에 불편한 부위를 빠르게 해소하고 싶은 분', kw=['부분 집중', '빠른 피로 해소'],
                 desc='시간 내 하체, 상체 전신관리가 가능하지만 딱 필요한 부위를 골라 집중 케어를 추천드립니다. 제한된 시간 내에 확실한 릴렉싱으로 피로를 빠르게 풀어드립니다.',
                 steps=['하체 후면관리', '상체 후면관리 또는 특정 부위 집중케어'], icons=['상체 관리', '허벅지', '복부', '종아리']),
            dict(name='아로마 전신 90', en='Aroma Full 90', price=['18만원', '15만원'], time='1시간 30분', sheet='body-2.jpg',
                 rec='정체된 몸의 혈류와 림프의 흐름을 원활하게, 깊은 이완과 회복이 필요한 분', kw=['후면 집중', '근육 이완', '건강 회복'],
                 desc='등, 허리, 다리까지 꼼꼼하게 풀어주는 후면 집중 관리! 긴장된 근육을 부드럽게 이완해 일상의 피로를 가볍게 하고 건강 회복을 도와드립니다.',
                 steps=['하체 후면관리', '상체 후면관리 또는 필요한 부위 집중관리'], icons=['상체 관리', '하체 관리', '복부', '종아리']),
            dict(name='아로마 전신 120', en='Aroma Full 120', price=['27만원', '22만원'], time='2시간', sheet='body-3.jpg',
                 rec='상체·하체, 전면·후면까지 꼼꼼한 관리로 깊은 이완을 원하시는 분', kw=['전신 케어', '노폐물 관리', '깊은 휴식'],
                 desc='상체부터 하체, 전면과 후면까지 전신을 빈틈없이 케어해 드리는 깊이 있는 힐링 프로그램입니다. 시간이 흐를수록 쌓이는 피로를 풀어주고, 노폐물 관리까지 도와주는 진짜 쉼과 회복을 경험하실 수 있습니다.',
                 steps=['하체 후면관리', '상체 후면관리', '상체 전면관리 또는 필요한 부위 집중관리'], icons=['상체 관리', '하체 관리', '복부', '종아리']),
        ],
    },
    'program-total.html': {
        'title': '얼굴·바디 종합관리', 'menu': '얼굴·바디 종합관리', 'en': 'Face & Body', 'card': 'prog-total.webp',
        'headline': '얼굴과 바디를 동시에,<br>목적에 따라 선택하는 <em>토탈 케어</em>',
        'lead': '얼굴관리 시간과 바디관리 시간의 비중을 달리하여 목적에 맞게 선택할 수 있는 복합 프로그램입니다.',
        'short': '얼굴과 바디의 비중을 달리하며 목적에 따라 선택하는 1:1 토탈 윤곽 케어.',
        'from': '회원 10만원~',
        'cols': ['1회 이용가', '회원가'],
        'courses': [
            dict(name='힐링패키지', en='Healing Package', price=['12만원', '10만원'], time='1시간', sheet='total-1.jpg',
                 rec='짧은 시간 내 얼굴과 몸을 동시에 케어하고 싶은 분', kw=['기초피부관리', '등관리 (다리 변경 가능)'],
                 desc='등 관리를 통한 피로 회복과 얼굴 보습 관리를 효율적인 시간과 합리적인 가격으로 동시에 받을 수 있는 가성비 높은 프로그램입니다.',
                 steps=['어깨관리', '등관리(허리라인까지)', '클렌징', '피부진단', '효소필링', '활성강화 사전 부스터', '페이스 순환관리', '고보습 콜라겐마스크', '넥 림프관리', '마무리(토너, 크림, 선에센스)'],
                 icons=['세미 등관리', '두피 관리', '보습관리', '옆목관리']),
            dict(name='스페셜페이스', en='Special Face', price=['19만원', '15만원'], time='1시간 30분', sheet='total-2.jpg',
                 rec='얼굴 고민 개선과 등 전체 관리로 회복이 필요하신 분', kw=['피부고민 개선', '등관리 (다리 변경 가능)'],
                 desc='등 전체와 힙라인까지 깊이 있게 풀어주어, 마치 전신관리를 받은 듯한 피로 회복과 순환 개선 효과를 선사합니다. 여기에 얼굴 진피 관리와 리프팅까지 더해져, 몸과 얼굴을 동시에 케어하는 토탈 프로그램입니다.',
                 steps=['어깨·등관리(힙라인까지)', '클렌징', '피부진단', '피부타입별 필링', '활성강화 사전 부스터', '페이스 리프팅관리', '피부타입별 앰플', '고보습 콜라겐마스크', '가슴 데콜테', '넥 림프관리', '마무리(토너, 크림, 선에센스)'],
                 icons=['풀 등관리', '두피 관리', '리프팅관리', '옆목 & 가슴관리']),
            dict(name='스페셜바디', en='Special Body', price=['24만원', '20만원'], time='2시간', sheet='total-3.jpg',
                 rec='전신의 피로 해소와 피부 기초케어가 함께 필요한 분', kw=['상·하체 바디관리', '기초피부관리'],
                 desc='상·하체 전신 아로마관리를 통해 신체 밸런스를 회복하고, 림프 자극과 순환관리로 노폐물 배출을 도와줍니다. 바디 관리와 함께 피부 보습 케어까지 더해진, 효과적인 토탈 힐링 프로그램입니다.',
                 steps=['하체 림프 바디관리', '상체 림프 바디관리', '얼굴 클렌징', '피부진단', '효소필링', '활성강화 사전 부스터', '페이스 순환관리', '고보습 콜라겐마스크', '넥 림프관리', '마무리(토너, 크림, 선에센스)'],
                 icons=['하체 관리', '상체 관리', '얼굴 보습관리', '옆목관리']),
        ],
    },
    'program-slim.html': {
        'title': '슬림바디관리', 'menu': '슬림바디 (붓기·라인관리)', 'en': 'Slimming', 'card': 'prog-slim.webp',
        'headline': '붓기 제거부터 군살 정리,<br><em>탄력 개선</em>까지!',
        'lead': '관리 범위에 따라 더욱 선명하고 균형 잡힌 바디라인이 될 수 있게 도와드립니다.',
        'short': '고주파 석션과 수기 테크닉으로 붓기·군살을 정리하는 1:1 맞춤 슬리밍.',
        'from': '회원 13만원~',
        'cols': ['1회 이용가', '회원가'],
        'courses': [
            dict(name='슬리밍 부분집중', en='Slim Focus 60', price=['16만원', '13만원'], time='1시간', sheet='slim-1.jpg',
                 rec='원하는 부위의 군살과 부종을 빠르게 집중 관리하고 싶은 분', kw=['고주파 석션', '사이즈 감소', '부종 완화'],
                 desc='고주파 석션으로 원하는 부위를 집중 케어하여 사이즈 감소에 도움을 줍니다. 짧은 시간에도 탄력 개선과 부종 완화 효과를 경험하실 수 있습니다.',
                 steps=['하체관리', '상체관리 또는 특정 부위 집중케어'], icons=['허리·복부', '허벅지', '팔뚝', '탄력개선']),
            dict(name='슬리밍 전신 90', en='Slim Full 90', price=['22만원', '18만원'], time='1시간 30분', sheet='slim-2.jpg',
                 rec='몸의 순환과 부종 완화에 효과적인 실속형 프로그램이 필요한 분', kw=['라인 정리', '순환 촉진', '수기 테크닉'],
                 desc='상체 또는 하체 중심의 집중 관리로 라인을 정리하고 순환 촉진을 도와줍니다. 고주파 석션과 수기 테크닉이 결합돼 슬리밍 효과를 더욱 높여줍니다.',
                 steps=['하체 후면관리', '상체 후면관리 또는 필요한 부위 집중관리'], icons=['허리·복부', '허벅지', '팔뚝', '탄력개선']),
            dict(name='슬리밍 전신 120', en='Slim Full 120', price=['29만원', '24만원'], time='2시간', sheet='slim-3.jpg',
                 rec='전체 바디라인 정리와 일상의 피로까지 모두 해소하고 싶은 분', kw=['전신 슬리밍', '군살 제거', '바디라인 정돈'],
                 desc='고주파 석션과 수기 테크닉을 활용한 전신 집중 슬리밍 프로그램입니다. 군살 제거부터 순환 개선, 바디라인 정돈까지 한 번에 관리받고 싶은 분께 추천드립니다.',
                 steps=['하체 후면관리', '상체 후면관리', '상체 전면관리 또는 필요한 부위 집중관리'], icons=['허리·복부', '허벅지', '팔뚝', '탄력개선']),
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
                 desc='호르몬의 변화와 신체 변화로 인해 발생하는 허리·골반 등의 문제 완화, 다리 부종, 혈액순환 개선을 도와드립니다. 림프 순환을 도와 노폐물 배출과 부종 감소를 유도하여 산모가 편안하게 출산할 수 있게 도와드립니다.',
                 steps=['하체 순환관리', '허리·골반 통증 완화 케어', '상체 순환관리', '얼굴 피부관리'], icons=['트러블관리', '심신안정', '전신순환관리', '하체부종관리']),
            dict(name='출산산후관리', en='Postnatal Care', price=['18만원', '15만원'], time='1시간 30분', sheet='maternity-2.jpg',
                 rec='출산 후 붓기, 체형 변화와 육아로 지친 몸에 회복이 필요하신 분', kw=['골반 균형', '부종 제거', '체형 교정'],
                 desc='출산으로 무너진 골반 균형과 처진 몸의 탄력을 집중 회복하고 부종 제거, 체형 교정, 순환 개선으로 빠른 일상 복귀를 지원합니다. 전문 테크닉으로 지친 산모의 몸과 마음에 활력을 찾게 도와드립니다.',
                 steps=['하체 후면관리', '골반관리 & 상체 후면관리', '상체 전면관리', '얼굴 보습관리'], icons=['체형관리', '가슴관리', '피부색소관리', '복부관리']),
        ],
    },
    'program-wedding.html': {
        'title': '스페셜 웨딩케어', 'menu': '스페셜 웨딩케어', 'en': 'Wedding Care', 'card': 'prog-wedding.webp',
        'headline': '특별한 날을 앞둔 당신을 위한<br>세레니끄의 <em>웨딩 관리 선물</em>',
        'lead': '얼굴 윤곽부터 드레스 핏까지, 원하는 라인과 피부 컨디션의 완벽한 준비를 도와드립니다.',
        'short': '얼굴 윤곽부터 드레스 핏까지, 예비 신부·신랑을 위한 웨딩 패키지.',
        'from': '4회 72만원~',
        'cols': ['1회', '4회', '8회', '10회'],
        'courses': [
            dict(name='웨딩 페이스핏', en='Wedding Face Fit', price=['18만원', '72만원', '136만원', '160만원'], time='1시간 30분', sheet='wedding-1.jpg',
                 rec='빛나는 얼굴 라인과 함께 노출되는 부위의 가벼운 바디관리를 받고 싶은 분', kw=['얼굴 윤곽 라인 중심', '바디 1부위 집중'],
                 desc='얼굴 라인을 예쁘게 잡아주는 브이라인·윤곽 관리입니다. 윤곽 + 리프팅 테크닉으로 붓기 제거 & 턱선 정리와 함께 노출이 많은 부위(승모, 복부, 팔뚝 등) 중 1부위를 선택하여 집중 관리해 드립니다.',
                 steps=[], points=['사진 찍을 때 얼굴이 크게 나오는 게 고민인 분', '얼굴 위주의 집중 관리가 필요한 예비신부'],
                 icons=['작은얼굴', '꺼진 볼 볼륨업', '승모근관리', '1곳 집중케어']),
            dict(name='웨딩 드레스핏', en='Wedding Dress Fit', price=['18만원', '72만원', '136만원', '160만원'], time='1시간 30분', sheet='wedding-2.jpg',
                 rec='아름다운 바디라인에 관심이 많고 가벼운 얼굴관리를 받고 싶은 분', kw=['바디라인 관리 중심', '얼굴 기초관리'],
                 desc='팔뚝, 등살, 복부, 옆구리, 승모근 등 드레스 노출 부위의 붓기와 탄력 개선으로 아름다운 핏 완성을 도와 드립니다. 얼굴은 진정·보습 중심의 기본 케어로 간단히 진행됩니다.',
                 steps=[], points=['드레스를 입었을 때 특정 부위가 부각될까 고민인 분', '본식이나 촬영을 앞두고 바디라인 정리가 급한 분'],
                 icons=['허리·복부', '허벅지', '팔뚝', '피부기초관리']),
            dict(name='웨딩 토탈케어', en='Wedding Total Care', price=['24만원', '96만원', '184만원', '220만원'], time='2시간', sheet='wedding-3.jpg',
                 rec='얼굴 라인과 바디 핏 모두 완성하여 자신 있는 웨딩을 준비하는 예비신부', kw=['피부고민', '얼굴 윤곽', '전신 바디관리'],
                 desc='얼굴 윤곽, 리프팅, 미백, 보습을 풀코스로 진행하고 바디 또한 드레스 노출 부위를 모두 포함한 라인관리입니다. 예식 / 촬영 전 완벽한 컨디션 관리에 도움을 드립니다.',
                 steps=[], points=['얼굴과 바디 모두 신경 쓰이는 예비신부', '특별한 날을 위해 제대로 관리받고 싶은 분'],
                 icons=['상체관리', '하체관리', '승모·목라인', '윤곽라인']),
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
     '프로그램별로 상이하지만, 일반적으로 얼굴 관리는 60~90분, 바디 관리는 50분~2시간 소요됩니다. 첫 방문 시 상담 시간까지 고려하여 여유 있게 시간을 비워두시는 것이 좋습니다.', None, 'guide'),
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


def layout(cur, title, desc, content, is_home=False):
    return '''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%s</title>
<meta name="description" content="%s">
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
<script src="assets/js/main.js"></script>
</body>
</html>
''' % (E(title), E(desc), 'is-home' if is_home else 'is-sub', header(cur), content, footer(), dock(), overlay(),
       SITE['store'], icon('arrow'), SITE['kakao'])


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
  <div class="phero__bg"><img src="assets/img/%s" alt=""></div>
  <div class="container phero__content">
    <nav class="crumb" aria-label="현재 위치">%s</nav>
    <h1 class="phero__title">%s</h1>
    <p class="phero__en">%s</p>
  </div>
</section>''' % (info['hero'], crumb, E(title or info['ko']), info['en'])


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
    elif info['cat'] == 'sns':
        links = (
            '<a href="%s" target="_blank" rel="noopener">블로그 채널</a>'
            '<a href="%s" target="_blank" rel="noopener">유튜브 채널</a>'
            '<a href="%s" target="_blank" rel="noopener">인스타그램</a>'
            '<a href="%s" target="_blank" rel="noopener">카카오톡 채널</a>'
        ) % (SITE['blog'], SITE['youtube'], SITE['insta'], SITE['kakao'])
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


def subpage(cur, inner, desc, title=None):
    ko = PAGE_INFO[cur]['ko']
    content = page_hero(cur, title) + subnav(cur) + inner + back_strip(cur)
    return layout(cur, '%s | 세레니끄 산본점' % ko, desc, content)


# =========================================================
# STEP 1 : HOME (6 Major Categories ONLY)
# =========================================================
def build_home():
    slides = ''.join('<div class="hero__slide%s"><img src="assets/img/hero%d.webp" alt=""%s></div>'
                     % (' is-active' if i == 1 else '', i, ' fetchpriority="high"' if i == 1 else ' loading="lazy" fetchpriority="low"') for i in range(1, 5))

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
      <p class="hero__sub">건강과 아름다움을 드리기 위해 <br>최선을 다하겠습니다.</p>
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
    return layout('index.html', '산본피부관리 · 림프관리 · 아로마바디 · 웨딩케어 · 다이어트 | 세레니끄 산본점',
                  '산본 에스테틱 세레니끄 산본점 — 세레니끄 소개, 관리 프로그램, 홈케어 화장품, 이벤트, SNS, 문의사항', content, is_home=True)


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
    return subpage('brand.html', inner, '세레니끄 산본점 소개 — 브랜드 스토리, 연혁, 오시는 길')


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
      <p class="lead">원하시는 관리 분야를 선택하시면 코스별 소요시간, 회원가, 관리 순서를 확인하실 수 있습니다.</p>
    </div>
    <div class="programs">%s
    </div>
  </div>
</section>''' % pcards
    return subpage('programs.html', inner, '세레니끄 산본점 관리 프로그램 — 얼굴, 바디순환, 종합, 슬림바디, 산전산후, 웨딩케어')


def build_homecare_hub():
    lines = ''
    for i, f in enumerate(['homecare-basic.html', 'homecare-functional.html', 'homecare-premium.html']):
        d = HOMECARE[f]
        imgs = ''.join('<img src="assets/img/prod-%s-%d.jpg" alt="" loading="lazy">' % (d['img'], k) for k in (1, 2, 3))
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
    return subpage('homecare.html', inner, '세레니끄 홈케어 화장품 — 베이직 라인, 고기능성 라인, 프리미엄 라인')


# =========================================================
# STEP 3 & 4 : DETAIL PAGES
# =========================================================
def build_program(f):
    d = PROGRAMS[f]
    cols = d['cols']
    has_membership = cols[1] == '회원가'
    note = '<p class="lead" style="font-size:14px;margin-top:16px">※ %s</p>' % E(d['note']) if d.get('note') else ''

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
        <p class="course__desc">%s</p>
        %s
        <div class="course__icons">%s</div>
        <div class="course__cta">
          <a class="btn btn--wine" href="%s" target="_blank" rel="noopener">이 코스 예약하기 %s</a>
          <a class="btn btn--line" href="%s" target="_blank" rel="noopener">카카오톡 문의</a>
        </div>
    </article>''' % (selected, i, i, icon('clock'), E(c['time']), prices,
                     ''.join('<span>#%s</span>' % E(k) for k in c['kw']),
                     E(c['rec']), E(c['desc']), steps,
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
    return subpage(f, inner, '세레니끄 산본점 %s — %s' % (d['title'], d['short']))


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
    return subpage(f, inner, '세레니끄 홈케어 화장품 %s' % d['title'])


def build_about():
    feats = ''.join('<div class="feature reveal reveal-d%d"><span class="feature__num">POINT %s</span><h3>%s</h3><ul>%s</ul></div>'
                    % (i + 1, n, t, ''.join('<li>%s%s</li>' % (icon('check'), E(x)) for x in items)) for i, (n, t, items) in enumerate(FEATURES))
    steps = ''.join('<div class="step reveal reveal-d%d"><div class="step__num">%s</div><h3>%s</h3><ul>%s</ul></div>'
                    % (i + 1, n, E(t), ''.join('<li>%s</li>' % E(x) for x in items)) for i, (n, t, items) in enumerate(SYSTEM))
    inner = '''
<section class="section">
  <div class="container story">
    <div class="reveal"><img src="assets/img/hero2.webp" alt="세레니끄 스토리" style="object-position:75%% center"></div>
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
    return subpage('about.html', inner, '고품격 에스테틱 프랜차이즈 세레니끄 — 브랜드 스토리, 특별함, 과학적 시스템')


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
    return subpage('history.html', inner, '세레니끄 연혁 — 1988 코리아나화장품 설립부터 퍼스트브랜드 9년 연속 1위까지')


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
      <div class="loc-card reveal">%s<h3>매장 위치</h3><p>%s</p><p style="font-size:14px">%s</p></div>
      <div class="loc-card reveal reveal-d1">%s<h3>운영 시간</h3><ul>%s</ul><p style="font-size:14px">%s</p></div>
      <div class="loc-card reveal reveal-d2">%s<h3>연락처</h3><ul><li><b>전화</b><a href="tel:%s">%s</a></li><li><b>이메일</b><a href="mailto:%s">%s</a></li></ul></div>
    </div>
    <div class="reveal" style="margin-top:50px">%s</div>
  </div>
</section>''' % (icon('arrow'), SITE['map'], icon('location'), E(SITE['addr']), E(SITE['addr2']),
                 icon('clock'), ''.join('<li><b>%s</b>%s</li>' % (E(a), E(b)) for a, b in SITE['hours']), E(SITE['parking']),
                 icon('phone'), SITE['tel'], SITE['tel'], SITE['email'], SITE['email'], channel_btns())
    return subpage('location.html', inner, '세레니끄 산본점 오시는 길 — 군포시 산본천로 43-6 한숲스포츠센터')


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
            ex = ptable() + '<p style="font-size:14px"><a class="text-link" href="#" data-lightbox="assets/img/faq-2.jpg">원본 가격표 이미지 보기 %s</a></p>' % icon('zoom')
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
    return subpage('faq.html', inner, '세레니끄 산본점 문의사항 — 1:1 상담, 예약 안내 및 자주 묻는 질문')


def build_sns():
    cards = [
        ('sns-blog.jpg', '블로그 채널', 'Naver Blog', '관리 후기와 피부 정보를 전해드립니다.', SITE['blog']),
        ('sns-youtube.jpg', '유튜브 채널', 'YouTube', '셀크리닉TV에서 관리 영상을 만나보세요.', SITE['youtube']),
        ('sns-insta.jpg', '인스타그램', 'Instagram', '산본점의 일상과 이벤트 소식', SITE['insta']),
    ]
    html_cards = ''.join('<a class="sns-card reveal reveal-d%d" href="%s" target="_blank" rel="noopener"><img src="assets/img/%s" alt=""><h3>%s</h3><p class="en">%s</p><p>%s</p><span class="text-link">채널 바로가기 %s</span></a>'
                         % (i + 1, u, img, E(t), en, E(d), icon('arrow')) for i, (img, t, en, d, u) in enumerate(cards))
    html_cards += '<a class="sns-card reveal reveal-d4" href="%s" target="_blank" rel="noopener"><span class="ico"><img src="assets/img/btn-kakao.png" alt=""></span><h3>카카오톡 채널</h3><p class="en">Kakao Channel</p><p>1:1 상담 및 예약 문의</p><span class="text-link">상담 시작하기 %s</span></a>' % (SITE['kakao'], icon('arrow'))
    inner = '''
<section class="section">
  <div class="container">
    <div class="sec-head sec-head--center reveal">
      <span class="eyebrow eyebrow--center">Follow Us</span>
      <h2 class="title">세레니끄 산본점의<br>새로운 소식을 <em>SNS</em>에서 만나보세요</h2>
    </div>
    <div class="sns-grid">%s</div>
  </div>
</section>''' % html_cards
    return subpage('sns.html', inner, '세레니끄 산본점 SNS — 블로그, 유튜브, 인스타그램, 카카오톡 채널')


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
    return subpage('event.html', inner, '세레니끄 산본점 이벤트 및 멤버십 상시 혜택')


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
        'sns.html': build_sns(),
        'event.html': build_event(),
    }
    for f in PROGRAMS:
        out[f] = build_program(f)
    for f in HOMECARE:
        out[f] = build_homecare(f)
    for name, src in out.items():
        with open(os.path.join(ROOT, name), 'w', encoding='utf-8') as fp:
            fp.write(src)
        print('wrote', name)


if __name__ == '__main__':
    main()
