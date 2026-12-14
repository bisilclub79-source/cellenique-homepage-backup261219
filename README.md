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
