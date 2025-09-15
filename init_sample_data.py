#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CookLove 샘플 데이터 초기화 스크립트
"""

import json
from datetime import datetime
from app import app, db, Recipe, User, Review, BlogPost
import bcrypt

def init_sample_recipes():
    """샘플 요리 데이터 추가"""
    
    sample_recipes = [
        # 한식
        {
            'name': '김치찌개',
            'category': json.dumps(['한식', '찌개']),
            'ingredients': json.dumps(['김치', '돼지고기', '두부', '대파', '양파', '마늘', '고춧가루']),
            'recipe_text': '1. 김치를 적당한 크기로 썬다\n2. 돼지고기를 볶는다\n3. 김치를 넣고 볶는다\n4. 물을 넣고 끓인다\n5. 두부와 대파를 넣고 마저 끓인다',
            'calories': 320,
            'price': 8000,
            'cooking_time': 30,
            'difficulty': '쉬움',
            'history': '김치찌개는 한국의 대표적인 찌개 요리로, 발효된 김치의 깊은 맛이 특징입니다.',
            'tips': '김치는 잘 익은 것을 사용하고, 돼지고기 대신 참치나 햄을 사용해도 맛있습니다.'
        },
        {
            'name': '불고기',
            'category': json.dumps(['한식', '구이']),
            'ingredients': json.dumps(['소고기', '양파', '당근', '대파', '간장', '설탕', '참기름', '마늘', '배']),
            'recipe_text': '1. 소고기를 얇게 썬다\n2. 양념장을 만든다\n3. 고기를 양념에 재운다\n4. 야채와 함께 볶는다',
            'calories': 280,
            'price': 15000,
            'cooking_time': 25,
            'difficulty': '중간',
            'history': '불고기는 조선시대부터 전해져 내려온 한국의 전통 요리입니다.',
            'tips': '고기는 냉동실에서 살짝 얼린 후 썰면 더 얇게 썰 수 있습니다.'
        },
        {
            'name': '비빔밥',
            'category': json.dumps(['한식', '밥']),
            'ingredients': json.dumps(['밥', '시금치', '당근', '도라지', '고사리', '콩나물', '고추장', '참기름', '계란']),
            'recipe_text': '1. 각종 나물을 무친다\n2. 밥 위에 나물들을 올린다\n3. 고추장과 참기름을 넣는다\n4. 잘 비벼서 먹는다',
            'calories': 450,
            'price': 9000,
            'cooking_time': 40,
            'difficulty': '중간',
            'history': '비빔밥은 궁중요리에서 유래된 한국의 대표 음식입니다.',
            'tips': '나물은 각각 따로 무쳐야 맛이 살아납니다.'
        },
        
        # 양식
        {
            'name': '스파게티 카르보나라',
            'category': json.dumps(['양식', '파스타']),
            'ingredients': json.dumps(['스파게티', '베이컨', '달걀', '파마산 치즈', '마늘', '후추', '올리브오일']),
            'recipe_text': '1. 스파게티를 삶는다\n2. 베이컨을 볶는다\n3. 달걀과 치즈를 섞는다\n4. 파스타와 베이컨을 섞고 달걀 소스를 넣는다',
            'calories': 520,
            'price': 12000,
            'cooking_time': 20,
            'difficulty': '중간',
            'history': '카르보나라는 이탈리아 로마 지역의 전통 파스타 요리입니다.',
            'tips': '달걀이 익지 않도록 불을 끄고 여열로 조리하세요.'
        },
        {
            'name': '시저 샐러드',
            'category': json.dumps(['양식', '샐러드']),
            'ingredients': json.dumps(['로메인 상추', '크루통', '파마산 치즈', '앤초비', '마요네즈', '레몬', '마늘']),
            'recipe_text': '1. 상추를 씻어 준비한다\n2. 시저 드레싱을 만든다\n3. 상추에 드레싱을 뿌린다\n4. 크루통과 치즈를 올린다',
            'calories': 180,
            'price': 8000,
            'cooking_time': 15,
            'difficulty': '쉬움',
            'history': '시저 샐러드는 1924년 멕시코의 시저 카르디니가 만든 요리입니다.',
            'tips': '드레싱은 먹기 직전에 뿌려야 상추가 눅눅해지지 않습니다.'
        },
        
        # 일식
        {
            'name': '초밥',
            'category': json.dumps(['일식', '스시']),
            'ingredients': json.dumps(['초밥용 쌀', '연어', '참치', '새우', '식초', '설탕', '소금', '와사비']),
            'recipe_text': '1. 초밥용 밥을 짓는다\n2. 초밥 식초를 만들어 밥에 섞는다\n3. 회를 준비한다\n4. 밥을 쥐고 회를 올린다',
            'calories': 250,
            'price': 18000,
            'cooking_time': 45,
            'difficulty': '어려움',
            'history': '초밥은 에도시대 일본에서 시작된 전통 요리입니다.',
            'tips': '밥은 체온 정도의 온도를 유지해야 합니다.'
        },
        {
            'name': '라멘',
            'category': json.dumps(['일식', '면']),
            'ingredients': json.dumps(['라멘 면', '돼지뼈', '된장', '대파', '계란', '차슈', '김', '죽순']),
            'recipe_text': '1. 돼지뼈로 육수를 우린다\n2. 된장을 풀어 국물을 만든다\n3. 면을 삶는다\n4. 토핑을 올려 완성한다',
            'calories': 480,
            'price': 10000,
            'cooking_time': 120,
            'difficulty': '어려움',
            'history': '라멘은 중국에서 전해진 면 요리가 일본식으로 발전한 것입니다.',
            'tips': '육수는 오래 끓일수록 진한 맛이 납니다.'
        },
        
        # 중식
        {
            'name': '짜장면',
            'category': json.dumps(['중식', '면']),
            'ingredients': json.dumps(['중화면', '춘장', '돼지고기', '양파', '감자', '당근', '대파', '마늘']),
            'recipe_text': '1. 야채와 고기를 썬다\n2. 춘장을 볶는다\n3. 재료를 넣고 볶는다\n4. 삶은 면에 올려 완성한다',
            'calories': 520,
            'price': 7000,
            'cooking_time': 30,
            'difficulty': '중간',
            'history': '짜장면은 중국 산동성 요리가 한국식으로 변화한 음식입니다.',
            'tips': '춘장은 충분히 볶아야 쓴맛이 없어집니다.'
        },
        {
            'name': '탕수육',
            'category': json.dumps(['중식', '튀김']),
            'ingredients': json.dumps(['돼지고기', '전분', '달걀', '양파', '당근', '피망', '파인애플', '식초', '설탕', '간장']),
            'recipe_text': '1. 고기를 튀김옷을 입혀 튀긴다\n2. 야채를 준비한다\n3. 탕수 소스를 만든다\n4. 튀긴 고기에 소스를 부어 완성한다',
            'calories': 420,
            'price': 13000,
            'cooking_time': 35,
            'difficulty': '중간',
            'history': '탕수육은 중국 광동 요리에서 유래된 음식입니다.',
            'tips': '고기는 두 번 튀기면 더 바삭해집니다.'
        },
        
        # 디저트
        {
            'name': '티라미수',
            'category': json.dumps(['디저트', '케이크']),
            'ingredients': json.dumps(['마스카포네 치즈', '달걀', '설탕', '에스프레소', '코코아 파우더', '레이디핑거']),
            'recipe_text': '1. 마스카포네 크림을 만든다\n2. 에스프레소에 쿠키를 적신다\n3. 크림과 쿠키를 층층이 쌓는다\n4. 냉장고에서 숙성시킨다',
            'calories': 320,
            'price': 6000,
            'cooking_time': 30,
            'difficulty': '중간',
            'history': '티라미수는 이탈리아 베네토 지역의 전통 디저트입니다.',
            'tips': '최소 4시간 이상 냉장 숙성해야 맛이 좋습니다.'
        },
        {
            'name': '초콜릿 브라우니',
            'category': json.dumps(['디저트', '구움과자']),
            'ingredients': json.dumps(['다크 초콜릿', '버터', '설탕', '달걀', '밀가루', '바닐라 에센스', '견과류']),
            'recipe_text': '1. 초콜릿과 버터를 녹인다\n2. 설탕과 달걀을 섞는다\n3. 밀가루를 넣고 반죽한다\n4. 오븐에서 구워 완성한다',
            'calories': 280,
            'price': 4000,
            'cooking_time': 45,
            'difficulty': '쉬움',
            'history': '브라우니는 19세기 말 미국에서 만들어진 디저트입니다.',
            'tips': '너무 오래 굽지 말고 촉촉하게 구워야 맛있습니다.'
        }
    ]
    
    for recipe_data in sample_recipes:
        # 중복 체크
        existing = Recipe.query.filter_by(name=recipe_data['name']).first()
        if not existing:
            recipe = Recipe(**recipe_data)
            db.session.add(recipe)
    
    db.session.commit()
    print(f"✅ {len(sample_recipes)}개의 샘플 요리 데이터가 추가되었습니다.")

def init_sample_users():
    """샘플 사용자 데이터 추가"""
    
    sample_users = [
        {
            'email': 'admin@cooklove.com',
            'password': 'admin123',
            'preferences': json.dumps(['한식', '양식']),
            'favorites': json.dumps([])
        },
        {
            'email': 'chef@cooklove.com',
            'password': 'chef123',
            'preferences': json.dumps(['일식', '중식']),
            'favorites': json.dumps([])
        }
    ]
    
    for user_data in sample_users:
        # 중복 체크
        existing = User.query.filter_by(email=user_data['email']).first()
        if not existing:
            # 비밀번호 해싱
            hashed_password = bcrypt.hashpw(user_data['password'].encode('utf-8'), bcrypt.gensalt())
            
            user = User(
                email=user_data['email'],
                password_hash=hashed_password.decode('utf-8'),
                preferences=user_data['preferences'],
                favorites=user_data['favorites']
            )
            db.session.add(user)
    
    db.session.commit()
    print(f"✅ {len(sample_users)}개의 샘플 사용자 데이터가 추가되었습니다.")

def init_sample_reviews():
    """샘플 리뷰 데이터 추가"""
    
    # 사용자와 요리 가져오기
    users = User.query.all()
    recipes = Recipe.query.all()
    
    if not users or not recipes:
        print("❌ 사용자나 요리 데이터가 없어 리뷰를 추가할 수 없습니다.")
        return
    
    sample_reviews = [
        {
            'recipe_id': 1,  # 김치찌개
            'user_id': 1,
            'rating': 5,
            'comment': '정말 맛있어요! 집에서도 쉽게 만들 수 있네요.'
        },
        {
            'recipe_id': 1,  # 김치찌개
            'user_id': 2,
            'rating': 4,
            'comment': '간단하고 맛있습니다. 다만 조금 짜네요.'
        },
        {
            'recipe_id': 4,  # 스파게티 카르보나라
            'user_id': 1,
            'rating': 5,
            'comment': '크림 파스타 중에 최고! 레시피 그대로 따라했는데 완벽해요.'
        },
        {
            'recipe_id': 6,  # 초밥
            'user_id': 2,
            'rating': 3,
            'comment': '어려워서 실패했어요 ㅠㅠ 연습이 더 필요할 것 같아요.'
        }
    ]
    
    for review_data in sample_reviews:
        # 중복 체크
        existing = Review.query.filter_by(
            recipe_id=review_data['recipe_id'],
            user_id=review_data['user_id']
        ).first()
        
        if not existing:
            review = Review(**review_data)
            db.session.add(review)
    
    db.session.commit()
    print(f"✅ {len(sample_reviews)}개의 샘플 리뷰 데이터가 추가되었습니다.")

def init_sample_blog_posts():
    """샘플 블로그 포스트 데이터 추가"""
    
    sample_posts = [
        {
            'title': '건강한 다이어트를 위한 식단 관리법',
            'content': '''건강한 다이어트는 단순히 칼로리를 줄이는 것이 아닙니다. 균형 잡힌 영양소 섭취가 핵심입니다.

## 다이어트 식단의 기본 원칙

1. **단백질 충분히 섭취하기**
   - 체중 1kg당 1.2-1.6g의 단백질 섭취
   - 닭가슴살, 생선, 두부, 콩류 활용

2. **복합탄수화물 선택하기**
   - 현미, 귀리, 고구마 등 선택
   - 정제된 탄수화물 피하기

3. **건강한 지방 섭취**
   - 견과류, 아보카도, 올리브오일
   - 포화지방 제한하기

## 실천 가능한 팁

- 하루 5-6회 소량씩 나누어 먹기
- 충분한 수분 섭취 (하루 2L 이상)
- 규칙적인 식사 시간 유지
- 천천히 꼭꼭 씹어 먹기

건강한 다이어트는 지속 가능해야 합니다. 무리한 식단 제한보다는 점진적인 변화를 통해 건강한 식습관을 만들어가세요.''',
            'category': '건강정보',
            'tags': json.dumps(['다이어트', '식단관리', '건강', '영양']),
            'author': 'CookLove 영양팀'
        },
        {
            'title': '초보자를 위한 요리 기초 테크닉',
            'content': '''요리를 처음 시작하는 분들을 위한 기본 테크닉을 소개합니다.

## 기본 칼질 배우기

1. **채 썰기**
   - 재료를 일정한 두께로 얇게 썰기
   - 칼날을 앞뒤로 밀며 썰기

2. **다지기**
   - 마늘, 양파 등을 잘게 다지는 방법
   - 칼끝을 도마에 고정하고 손목 사용

3. **어슷썰기**
   - 대파, 당근 등에 활용
   - 45도 각도로 썰기

## 기본 조리법

### 볶기
- 팬을 충분히 달군 후 기름 두르기
- 재료를 한 번에 너무 많이 넣지 않기
- 센 불에서 빠르게 볶기

### 끓이기
- 물이 끓어오르면 재료 넣기
- 거품은 제거하기
- 적절한 간 맞추기

## 유용한 팁

- 요리 전 모든 재료 미리 준비하기
- 칼과 도마는 항상 깨끗하게 유지
- 맛보기를 통해 간 조절하기
- 실패를 두려워하지 말고 도전하기

요리는 연습이 가장 중요합니다. 간단한 요리부터 시작해서 점차 난이도를 높여가세요!''',
            'category': '요리팁',
            'tags': json.dumps(['요리기초', '칼질', '조리법', '초보자']),
            'author': 'CookLove 요리팀'
        },
        {
            'title': '제철 식재료로 만드는 건강한 봄 요리',
            'content': '''봄철 제철 식재료를 활용한 건강하고 맛있는 요리를 소개합니다.

## 봄철 대표 식재료

### 나물류
- **냉이**: 비타민 C가 풍부, 해독 효과
- **달래**: 알리신 성분으로 항균 작용
- **쑥**: 철분과 비타민 A가 풍부

### 채소류
- **봄동**: 아삭한 식감, 비타민 C 풍부
- **죽순**: 식이섬유가 많아 다이어트에 좋음
- **아스파라거스**: 엽산과 비타민 K 풍부

## 추천 봄 요리

### 1. 냉이된장국
재료: 냉이, 된장, 두부, 대파
- 냉이의 쌉쌀한 맛이 일품
- 해독 효과로 봄철 건강 관리에 좋음

### 2. 봄동 겉절이
재료: 봄동, 고춧가루, 마늘, 젓갈
- 아삭한 식감과 시원한 맛
- 비타민 C로 면역력 강화

### 3. 아스파라거스 볶음
재료: 아스파라거스, 마늘, 올리브오일
- 간단하지만 영양 만점
- 봄철 피로 회복에 효과적

## 제철 식재료 활용 팁

- 신선한 재료 선택하기
- 간단한 조리법으로 본연의 맛 살리기
- 다양한 나물을 섞어 영양 균형 맞추기

제철 식재료로 만든 요리는 맛도 좋고 영양도 풍부합니다. 봄의 기운을 담은 건강한 요리로 활력을 충전하세요!''',
            'category': '요리팁',
            'tags': json.dumps(['제철식재료', '봄요리', '나물', '건강요리']),
            'author': 'CookLove 편집팀'
        },
        {
            'title': '혈당 관리를 위한 저당 식단 가이드',
            'content': '''당뇨병 예방과 혈당 관리를 위한 저당 식단에 대해 알아보겠습니다.

## 혈당에 영향을 주는 요소

### 탄수화물의 종류
- **단순당**: 혈당을 급격히 올림 (설탕, 꿀, 과일당)
- **복합탄수화물**: 혈당을 서서히 올림 (현미, 통밀, 귀리)

### 식이섬유의 중요성
- 혈당 상승을 완만하게 함
- 포만감을 오래 유지
- 장 건강에도 도움

## 저당 식단의 기본 원칙

### 1. 혈당지수(GI) 낮은 식품 선택
- **낮은 GI**: 현미, 통밀빵, 콩류, 채소
- **높은 GI**: 백미, 식빵, 감자, 과자

### 2. 단백질과 지방 적절히 섭취
- 혈당 상승을 완만하게 함
- 포만감 증가로 과식 방지

### 3. 식사 순서 조절
1. 채소 → 2. 단백질 → 3. 탄수화물

## 추천 저당 요리

### 아침
- 현미밥 + 계란찜 + 시금치나물
- 통밀토스트 + 아보카도 + 방울토마토

### 점심
- 현미비빔밥 (나물 위주)
- 닭가슴살 샐러드 + 견과류

### 저녁
- 생선구이 + 브로콜리 + 현미밥 소량
- 두부스테이크 + 채소볶음

## 주의사항

- 급격한 식단 변화는 피하기
- 정기적인 혈당 체크
- 의료진과 상담 후 식단 조절
- 충분한 수분 섭취

건강한 혈당 관리는 올바른 식단에서 시작됩니다. 점진적인 변화를 통해 건강한 식습관을 만들어가세요.''',
            'category': '건강정보',
            'tags': json.dumps(['혈당관리', '당뇨', '저당식단', '건강']),
            'author': 'CookLove 영양팀'
        },
        {
            'title': '한 그릇 요리로 간편하게! 원팬 레시피 모음',
            'content': '''바쁜 일상 속에서도 맛있고 영양가 있는 식사를 할 수 있는 원팬 레시피를 소개합니다.

## 원팬 요리의 장점

- **시간 절약**: 한 번에 모든 재료 조리
- **설거지 최소화**: 팬 하나만 사용
- **영양 균형**: 다양한 재료를 한 번에
- **맛의 조화**: 재료들이 어우러진 깊은 맛

## 추천 원팬 레시피

### 1. 치킨 야채 원팬
**재료**: 닭다리살, 감자, 당근, 양파, 브로콜리, 올리브오일, 허브

**조리법**:
1. 닭다리살에 간을 하고 팬에 굽기
2. 큼직하게 썬 야채들 추가
3. 올리브오일과 허브로 간하기
4. 뚜껑 덮고 20분간 조리

### 2. 새우 파스타 원팬
**재료**: 새우, 파스타, 방울토마토, 마늘, 시금치, 화이트와인

**조리법**:
1. 마늘과 새우를 볶기
2. 파스타와 육수 넣고 끓이기
3. 토마토와 시금치 추가
4. 치즈 뿌려 마무리

### 3. 소고기 볶음밥 원팬
**재료**: 소고기, 밥, 계란, 당근, 완두콩, 간장, 참기름

**조리법**:
1. 소고기를 볶아 한쪽으로 밀기
2. 계란 스크램블 만들기
3. 밥과 야채 넣고 볶기
4. 간장과 참기름으로 마무리

## 성공 팁

### 재료 준비
- 비슷한 조리 시간의 재료끼리 그룹핑
- 단단한 재료는 먼저, 부드러운 재료는 나중에

### 온도 조절
- 처음엔 센 불로 시작
- 재료 추가 후 중불로 조절
- 마지막엔 약불로 마무리

### 간 맞추기
- 조리 중간중간 맛보기
- 소금, 후추는 마지막에
- 허브나 향신료로 풍미 더하기

원팬 요리로 간편하면서도 맛있는 식사를 즐겨보세요. 창의적인 재료 조합으로 나만의 레시피를 만들어보는 것도 좋습니다!''',
            'category': '요리팁',
            'tags': json.dumps(['원팬요리', '간편요리', '시간절약', '레시피']),
            'author': 'CookLove 요리팀'
        }
    ]
    
    for post_data in sample_posts:
        # 중복 체크
        existing = BlogPost.query.filter_by(title=post_data['title']).first()
        if not existing:
            post = BlogPost(**post_data)
            db.session.add(post)
    
    db.session.commit()
    print(f"✅ {len(sample_posts)}개의 샘플 블로그 포스트가 추가되었습니다.")

def main():
    """메인 함수"""
    print("🚀 CookLove 샘플 데이터 초기화를 시작합니다...")
    
    with app.app_context():
        # 데이터베이스 테이블 생성
        db.create_all()
        print("✅ 데이터베이스 테이블이 생성되었습니다.")
        
        # 샘플 데이터 추가
        init_sample_recipes()
        init_sample_users()
        init_sample_reviews()
        init_sample_blog_posts()
        
        print("🎉 모든 샘플 데이터 초기화가 완료되었습니다!")
        print("\n📊 데이터베이스 현황:")
        print(f"   - 요리: {Recipe.query.count()}개")
        print(f"   - 사용자: {User.query.count()}명")
        print(f"   - 리뷰: {Review.query.count()}개")
        print(f"   - 블로그 포스트: {BlogPost.query.count()}개")

if __name__ == '__main__':
    main()
