# 세레니끄(CELLENIQUE) 지점별 홈페이지 운영 · AI 작업 지침

이 저장소는 **세레니끄(CELLENIQUE) 에스테틱 지점 홈페이지** 표준 템플릿입니다.  
사용자가 이 프로젝트를 **Remix(복제)**해 새 지점(예: 방배점 `cellenique-bangbae`) 홈페이지를 만들면, AI 어시스턴트는 아래 구조와 체크리스트를 반드시 따라 수정·빌드·배포 설정을 진행합니다.

---

## 1. 운영 원칙 (브랜드 공통 vs 지점별 차이)

- **공통 유지 영역**: 디자인·CSS(`assets/css/style.css`), 인터랙션(`assets/js/main.js`), 브랜드 스토리(`HISTORY`, `SYSTEM`, `FEATURES`), 홈케어 화장품 라인(`HOMECARE`), 전후 비교 갤러리(`SKIN_EXAMPLES`, `SLIM_EXAMPLES`), 3단계 탐색 구조.
- **지점별 맞춤 영역**:
  1. 지점명(한글·영문), 대표 주소, 네이버/구글 지도, 주차 안내, 영업시간
  2. 연락처(전화·이메일), 1:1 카카오톡 상담 URL, 네이버 예약 URL, SNS 채널(블로그·유튜브·인스타그램)
  3. 일부 관리 프로그램의 구성·소요시간·가격·FAQ 및 멤버십 혜택
  4. Firebase Hosting 멀티 사이트 대상(`site` ID 및 `SITE_URL`)

---

## 2. 빌드 및 파일 수정 규칙 (필수)

1. **루트의 `*.html`, `sitemap.xml`, `robots.txt`를 직접 수정하지 마세요.**  
   모든 HTML(19개 페이지)과 검색엔진 파일은 `build.py`와 `seo.py`가 생성합니다.
2. 데이터/문구 변경 후에는 반드시 **`python3 build.py`**(또는 `npm run build`)를 실행해 모든 HTML을 재생성하세요.
3. **다국어(`assets/i18n/{en,es,ja,zh}.json`) 동기화**:  
   `assets/js/main.js`는 HTML에 렌더링된 **한국어 원문 문자열을 Key**로 삼아 영어(`en`)·스페인어(`es`)·일본어(`ja`)·중국어(`zh`)로 번역합니다.  
   `build.py` 또는 `seo.py`에서 지점명·주소·프로그램명·가격 등 한국어 텍스트를 변경하면 4개 JSON 파일의 해당 Key도 함께 추가/수정해야 다국어 전환 시 원문 그대로 노출되지 않습니다.

---

## 3. 새 지점으로 복제(Remix) 시 체크리스트

사용자가 새 지점 정보와 변경할 프로그램 내용을 알려주면 아래 순서대로 점검·수정하세요.

### ① `build.py` 수정 항목
- `SITE`: `name`, `tel`, `email`, `addr`, `hours`, `parking`, `kakao`, `booking`, `store`, `blog`, `youtube`, `insta`, `map`(구글 지도 `embed` URL)
- `CATEGORIES`: `event`, `inquiry` 등의 설명 문구 내 지점명
- `PROGRAMS`: 지점별로 다른 코스명, `price`, `time`, `from`(최저가 표기), `rec`, `desc`, `steps`
- `HOMECARE`, `MEMBERSHIP_NEW`, `MEMBERSHIP_RE`: 지점별 차이가 있는 경우에만 수정
- `FAQ`: 전화번호, 영업시간, 주차 안내, 소요시간 안내 문구 확인
- 함수 내 하드코딩된 지점명/링크 확인 및 치환:
  - `logo()`: `aria-label="세레니끄 ○○점 홈"`, `<span class="logo__branch">영문지점명</span>`
  - `build_home()`: 히어로 배지(`· 영문지점명`) 및 서브 카피(`지역명에서 만나는 ...`)
  - `build_location()`: 제목(`세레니끄 ○○점`), 네이버 지도 검색 링크(`map.naver.com/p/search/...`), iframe `title`
  - `build_faq()`: 전화 문의 카드 내 영업시간 안내 텍스트
  - `build_gallery()`: SNS 카드 설명 및 섹션 제목(`세레니끄 ○○점 공식 채널`)
  - `build_event()`: 이벤트 안내 본문 내 지점명

### ② `seo.py` 수정 항목
- `PAGES`: 19개 페이지의 SEO `title`과 `description`에 포함된 지점명·지역명·특징 수정
- `metadata()`:
  - `PostalAddress`: `addressRegion`, `addressLocality`, `streetAddress`가 기존 주소 문자열(`split('군포시 ')`)에 의존하므로 새 지점 주소에 맞게 수정
  - `openingHoursSpecification`: 영업시간이 다르면 함께 수정

### ③ `assets/i18n/{en,es,ja,zh}.json` 수정 항목
- 기존 지점명(예: 산본점/Sanbon/山本店) 및 변경된 주소·연락처·프로그램 가격·SEO 타이틀에 해당하는 Key를 새 지점 기준으로 4개 언어 파일 모두 업데이트

---

## 4. Firebase Hosting 멀티 사이트 배포 규칙 (터미널 없이 GitHub 자동 배포)

- **새 Firebase 프로젝트를 만들지 않습니다.** 무료 계정 프로젝트 생성 제한을 아끼기 위해 기존 Firebase 프로젝트(**`cellenique-sanbon`**) 내부의 **호스팅 멀티 사이트** 기능을 사용합니다.
- 사용자가 Firebase 콘솔(`cellenique-sanbon` > Hosting > `다른 사이트 추가`)에서 새 사이트 ID(예: `cellenique-bangbae`)를 생성했는지 확인하고, 아래 3곳을 맞춥니다:
  1. **`.firebaserc`**: `"default": "cellenique-sanbon"` 유지
  2. **`firebase.json`**: `"hosting"` 안에 `"site": "<새 사이트 ID>"` 추가 *(기본 사이트 `cellenique-sanbon`일 때는 생략 가능)*
  3. **`.github/workflows/firebase-hosting.yml`**:
     - `projectId: cellenique-sanbon` 유지
     - `SITE_URL: ${{ vars.SITE_URL || 'https://<새 사이트 ID>.web.app' }}` 로 기본 도메인 변경
- GitHub 저장소 Secret `FIREBASE_SERVICE_ACCOUNT`에는 기존 `cellenique-sanbon` 프로젝트에서 발급받은 서비스 계정 `.json` 키를 그대로 재사용합니다.

---

## 5. 작업 완료 전 검증

```bash
npm run build   # server.js 문법 검사 + build.py 실행 + dist/ 패키징 확인
npm run lint    # server.js, scripts/build-hosting.js, assets/js/main.js 문법 검사
```
