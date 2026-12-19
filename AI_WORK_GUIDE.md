# 세레니끄(CELLENIQUE) 통합 홈페이지 AI 작업 지침서 (`AI_WORK_GUIDE.md`)

이 문서는 **세레니끄 에스테틱 통합 홈페이지 저장소(`cellenique-home`)**를 AI Studio(바이브 코딩) 또는 코딩 어시스턴트로 수정·확장할 때 **모든 AI가 작업 전 반드시 읽고 준수해야 하는 최우선 규칙서**입니다.

---

## 1. 통합 프로젝트 개요 및 운영 지점

이 저장소는 하나의 공통 브랜드 디자인·템플릿·리소스를 공유하면서 각 지점의 정적 홈페이지를 **완전히 분리된 배포 폴더(`dist/<지점>/`)**로 생성해 각각의 Firebase Hosting 사이트와 정식 도메인에 배포합니다.

| 구분 | 산본점 (`sanbon`) | 방배사당점 (`bangbae`) |
| --- | --- | --- |
| 지점 폴더 | `branches/sanbon/` | `branches/bangbae/` |
| 빌드 결과물 | `dist/sanbon/` | `dist/bangbae/` |
| 정식 도메인 | `https://www.celleniquesanbon.com` | `https://www.celleniquebangbae.com` |
| Firebase 프로젝트 ID | `cellenique-sanbon` (공용) | `cellenique-sanbon` (공용) |
| Firebase Hosting 사이트 ID | `cellenique-sanbon` | `cellenique-bangbaesadang` |
| Firebase 배포 타겟명 | `hosting:sanbon` | `hosting:bangbae` |

---

## 2. 디렉토리 구조 및 역할

```text
cellenique-home/
├── common/                       # 전 지점 공통 리소스 (지점 고유 정보 절대 금지)
│   ├── css/style.css             # 공통 스타일시트
│   ├── js/main.js                # 공통 UI 인터랙션·다국어·팝업 스크립트
│   ├── js/analytics.js           # 지점별 GA4 및 주요 전환 이벤트 추적 스크립트
│   ├── images/                   # 공통 이미지 (hero, programs, products, gallery, icons, flags, share)
│   ├── data/                     # 공통 브랜드·프로그램(가격 제외)·홈케어·갤러리·FAQ 기본 데이터
│   └── translations/             # 5개 언어 공통 번역 사전 (ko, en, ja, zh, es)
├── branches/                     # 지점별 전용 설정·가격·오버라이드 데이터
│   ├── sanbon/                   # 산본점 전용 (config, features, prices, programs, events, gallery, faq, seo, images, pages)
│   └── bangbae/                  # 방배사당점 전용 (config, features, prices, programs, events, gallery, faq, seo, images, pages)
├── templates/                    # HTML 생성 파이썬 템플릿 (header, footer, pages, components)
├── scripts/
│   ├── generator/                # 멀티 지점 정적 빌더 (build_site.py, seo_builder.py, build-hosting.js)
│   ├── validate/validate_dist.py # 지점 혼입·SEO·링크·이미지·다국어 자동 검증 스크립트
│   └── deploy/deploy-hosting.js  # 지점 선택형 Firebase Hosting 배포 스크립트
├── server.js                     # AI Studio / 로컬 미리보기 전용 서버 (/sanbon/, /bangbae/ + 지점 전환 바)
├── build.py                      # Python 빌드 CLI 진입점 (--all, --branch sanbon, --branch bangbae)
├── firebase.json                 # Firebase 멀티 타겟 호스팅 설정 (sanbon, bangbae)
└── .firebaserc                   # Firebase 프로젝트(cellenique-sanbon) 및 타겟 매핑
```

---

## 3. AI 필수 준수 18대 원칙

