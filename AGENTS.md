# 세레니끄(CELLENIQUE) 통합 홈페이지 AI 에이전트 규칙 (`AGENTS.md`)

> **필독**: 이 저장소는 **세레니끄 산본점(`sanbon`)**과 **세레니끄 방배사당점(`bangbae`)** 및 향후 추가 지점을 하나의 코드베이스에서 관리하는 멀티 지점 통합 저장소(`cellenique-home`)입니다.  
> 모든 상세 규칙과 예시의 정본은 루트의 **[`AI_WORK_GUIDE.md`](./AI_WORK_GUIDE.md)** 이며, 아래 핵심 수칙을 매 작업마다 반드시 준수하세요.

---

## 1. 작업 전 필수 판단 (공통 vs 지점 전용)

1. **공통 수정 (`common/`, `templates/`)**: 지점명이 언급되지 않은 디자인, 레이아웃, 모바일 UX, 공통 브랜드 스토리, 공통 프로그램 단계, 홈케어 제품 정보, 다국어 동작 수정.
2. **특정 지점 수정 (`branches/sanbon/` 또는 `branches/bangbae/`)**: 특정 지점명이 명시된 가격(`prices.json`), 코스 구성 차이(`programs.json`), 연락처/주소/영업시간/예약 링크(`config.json`), 기능 ON/OFF(`features.json`), 이벤트/멤버십(`events.json`), FAQ(`faq.json`), SEO(`seo.json`), 지점 이미지(`images/`), 지점 단독 커스텀 페이지(`pages/`).
3. **모호한 요청 시 선질문**: 가격·연락처·영업시간·이벤트 등 지점별 데이터인데 지점명이 지정되지 않았다면 임의로 수정하지 말고 대상 지점을 먼저 질문하세요.

---

## 2. 절대 금지 사항

- **`dist/` 직접 수정 금지**: `dist/sanbon/`, `dist/bangbae/`는 빌드 산출물입니다. 반드시 원본(`common/`, `branches/`, `templates/`, `scripts/`)을 수정한 뒤 `npm run build`로 재생성하세요.
- **지점 정보 혼입 금지**: `common/`이나 `templates/`에 특정 지점의 가격, 전화번호, 주소, 도메인, 예약 링크를 하드코딩하지 마세요.
- **미리보기 전환 UI 배포 포함 금지**: `[ 산본점 미리보기 ] [ 방배사당점 미리보기 ]` 바는 `server.js`에서만 동적 주입되며 `dist/`에 절대 포함되면 안 됩니다.
- **다국어 키 누락 금지**: 한국어 표시 문구를 추가·수정할 경우 `common/translations/{ko,en,ja,zh,es}.json`의 해당 한국어 원문 Key도 반드시 함께 추가·수정하세요.
- **임의 변경 및 무단 배포 금지**: `metadata.json`의 `name`, 기존 도메인/DNS, Firebase 프로젝트(`cellenique-sanbon`) 설정을 임의로 바꾸지 말고, 사용자 승인 없이 실제 운영 배포(`firebase deploy`)를 실행하지 마세요.

---

## 3. 작업 완료 전 필수 검증 명령어

```bash
npm run lint    # server.js, 빌드/배포 스크립트, common/js/*.js 문법 검사
npm run build   # 산본점 + 방배사당점 전체 빌드 및 scripts/validate/validate_dist.py 자동 검증
```

`npm run build`에서 단 1건의 검증 오류(지점 혼입, 깨진 링크, SEO 도메인 불일치, 다국어 번역 키 누락, 이미지 규격 누락)라도 발생하면 수정 후 재검증을 통과해야 작업을 완료할 수 있습니다.
