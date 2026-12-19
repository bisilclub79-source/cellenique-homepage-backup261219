# 세레니끄 산본점 홈페이지

세레니끄 산본점 정적 웹사이트 프로젝트입니다.

## 폴더 구조

- `AGENTS.md`: 새 지점 홈페이지 복제(Remix) 시 AI가 참고하는 지점 커스터마이징·다국어·멀티 사이트 배포 규칙서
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

Python 3와 Node.js가 있는 환경에서 `npm run build`를 실행합니다. 기본 빌드는 정식 대표 도메인(`https://www.celleniquesanbon.com`) 기준으로 공개 19개 페이지에 `index, follow, max-image-preview:large`, canonical, Open Graph, JSON-LD, `sitemap.xml`, `robots.txt`를 생성하며, `dist/404.html`에만 `noindex, nofollow`를 적용합니다.

필요 시 빌드 환경 변수로 도메인(`SITE_URL`), GA4(`GA4_ID`), 검색 콘솔 소유권 확인 메타태그(`GOOGLE_SITE_VERIFICATION`, `NAVER_SITE_VERIFICATION`)를 주입할 수 있습니다.

```sh
SITE_URL=https://www.celleniquesanbon.com GA4_ID=G-XXXXXXXXXX GOOGLE_SITE_VERIFICATION=... NAVER_SITE_VERIFICATION=... npm run build
```

- 공개용 HTML 19종과 `404.html`, `assets`, `robots.txt`, `sitemap.xml`을 `dist/`로 패키징해 배포합니다. 하위 페이지는 `.html` 주소로 제공됩니다.
- 대표 주소(`DEFAULT_SITE_URL`), 공유 이미지(`1200x630`), 매장 정보(`BeautySalon` JSON-LD)는 `seo.py`에서 관리합니다. 게시 후 `/robots.txt`와 `/sitemap.xml`에 접속해 도메인을 확인하고 Google Search Console과 네이버 서치어드바이저에서 소유권 확인 후 사이트맵을 제출합니다.
- GA4는 `GA4_ID`가 설정된 경우에만 연결합니다. `page_view`를 직접 보내므로 GA4 향상된 측정에서 브라우저 방문 기록 변경에 따른 페이지 조회를 끄고 중복 집계가 없는지 확인합니다.
- `naver_booking_click`, `phone_click`, `kakao_consult_click`을 GA4에서 주요 이벤트로 지정할 수 있습니다. 버튼 클릭만 집계하며 실제 예약이나 상담 완료 여부는 알 수 없습니다.

## Firebase Hosting 배포 방법

프로젝트 루트에 `firebase.json`, `.firebaserc`, `scripts/build-hosting.js`가 구성되어 있어 소스 파일(`*.py`, `server.js`, `package.json` 등) 노출 없이 공개용 정적 파일(`dist/`)만 안전하게 패키징되어 배포됩니다.

```bash
# 1. Firebase 로그인 및 호스팅할 Firebase 프로젝트 연결 (최초 1회)
npx firebase-tools login
npx firebase-tools use --add

# 2. 정식 도메인 기준 빌드 및 배포 (기본값: https://www.celleniquesanbon.com)
npm run deploy:hosting
```

### 터미널 없이 GitHub 자동 배포 (GitHub Actions)

`.github/workflows/firebase-hosting.yml`이 포함되어 있어 `main`/`master` 브랜치에 Push하거나 GitHub Actions 탭에서 실행하면 자동으로 `https://www.celleniquesanbon.com`(Firebase 프로젝트 `cellenique-sanbon`)에 배포됩니다.

1. Firebase 콘솔 → 좌측 상단 톱니바퀴 **설정 > 프로젝트 설정 > 서비스 계정** → **새 비공개 키 생성**으로 JSON 파일 다운로드
2. GitHub 저장소 **Settings > Secrets and variables > Actions > New repository secret**에서 이름 `FIREBASE_SERVICE_ACCOUNT`로 JSON 내용 전체를 저장
3. 선택 사항: 같은 화면의 **Variables** 탭에 `SITE_URL`, `GA4_ID`, `GOOGLE_SITE_VERIFICATION`, `NAVER_SITE_VERIFICATION` 등록