1. **통합 저장소 인식**: 이 프로젝트는 여러 지점(산본점, 방배사당점 및 향후 추가 지점)의 홈페이지를 동시에 관리하는 통합 저장소입니다.
2. **공통 vs 지점 전용 선분류**: 사용자의 수정 요청을 받으면 작업을 시작하기 전에 **전 지점 공통 수정**인지 **특정 지점 전용 수정**인지 먼저 구분합니다.
3. **공통 수정 처리 위치**: 지점명이 언급되지 않은 디자인·레이아웃·공통 문구·공통 기능 수정은 반드시 `common/` 또는 `templates/`에서 처리해 모든 지점에 동일하게 반영되게 합니다.
4. **지점 전용 수정 처리 위치**: 특정 지점명(예: "산본점", "방배사당점")이 언급된 수정은 반드시 해당 지점 폴더(`branches/sanbon/` 또는 `branches/bangbae/`)만 수정합니다.
5. **공통 파일 내 지점 고유값 금지**: 가격, 전화번호, 이메일, 주소, 지도 좌표, 네이버 예약 링크, 카카오톡 상담 링크, SNS 주소, 이벤트/멤버십 조건, 영업시간, 주차 안내는 **절대 `common/`이나 `templates/`에 하드코딩하지 않습니다.**
6. **`dist/` 직접 수정 금지**: `dist/sanbon/`, `dist/bangbae/` 내부의 HTML·XML·JSON·이미지는 빌드 시 매번 재생성되므로 절대 직접 수정하지 않습니다.
7. **지점 데이터 혼입 절대 금지**: 산본점 결과물에 방배사당점의 이름·도메인·전화번호·주소·예약 링크·가격이 단 한 글자도 들어가서는 안 되며, 반대의 경우도 절대 허용되지 않습니다. 누락 필드가 있을 때 다른 지점 값을 기본값으로 가져오지 말고 빌드 오류로 즉시 중단시켜야 합니다.
8. **지점 도메인 기준 SEO 생성**: `<title>`, `<meta name="description">`, `<link rel="canonical">`, `og:url`, JSON-LD 구조화 데이터(`BeautySalon`), `sitemap.xml`, `robots.txt`는 반드시 각 지점의 `config.json` 정식 도메인(`https://www.celleniquesanbon.com`, `https://www.celleniquebangbae.com`) 기준으로 독립 생성합니다.
9. **기능 ON/OFF 무결성 유지**: `branches/<지점>/features.json`에서 특정 기능을 `false`로 끄면 상단 GNB·전체메뉴 오버레이·서브탭·홈 카드·하단 푸터 링크·CTA 버튼·`sitemap.xml`에서 해당 항목이 함께 제거되어 **깨진 내부 링크가 0건**이어야 합니다.
10. **다국어 번역 키 동기화**: `common/js/main.js`는 HTML에 렌더링된 한국어 원문 문자열을 Key로 사용해 영어(`en`), 일본어(`ja`), 중국어(`zh`), 스페인어(`es`)로 번역합니다. 한국어 텍스트(프로그램명, 가격 표기, 안내 문구, 이미지 `alt`, SEO 설명 등)를 추가·변경하면 반드시 `common/translations/{ko,en,ja,zh,es}.json`(또는 지점 전용 `branches/<지점>/translations/*.json`)을 함께 업데이트합니다.
11. **작업 후 전체 빌드 및 자동 검증 필수**: 코드나 데이터를 수정한 뒤에는 단일 지점만 수정했더라도 반드시 `npm run lint`와 `npm run build`(내부적으로 두 지점 빌드 + `validate_dist.py --all` 실행)를 실행해 **두 지점 모두 오류 0건**임을 확인합니다.
12. **모바일 레이아웃 점검**: 모바일(360px~768px)에서 상단 헤더, 읽기 전용 코스 가격 요약 박스(`.csel-grid`), 하단 가로 코스 탭(`.course-tabs`), 하단 고정 예약 바, 표 가로 스크롤이 깨지지 않는지 확인합니다.
13. **미리보기 UI 배포 유출 금지**: `[ 산본점 미리보기 ] [ 방배사당점 미리보기 ]` 전환 바는 오직 `server.js`(AI Studio / 로컬 미리보기 응답)에서만 Shadow DOM으로 동적 주입하며, `dist/` 폴더 파일에는 단 1바이트도 포함되어서는 안 됩니다.
14. **미확인 지점 정보 추측 금지**: 사용자가 알려주지 않았거나 공식 데이터로 확인되지 않은 가격·할인율·전화번호·주소·영업시간을 임의로 지어내지 않습니다.
15. **도메인·DNS·Firebase 프로젝트 임의 변경 금지**: 기존 도메인, 카페24 DNS 설정, 기존 Firebase 프로젝트(`cellenique-sanbon`) 및 호스팅 사이트 ID(`cellenique-sanbon`, `cellenique-bangbaesadang`), `metadata.json`의 앱 이름을 임의로 변경하지 않습니다.
16. **무단 운영 배포 금지**: 사용자의 명시적인 배포 요청·승인 없이 `firebase deploy`나 실제 운영 배포 명령을 실행하지 않습니다.
17. **모호한 요청은 먼저 질문**: 예를 들어 "얼굴관리 가격을 수정해줘", "영업시간을 바꿔줘", "이벤트 내용을 수정해줘"처럼 지점별로 다를 수 있는 요청에 지점명이 빠져 있다면 임의로 두 지점을 바꾸지 말고 **"산본점과 방배사당점 중 어느 지점에 적용할까요, 아니면 두 지점 모두 동일하게 적용할까요?"**라고 먼저 질문합니다.
18. **작업 결과 영향 범위 명시**: 작업 완료 보고 시 **① 수정한 파일**, **② 산본점 영향 여부**, **③ 방배사당점 영향 여부**, **④ 자동 검증(`npm run build`) 통과 여부**를 명확히 알려줍니다.

