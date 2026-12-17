# 세레니끄 산본점 홈페이지

세레니끄 산본점 정적 웹사이트 프로젝트입니다.

## 폴더 구조

- `build.py`: 모든 HTML 페이지(`index.html` 및 하위 18개 페이지)를 생성하는 빌드 스크립트
- `assets/css/style.css`: 전체 스타일시트
- `assets/js/main.js`: 슬라이더, 탭, 모달, 아코디언 등 인터랙션 스크립트
- `assets/img/`: 사이트 이미지 및 아이콘
- `optimize_images.py`: 이미지 리사이징/최적화 스크립트
- `*.html`: `build.py`로 생성된 정적 HTML 파일

## 수정 및 미리보기

문구·가격·메뉴 등을 수정할 때는 `build.py`를 편집한 뒤 다시 빌드하세요.

```bash
python build.py
python -m http.server 8765
```

브라우저에서 `http://localhost:8765` 로 확인할 수 있습니다.

## 다른 PC와 공동작업 방법

```bash
# 1. 다른 PC에서 저장소 복제
git clone <GitHub_저장소_URL>
cd cellenique-sanbon

# 2. 작업 전 최신 변경사항 받기
git pull origin main

# 3. 수정 후 빌드 및 업로드
python build.py
git add .
git commit -m "수정 내용 요약"
git push origin main
```

## 검색 노출과 방문 분석

Python 3와 Node.js가 있는 환경에서 `npm run build`를 실행합니다. 기본 빌드는 두 계정용 프리뷰 주소를 사용하며 모든 페이지에 `noindex`를 적용합니다.

정식 공개 시 빌드 환경 변수 `SITE_URL`에 실제 HTTPS 도메인만 입력하고 다시 빌드합니다. 아래 주소와 측정 ID는 예시입니다. GA4를 사용하지 않을 경우 `GA4_ID`를 생략합니다.

```sh
SITE_URL=https://www.example.com GA4_ID=G-XXXXXXXXXX npm run build
```

- 공개용 HTML과 assets, robots.txt, sitemap.xml을 함께 배포합니다. 하위 페이지는 .html 주소로 제공해야 합니다.
- 대표 주소와 공유 이미지, 매장 정보는 seo.py에서 관리합니다. 게시 후 /robots.txt와 /sitemap.xml에 접속해 도메인을 확인하고 Google Search Console과 네이버 서치어드바이저에서 소유권 확인 후 사이트맵을 제출합니다.
- GA4는 측정 ID와 공개 도메인이 설정된 경우에만 연결합니다. page_view를 직접 보내므로 GA4 향상된 측정에서 브라우저 방문 기록 변경에 따른 페이지 조회를 끄고 중복 집계가 없는지 확인합니다.
- naver_booking_click, phone_click, kakao_consult_click을 GA4에서 주요 이벤트로 지정할 수 있습니다. 버튼 클릭만 집계하며 실제 예약이나 상담 완료 여부는 알 수 없습니다.
