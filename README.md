# 세레니끄 에스테틱 통합 홈페이지 관리 시스템 (`cellenique-home`)

**세레니끄 산본점(`www.celleniquesanbon.com`)**과 **세레니끄 방배사당점(`www.celleniquebangbae.com`)**을 하나의 공통 코드베이스에서 관리하면서, 지점별로 완전히 분리된 정적 웹사이트(`dist/sanbon/`, `dist/bangbae/`)를 빌드·검증·배포하는 통합 저장소입니다.

---

## 문서 바로가기

- **[`AI_WORK_GUIDE.md`](./AI_WORK_GUIDE.md)** : AI Studio(바이브 코딩) 작업 시 AI가 반드시 지켜야 하는 18대 규칙 및 요청 처리 기준
- **[`docs/운영가이드.md`](./docs/운영가이드.md)** : 비개발자용 일상 수정 가이드 (디자인, 가격, 이벤트, 영업시간, 기능 ON/OFF, 이미지, 다국어)
- **[`docs/배포가이드.md`](./docs/배포가이드.md)** : GitHub 연결, 지점별 선택 배포, 10초 롤백 복구, 검색엔진(네이버/구글) 및 GA4 연결 가이드
- **[`docs/지점추가가이드.md`](./docs/지점추가가이드.md)** : 향후 3호점·4호점 신규 지점 추가 가이드

---

## 주요 명령어

```bash
# 문법 검사 (서버, 빌드/배포 스크립트, 프론트엔드 JS)
npm run lint

# 전 지점 통합 빌드 + 교차 오염·SEO·링크·이미지·다국어 자동 검증
npm run build

# 특정 지점만 단독 빌드 + 검증
npm run build:sanbon
npm run build:bangbae

# 로컬 / AI Studio 미리보기 서버 실행 (포트 3000: /sanbon/, /bangbae/)
npm run dev
```

---

## 운영 지점 요약

| 지점 | 지점 ID | 빌드 폴더 | 정식 도메인 | Firebase Hosting 사이트 ID |
| --- | --- | --- | --- | --- |
| 세레니끄 산본점 | `sanbon` | `dist/sanbon/` | `https://www.celleniquesanbon.com` | `cellenique-sanbon` |
| 세레니끄 방배사당점 | `bangbae` | `dist/bangbae/` | `https://www.celleniquebangbae.com` | `cellenique-bangbaesadang` |