---

## 4. 요청 유형별 실제 처리 기준 (6가지 표준 예시)

### 예시 1) `"홈 화면 디자인을 더 고급스럽게 수정해줘"`
- **판단**: 지점 언급이 없는 브랜드 공통 디자인 수정
- **처리 위치**: `common/css/style.css` 및 `templates/pages/pages.py` (`build_home`)
- **결과**: 산본점과 방배사당점 홈 화면 디자인에 동시 적용 (각 지점 배지·서브 카피·연락처는 그대로 유지)

### 예시 2) `"산본점 얼굴관리 가격을 변경해줘"`
- **판단**: 산본점 전용 가격 수정
- **처리 위치**: `branches/sanbon/prices.json` (`programs.face`) + 새로 등장한 가격 문자열이 있으면 `common/translations/*.json` 번역 키 추가
- **결과**: 산본점만 변경, 방배사당점 영향 없음

### 예시 3) `"방배사당점 이벤트를 새로 추가해줘"`
- **판단**: 방배사당점 전용 이벤트/멤버십 수정
- **처리 위치**: `branches/bangbae/events.json` (+ 새 문구 다국어 번역 키 동기화)
- **결과**: 방배사당점 `event.html`만 변경, 산본점 영향 없음

### 예시 4) `"방배사당점은 웨딩케어 메뉴를 숨겨줘"`
- **판단**: 방배사당점 전용 기능 OFF
- **처리 위치**: `branches/bangbae/features.json`에서 `"weddingCare": false` 설정
- **결과**: 방배사당점의 상단/전체 메뉴, 홈 프로그램 힌트, `programs.html` 카드, `program-wedding.html` 생성 및 `sitemap.xml`에서 웨딩케어가 자동 제외되고 깨진 링크 0건 유지 (산본점은 웨딩케어 그대로 유지)

### 예시 5) `"모든 지점의 예약 버튼을 더 잘 보이게 바꿔줘"`
- **판단**: 전 지점 공통 UI 컴포넌트 스타일 개선
- **처리 위치**: `common/css/style.css`, `templates/header/header.py`, `templates/footer/footer.py`
- **결과**: 두 지점 버튼 디자인은 동일하게 개선되면서, 클릭 시 이동하는 예약 URL은 각 지점 `config.json`의 고유 네이버 예약 링크를 그대로 유지

### 예시 6) `"가격을 수정해줘"` / `"전화번호 바꿔줘"` (지점 미지정)
- **판단**: 지점 전용 항목인데 대상 지점이 모호함
- **처리 방식**: 코드를 바로 수정하지 않고 **"산본점과 방배사당점 중 어느 지점의 정보를 변경할까요?"**라고 먼저 확인 질문

---

## 5. 필수 빌드·검증·배포 명령어

```bash
# 1) 전체 문법 검사 + 전 지점 빌드 + 전 지점 자동 검증 (수정 후 항상 실행)
npm run lint
npm run build

# 2) 특정 지점만 단독 빌드 + 검증
npm run build:sanbon
npm run build:bangbae

# 3) 생성된 dist/ 산출물 검증만 단독 실행
npm run validate

# 4) 로컬 / AI Studio 미리보기 서버 실행 (포트 3000: /sanbon/ 및 /bangbae/)
npm run dev
```
