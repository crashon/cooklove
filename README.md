# CookLove - 요리&식단 웹사이트

맞춤 식단 생성과 요리 정보를 제공하는 웹 서비스입니다.

## 🍳 주요 기능

### 1. 요리 정보 제공
- **다양한 요리 검색**: 이름, 재료, 카테고리별 검색
- **상세 레시피**: 단계별 조리법, 재료 목록, 조리 시간
- **영양 정보**: 칼로리, 영양성분 자동 계산
- **가격 정보**: 재료비 기반 예상 가격
- **요리 역사**: 각 요리의 유래와 문화적 배경
- **조리 팁**: 전문가 조리 노하우

### 2. 맞춤 식단 생성
- **4단계 위자드**: 취향 → 목표 → 미리보기 → 완료
- **개인 맞춤**: 좋아하는 음식, 칼로리 목표, 예산 고려
- **자동 생성**: AI 기반 균형 잡힌 식단 추천
- **편집 가능**: 마음에 들지 않는 메뉴 변경
- **기간 선택**: 주간(7일) 또는 월간(30일) 식단

### 3. 카테고리별 분류
- **한식**: 김치찌개, 비빔밥, 된장찌개, 김밥 등
- **양식**: 스파게티, 치킨 샐러드, 스테이크 등
- **일식**: 초밥, 라멘, 덮밥, 우동 등
- **중식**: 짜장면, 탕수육, 볶음밥 등
- **디저트**: 티라미수, 케이크, 쿠키 등

### 4. 사용자 기능
- **회원가입/로그인**: 개인 정보 관리
- **즐겨찾기**: 좋아하는 요리 저장
- **식단 저장**: 생성된 식단 보관
- **취향 설정**: 맛 선호도, 식단 유형 설정

## 🚀 기술 스택

### Backend
- **Flask**: Python 웹 프레임워크
- **SQLAlchemy**: ORM 데이터베이스 관리
- **SQLite**: 경량 데이터베이스
- **bcrypt**: 비밀번호 암호화

### Frontend
- **HTML5/CSS3**: 마크업 및 스타일링
- **JavaScript (ES6+)**: 동적 기능 구현
- **Bootstrap 5**: 반응형 UI 프레임워크
- **Font Awesome**: 아이콘 라이브러리
- **Chart.js**: 영양성분 차트

### 데이터베이스 구조
- **recipes**: 요리 정보 (이름, 재료, 레시피, 칼로리, 가격 등)
- **users**: 사용자 정보 (이메일, 비밀번호, 취향, 목표 칼로리)
- **meal_plans**: 식단 정보 (사용자별 생성된 식단)

## 📦 설치 및 실행

### 1. 의존성 설치
```bash
pip install flask flask-sqlalchemy flask-cors bcrypt python-dotenv
```

### 2. 데이터베이스 초기화
```bash
python init_db.py
```

### 3. 애플리케이션 실행
```bash
python app.py
```

### 4. 브라우저에서 접속
```
http://localhost:5000
```

## 🎯 사용 방법

### 1. 요리 검색
1. 홈페이지에서 검색어 입력
2. 카테고리별 필터링
3. 원하는 요리 클릭하여 상세 정보 확인

### 2. 식단 생성
1. "식단 생성" 메뉴 클릭
2. 좋아하는 음식 최대 10개 선택
3. 목표 칼로리와 예산 설정
4. 자동 생성된 식단 확인 및 저장

### 3. 데모 계정
- **이메일**: demo@cooklove.com
- **비밀번호**: demo123

## 📊 주요 데이터

### 초기 요리 데이터 (10개)
1. 김치찌개 (320kcal, 4,500원)
2. 비빔밥 (480kcal, 6,000원)
3. 스파게티 까르보나라 (520kcal, 7,500원)
4. 초밥 (380kcal, 12,000원)
5. 짜장면 (580kcal, 5,500원)
6. 치킨 샐러드 (280kcal, 8,000원)
7. 된장찌개 (180kcal, 3,500원)
8. 라멘 (450kcal, 6,500원)
9. 티라미수 (380kcal, 9,000원)
10. 김밥 (420kcal, 4,000원)

## 🎨 UI/UX 특징

### 반응형 디자인
- 모바일, 태블릿, 데스크톱 최적화
- Bootstrap 5 기반 그리드 시스템

### 사용자 친화적 인터페이스
- 직관적인 네비게이션
- 시각적 피드백 (호버 효과, 애니메이션)
- 접근성 고려 (키보드 네비게이션, 고대비 모드)

### 색상 테마
- **Primary**: 초록색 (#28a745) - 건강, 자연
- **Secondary**: 주황색 (#fd7e14) - 활력, 음식
- **Success**: 성공 상태 표시
- **Info**: 정보 전달

## 🔧 개발 가이드

### 프로젝트 구조
```
cooklove/
├── app.py              # 메인 Flask 애플리케이션
├── init_db.py          # 데이터베이스 초기화 스크립트
├── templates/          # HTML 템플릿
│   ├── base.html       # 기본 레이아웃
│   ├── index.html      # 홈페이지
│   ├── recipes.html    # 요리 검색 페이지
│   ├── recipe_detail.html # 요리 상세 페이지
│   ├── meal_plan.html  # 식단 생성 페이지
│   ├── login.html      # 로그인 페이지
│   └── register.html   # 회원가입 페이지
├── static/             # 정적 파일
│   ├── css/
│   │   └── style.css   # 커스텀 스타일
│   └── js/
│       └── main.js     # JavaScript 기능
└── cooklove.db         # SQLite 데이터베이스
```

### API 엔드포인트
- `GET /api/recipes` - 요리 목록 조회
- `GET /api/recipes/<id>` - 요리 상세 조회
- `GET /api/categories` - 카테고리 목록
- `POST /api/meal-plan/generate` - 식단 생성
- `POST /api/meal-plan/save` - 식단 저장
- `POST /api/auth/register` - 회원가입
- `POST /api/auth/login` - 로그인
- `POST /api/auth/logout` - 로그아웃

## 🚀 향후 개발 계획

### 단기 계획
- [ ] 사용자 리뷰 및 평점 시스템
- [ ] 요리 즐겨찾기 기능 완성
- [ ] PDF 다운로드 기능
- [ ] 이메일 알림 시스템

### 중기 계획
- [ ] 모바일 앱 개발
- [ ] AI 기반 개선된 추천 알고리즘
- [ ] 소셜 로그인 (Google, Facebook)
- [ ] 요리 동영상 연동

### 장기 계획
- [ ] 온라인 쇼핑몰 연동
- [ ] 영양사 상담 서비스
- [ ] 커뮤니티 기능
- [ ] 다국어 지원

## 📝 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.

## 👥 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📞 문의

프로젝트에 대한 문의사항이 있으시면 이슈를 등록해 주세요.

---

**CookLove** - 건강한 요리와 맞춤 식단으로 더 나은 식생활을 🍽️