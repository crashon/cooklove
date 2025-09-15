from flask import Flask, render_template, request, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime
import json
import bcrypt
import os
from functools import wraps
import logging
app = Flask(__name__)
app.config['SECRET_KEY'] = 'cooklove-secret-key-2025'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cooklove.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
CORS(app)

# 데이터베이스 모델
class Recipe(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(200), nullable=False)  # JSON 문자열로 저장
    ingredients = db.Column(db.Text, nullable=False)  # JSON 문자열로 저장
    recipe_text = db.Column(db.Text, nullable=False)
    calories = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Integer, nullable=False)
    history = db.Column(db.Text)
    tips = db.Column(db.Text)
    image_url = db.Column(db.String(200))
    cooking_time = db.Column(db.Integer, default=30)  # 분 단위
    difficulty = db.Column(db.String(20), default='중간')  # 쉬움/중간/어려움
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    favorites = db.Column(db.Text)  # JSON 문자열로 저장
    preferences = db.Column(db.Text)  # JSON 문자열로 저장
    daily_calories = db.Column(db.Integer, default=2000)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class MealPlan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    period = db.Column(db.String(50), nullable=False)  # 예: "2025-01-01 ~ 2025-01-07"
    meals = db.Column(db.Text, nullable=False)  # JSON 문자열로 저장
    total_calories = db.Column(db.Integer, nullable=False)
    total_price = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipe.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5 별점
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class BlogPost(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)  # 건강정보, 요리팁, 식단관리 등
    tags = db.Column(db.String(200))  # JSON 문자열로 저장
    image_url = db.Column(db.String(200))
    author = db.Column(db.String(100), default='CookLove 편집팀')
    views = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# 라우트
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/recipes')
def recipes():
    return render_template('recipes.html')

@app.route('/recipe/<int:recipe_id>')
def recipe_detail(recipe_id):
    recipe = Recipe.query.get_or_404(recipe_id)
    
    # JSON 문자열을 파이썬 객체로 변환
    recipe_data = {
        'id': recipe.id,
        'name': recipe.name,
        'category': json.loads(recipe.category),
        'ingredients': json.loads(recipe.ingredients),
        'recipe_text': recipe.recipe_text,
        'calories': recipe.calories,
        'price': recipe.price,
        'history': recipe.history,
        'tips': recipe.tips,
        'image_url': recipe.image_url,
        'cooking_time': recipe.cooking_time,
        'difficulty': recipe.difficulty
    }
    
    return render_template('recipe_detail.html', recipe=recipe_data)

@app.route('/meal-plan')
def meal_plan():
    return render_template('meal_plan.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/blog')
def blog():
    return render_template('blog.html')

@app.route('/mypage')
def mypage():
    if 'user_id' not in session:
        return redirect('/login')
    return render_template('mypage.html')

@app.route('/api/recipes')
def get_recipes():
    """요리 목록 조회 - 고급 검색 및 필터링 지원"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    category = request.args.get('category', '')
    search = request.args.get('search', '')
    
    # 새로운 필터 파라미터들
    min_calories = request.args.get('min_calories', type=int)
    max_calories = request.args.get('max_calories', type=int)
    min_price = request.args.get('min_price', type=int)
    max_price = request.args.get('max_price', type=int)
    max_cooking_time = request.args.get('max_cooking_time', type=int)
    difficulty = request.args.get('difficulty', '')
    ingredients = request.args.get('ingredients', '')  # 재료 검색
    
    # 정렬 파라미터
    sort_by = request.args.get('sort_by', 'name')  # name, calories, price, cooking_time, created_at
    sort_order = request.args.get('sort_order', 'asc')  # asc, desc
    
    query = Recipe.query
    
    # 카테고리 필터
    if category:
        query = query.filter(Recipe.category.contains(category))
    
    # 검색어 필터 (요리명 + 재료)
    if search:
        search_filter = db.or_(
            Recipe.name.contains(search),
            Recipe.ingredients.contains(search),
            Recipe.recipe_text.contains(search)
        )
        query = query.filter(search_filter)
    
    # 칼로리 범위 필터
    if min_calories:
        query = query.filter(Recipe.calories >= min_calories)
    if max_calories:
        query = query.filter(Recipe.calories <= max_calories)
    
    # 가격 범위 필터
    if min_price:
        query = query.filter(Recipe.price >= min_price)
    if max_price:
        query = query.filter(Recipe.price <= max_price)
    
    # 조리시간 필터
    if max_cooking_time:
        query = query.filter(Recipe.cooking_time <= max_cooking_time)
    
    # 난이도 필터
    if difficulty:
        query = query.filter(Recipe.difficulty == difficulty)
    
    # 특정 재료 포함 필터
    if ingredients:
        ingredient_list = [ing.strip() for ing in ingredients.split(',')]
        for ingredient in ingredient_list:
            query = query.filter(Recipe.ingredients.contains(ingredient))
    
    # 정렬 적용
    if sort_by == 'name':
        order_column = Recipe.name
    elif sort_by == 'calories':
        order_column = Recipe.calories
    elif sort_by == 'price':
        order_column = Recipe.price
    elif sort_by == 'cooking_time':
        order_column = Recipe.cooking_time
    elif sort_by == 'created_at':
        order_column = Recipe.created_at
    else:
        order_column = Recipe.name
    
    if sort_order == 'desc':
        query = query.order_by(order_column.desc())
    else:
        query = query.order_by(order_column.asc())
    
    recipes = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'recipes': [{
            'id': recipe.id,
            'name': recipe.name,
            'category': json.loads(recipe.category),
            'ingredients': json.loads(recipe.ingredients),
            'calories': recipe.calories,
            'price': recipe.price,
            'cooking_time': recipe.cooking_time,
            'difficulty': recipe.difficulty,
            'image_url': recipe.image_url,
            'created_at': recipe.created_at.isoformat() if recipe.created_at else None
        } for recipe in recipes.items],
        'total': recipes.total,
        'pages': recipes.pages,
        'current_page': page,
        'filters': {
            'category': category,
            'search': search,
            'min_calories': min_calories,
            'max_calories': max_calories,
            'min_price': min_price,
            'max_price': max_price,
            'max_cooking_time': max_cooking_time,
            'difficulty': difficulty,
            'ingredients': ingredients,
            'sort_by': sort_by,
            'sort_order': sort_order
        }
    })

@app.route('/api/search/filters')
def get_search_filters():
    """검색 필터 옵션 조회"""
    # 칼로리 범위
    min_calories = db.session.query(db.func.min(Recipe.calories)).scalar() or 0
    max_calories = db.session.query(db.func.max(Recipe.calories)).scalar() or 1000
    
    # 가격 범위
    min_price = db.session.query(db.func.min(Recipe.price)).scalar() or 0
    max_price = db.session.query(db.func.max(Recipe.price)).scalar() or 50000
    
    # 조리시간 범위
    max_cooking_time = db.session.query(db.func.max(Recipe.cooking_time)).scalar() or 120
    
    # 카테고리 목록
    categories = set()
    recipes = Recipe.query.all()
    for recipe in recipes:
        try:
            recipe_categories = json.loads(recipe.category)
            if isinstance(recipe_categories, list):
                categories.update(recipe_categories)
            else:
                categories.add(recipe_categories)
        except:
            pass
    
    # 인기 재료 목록 (상위 20개)
    ingredients = set()
    for recipe in recipes:
        try:
            recipe_ingredients = json.loads(recipe.ingredients)
            if isinstance(recipe_ingredients, list):
                ingredients.update(recipe_ingredients)
        except:
            pass
    
    popular_ingredients = list(ingredients)[:20]
    
    return jsonify({
        'calories': {
            'min': min_calories,
            'max': max_calories
        },
        'price': {
            'min': min_price,
            'max': max_price
        },
        'cooking_time': {
            'max': max_cooking_time
        },
        'categories': list(categories),
        'difficulties': ['쉬움', '중간', '어려움'],
        'popular_ingredients': popular_ingredients,
        'sort_options': [
            {'value': 'name', 'label': '이름순'},
            {'value': 'calories', 'label': '칼로리순'},
            {'value': 'price', 'label': '가격순'},
            {'value': 'cooking_time', 'label': '조리시간순'},
            {'value': 'created_at', 'label': '등록일순'}
        ]
    })

@app.route('/api/recipes/<int:recipe_id>')
def get_recipe_detail(recipe_id):
    """요리 상세 조회"""
    recipe = Recipe.query.get_or_404(recipe_id)
    
    return jsonify({
        'id': recipe.id,
        'name': recipe.name,
        'category': json.loads(recipe.category),
        'ingredients': json.loads(recipe.ingredients),
        'recipe_text': recipe.recipe_text,
        'calories': recipe.calories,
        'price': recipe.price,
        'history': recipe.history,
        'tips': recipe.tips,
        'image_url': recipe.image_url,
        'cooking_time': recipe.cooking_time,
        'difficulty': recipe.difficulty
    })

@app.route('/api/categories')
def get_categories():
    """카테고리 목록 조회"""
    categories = {
        '한식': ['찌개', '볶음', '국', '밥', '반찬'],
        '양식': ['파스타', '샐러드', '스테이크', '피자', '수프'],
        '일식': ['스시', '라멘', '덮밥', '우동', '튀김'],
        '중식': ['볶음면', '탕수육', '짜장면', '마파두부', '딤섬'],
        '디저트': ['케이크', '쿠키', '아이스크림', '푸딩', '과일']
    }
    
    return jsonify(categories)

@app.route('/api/meal-plan/generate', methods=['POST'])
def generate_meal_plan():
    """맞춤 식단 생성"""
    data = request.get_json()
    
    selected_recipe_ids = data.get('selectedRecipes', [])
    tastes = data.get('tastes', [])
    diet_type = data.get('dietType', '일반식')
    daily_calories = data.get('dailyCalories', 2000)
    period = data.get('period', 'weekly')
    budget = data.get('budget', 15000)
    meals_per_day = data.get('mealsPerDay', 3)
    
    # 기간에 따른 일수 계산
    days = 7 if period == 'weekly' else 30
    
    # 사용자가 선택한 요리들 가져오기
    preferred_recipes = Recipe.query.filter(Recipe.id.in_(selected_recipe_ids)).all() if selected_recipe_ids else []
    
    # 전체 요리 목록에서 추가 요리 가져오기
    all_recipes = Recipe.query.all()
    
    # 식단 생성 로직
    meal_plan = {
        'period': period,
        'mealsPerDay': meals_per_day,
    }
    
    for day in range(days):
        daily_meals = []
        daily_calories_target = daily_calories
        
        # 하루 식사 배분 (아침: 25%, 점심: 40%, 저녁: 35%)
        if meals_per_day == 3:
            meal_calories = [
                int(daily_calories * 0.25),  # 아침
                int(daily_calories * 0.40),  # 점심
                int(daily_calories * 0.35)   # 저녁
            ]
        else:  # 2끼
            meal_calories = [
                int(daily_calories * 0.40),  # 아침
                int(daily_calories * 0.60)   # 저녁
            ]
        
        for meal_idx, target_calories in enumerate(meal_calories):
            # 적절한 레시피 선택
            suitable_recipes = [r for r in all_recipes if abs(r.calories - target_calories) <= 200]
            if not suitable_recipes:
                suitable_recipes = all_recipes[:5]  # 폴백
            
            import random
            selected_recipe = random.choice(suitable_recipes)
            
            daily_meals.append({
                'type': ['breakfast', 'lunch', 'dinner'][meal_idx] if meals_per_day == 3 else ['breakfast', 'dinner'][meal_idx],
                'recipe_id': selected_recipe.id,
                'name': selected_recipe.name,
                'calories': selected_recipe.calories,
                'price': selected_recipe.price,
                'cooking_time': selected_recipe.cooking_time
            })
        
        meal_plan['meals'] = meal_plan.get('meals', []) + [daily_meals]
    
    return jsonify(meal_plan)

@app.route('/api/meal-plan/save', methods=['POST'])
def save_meal_plan():
    """식단 저장"""
    if 'user_id' not in session:
        return jsonify({'error': '로그인이 필요합니다'}), 401
    
    data = request.get_json()
    
    if not data:
        return api_error_response('요청 데이터가 없습니다', 400)
    
    try:
        # 새 식단 계획 생성
        meal_plan = MealPlan(
            user_id=session['user_id'],
            period=data.get('period', 'weekly'),
            total_calories=data.get('total_calories', 0),
            total_price=data.get('total_price', 0),
            meals=json.dumps(data.get('meals', []), ensure_ascii=False),
            preferences=json.dumps(data.get('preferences', {}), ensure_ascii=False)
        )
        
        db.session.add(meal_plan)
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': '식단이 저장되었습니다.',
            'meal_plan_id': meal_plan.id
        })
        
    except Exception as e:
        db.session.rollback()
        return api_error_response(f'식단 저장 실패: {str(e)}', 500)

@app.route('/api/auth/register', methods=['POST'])
def register_user():
    """사용자 회원가입"""
    try:
        data = request.get_json()
        
        if not data:
            return api_error_response('요청 데이터가 없습니다', 400)
        
        # 필수 필드 검증
        required_fields = ['email', 'password']
        for field in required_fields:
            if not data.get(field):
                return api_error_response(f'{field}는 필수 항목입니다', 400)
        
        if len(data['password']) < 6:
            return api_error_response('비밀번호는 6자 이상이어야 합니다', 400)
        
        # 이메일 형식 검증 (간단한 검증)
        if '@' not in data['email'] or '.' not in data['email']:
            return api_error_response('올바른 이메일 형식이 아닙니다', 400)
        
        # 중복 사용자 확인
        if User.query.filter_by(email=data['email']).first():
            return api_error_response('이미 존재하는 이메일입니다', 409)
        
        # 새 사용자 생성
        hashed_password = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt())
        
        # 선호도 데이터 구성
        preferences = {
            'name': data.get('name', ''),
            'interests': data.get('interests', []),
            'activity_level': 'moderate',
            'newsletter': data.get('newsletter', False)
        }
        
        new_user = User(
            email=data['email'],
            password_hash=hashed_password.decode('utf-8'),
            preferences=json.dumps(preferences, ensure_ascii=False),
            favorites=json.dumps([]),
            daily_calories=data.get('dailyCalories', 2000)
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        return jsonify({
            'message': '회원가입이 완료되었습니다',
            'user_id': new_user.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        app.logger.error(f'회원가입 오류: {str(e)}')
        return api_error_response('회원가입 처리 중 오류가 발생했습니다', 500)

@app.route('/api/auth/login', methods=['POST'])
def login_user():
    """사용자 로그인"""
    try:
        data = request.get_json()
        
        if not data:
            return api_error_response('요청 데이터가 없습니다', 400)
        
        email = data.get('email')
        password = data.get('password')
        remember = data.get('remember', False)
        
        if not email or not password:
            return api_error_response('이메일과 비밀번호를 입력해주세요', 400)
        
        # 이메일 형식 검증
        if '@' not in email or '.' not in email:
            return api_error_response('올바른 이메일 형식이 아닙니다', 400)
        
        user = User.query.filter_by(email=email).first()
        
        if not user or not bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
            return api_error_response('이메일 또는 비밀번호가 올바르지 않습니다', 401)
        
        # 세션에 사용자 정보 저장
        session['user_id'] = user.id
        session['user_email'] = user.email
        session.permanent = remember
        
        return jsonify({
            'message': '로그인 성공',
            'user': {
                'id': user.id,
                'email': user.email
            }
        })
        
    except Exception as e:
        app.logger.error(f'로그인 오류: {str(e)}')
        return api_error_response('로그인 처리 중 오류가 발생했습니다', 500)

@app.route('/api/auth/logout', methods=['POST'])
def logout_user():
    """사용자 로그아웃"""
    session.clear()
    return jsonify({'success': True, 'message': '로그아웃되었습니다.'})

@app.route('/api/user/session')
def get_user_session():
    """현재 사용자 세션 정보"""
    if 'user_id' in session:
        return jsonify({
            'id': session['user_id'],
            'email': session['user_email']
        })
    else:
        return jsonify({'message': '로그아웃되었습니다'})

# 블로그 API
@app.route('/api/blog/posts')
def get_blog_posts():
    """블로그 포스트 목록 조회"""
    category = request.args.get('category', '')
    page = request.args.get('page', 1, type=int)
    per_page = 6
    
    # 임시 블로그 데이터
    mock_posts = [
        {
            'id': 1,
            'title': '건강한 다이어트를 위한 5가지 요리법',
            'content': '다이어트 중에도 맛있게 먹을 수 있는 건강한 요리법을 소개합니다...',
            'category': '건강',
            'author': 'CookLove 영양사',
            'created_at': '2025-01-15',
            'image_url': '/static/images/blog1.jpg',
            'views': 1250,
            'likes': 89
        },
        {
            'id': 2,
            'title': '초보자를 위한 한식 기본기',
            'content': '한식의 기본이 되는 조리법과 양념 만드는 방법을 알려드립니다...',
            'category': '요리팁',
            'author': 'CookLove 셰프',
            'created_at': '2025-01-14',
            'image_url': '/static/images/blog2.jpg',
            'views': 980,
            'likes': 67
        },
        {
            'id': 3,
            'title': '계절별 제철 식재료 활용법',
            'content': '계절마다 나오는 제철 식재료를 활용한 맛있는 요리를 만들어보세요...',
            'category': '식재료',
            'author': 'CookLove 편집팀',
            'created_at': '2025-01-13',
            'image_url': '/static/images/blog3.jpg',
            'views': 756,
            'likes': 45
        },
        {
            'id': 4,
            'title': '단백질 섭취를 늘리는 간단한 방법',
            'content': '근육량 증가와 건강을 위한 단백질 섭취 방법을 알아보세요...',
            'category': '건강',
            'author': 'CookLove 영양사',
            'created_at': '2025-01-12',
            'image_url': '/static/images/blog4.jpg',
            'views': 1100,
            'likes': 78
        },
        {
            'id': 5,
            'title': '집에서 만드는 카페 스타일 디저트',
            'content': '카페에서 파는 것 같은 맛있는 디저트를 집에서 만들어보세요...',
            'category': '디저트',
            'author': 'CookLove 파티시에',
            'created_at': '2025-01-11',
            'image_url': '/static/images/blog5.jpg',
            'views': 890,
            'likes': 92
        },
        {
            'id': 6,
            'title': '식품 보관법과 유통기한 관리',
            'content': '식재료를 오래 보관하고 신선하게 유지하는 방법을 알려드립니다...',
            'category': '생활팁',
            'author': 'CookLove 편집팀',
            'created_at': '2025-01-10',
            'image_url': '/static/images/blog6.jpg',
            'views': 650,
            'likes': 34
        }
    ]
    
    # 카테고리 필터링
    if category:
        filtered_posts = [post for post in mock_posts if post['category'] == category]
    else:
        filtered_posts = mock_posts
    
    # 페이지네이션
    total = len(filtered_posts)
    start = (page - 1) * per_page
    end = start + per_page
    posts = filtered_posts[start:end]
    
    return jsonify({
        'posts': posts,
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_pages': (total + per_page - 1) // per_page
    })

@app.route('/api/blog/categories')
def get_blog_categories():
    """블로그 카테고리 목록 조회"""
    categories = [
        {'name': '전체', 'count': 6},
        {'name': '건강', 'count': 2},
        {'name': '요리팁', 'count': 1},
        {'name': '식재료', 'count': 1},
        {'name': '디저트', 'count': 1},
        {'name': '생활팁', 'count': 1}
    ]
    return jsonify(categories)

# 마이페이지 API
@app.route('/api/user/profile')
def get_user_profile():
    """사용자 프로필 조회"""
    if 'user_id' not in session:
        return jsonify({'error': '로그인이 필요합니다'}), 401
    
    user = User.query.get(session['user_id'])
    if not user:
        return jsonify({'error': '사용자를 찾을 수 없습니다'}), 404
    
    # 사용자 선호도 파싱
    preferences = json.loads(user.preferences) if user.preferences else {}
    
    return jsonify({
        'id': user.id,
        'email': user.email,
        'name': preferences.get('name', '사용자'),
        'daily_calories': user.daily_calories,
        'activity_level': preferences.get('activity_level', 'moderate'),
        'interests': preferences.get('interests', []),
        'created_at': user.created_at.strftime('%Y-%m-%d')
    })

@app.route('/api/user/profile', methods=['PUT'])
def update_user_profile():
    """사용자 프로필 업데이트"""
    if 'user_id' not in session:
        return jsonify({'error': '로그인이 필요합니다'}), 401
    
    user = User.query.get(session['user_id'])
    if not user:
        return jsonify({'error': '사용자를 찾을 수 없습니다'}), 404
    
    data = request.get_json()
    
    # 기존 선호도 파싱
    preferences = json.loads(user.preferences) if user.preferences else {}
    
    # 프로필 정보 업데이트
    if 'name' in data:
        preferences['name'] = data['name']
    if 'daily_calories' in data:
        user.daily_calories = data['daily_calories']
    if 'activity_level' in data:
        preferences['activity_level'] = data['activity_level']
    if 'interests' in data:
        preferences['interests'] = data['interests']
    
    # 선호도 저장
    user.preferences = json.dumps(preferences, ensure_ascii=False)
    
    try:
        db.session.commit()
        return jsonify({'message': '프로필이 업데이트되었습니다'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '프로필 업데이트 실패'}), 500

@app.route('/api/user/favorites')
def get_user_favorites():
    """사용자 즐겨찾기 목록 조회"""
    if 'user_id' not in session:
        return jsonify({'error': '로그인이 필요합니다'}), 401
    
    user = User.query.get(session['user_id'])
    if not user:
        return jsonify({'error': '사용자를 찾을 수 없습니다'}), 404
    
    # 즐겨찾기 레시피 ID 파싱
    favorite_ids = json.loads(user.favorites) if user.favorites else []
    
    # 즐겨찾기 레시피 조회
    favorite_recipes = Recipe.query.filter(Recipe.id.in_(favorite_ids)).all()
    
    recipes = []
    for recipe in favorite_recipes:
        recipes.append({
            'id': recipe.id,
            'name': recipe.name,
            'category': json.loads(recipe.category)[0] if recipe.category else '',
            'calories': recipe.calories,
            'price': recipe.price,
            'cooking_time': recipe.cooking_time,
            'difficulty': recipe.difficulty,
            'image_url': recipe.image_url
        })
    
    return jsonify(recipes)

@app.route('/api/user/meal-plans')
def get_user_meal_plans():
    """사용자 식단 목록 조회"""
    if 'user_id' not in session:
        return jsonify({'error': '로그인이 필요합니다'}), 401
    
    meal_plans = MealPlan.query.filter_by(user_id=session['user_id']).order_by(MealPlan.created_at.desc()).all()
    
    plans = []
    for plan in meal_plans:
        plans.append({
            'id': plan.id,
            'period': plan.period,
            'total_calories': plan.total_calories,
            'total_price': plan.total_price,
            'created_at': plan.created_at.strftime('%Y-%m-%d'),
            'meals_count': len(json.loads(plan.meals)) if plan.meals else 0
        })
    
    return jsonify(plans)

@app.route('/api/user/favorites/<int:recipe_id>', methods=['POST'])
def add_favorite(recipe_id):
    """즐겨찾기에 레시피 추가"""
    if 'user_id' not in session:
        return jsonify({'error': '로그인이 필요합니다'}), 401
    
    user = User.query.get(session['user_id'])
    if not user:
        return jsonify({'error': '사용자를 찾을 수 없습니다'}), 404
    
    # 레시피 존재 확인
    recipe = Recipe.query.get(recipe_id)
    if not recipe:
        return jsonify({'error': '레시피를 찾을 수 없습니다'}), 404
    
    # 현재 즐겨찾기 목록 가져오기
    favorite_ids = json.loads(user.favorites) if user.favorites else []
    
    # 이미 즐겨찾기에 있는지 확인
    if recipe_id in favorite_ids:
        return jsonify({'error': '이미 즐겨찾기에 추가된 레시피입니다'}), 400
    
    # 즐겨찾기에 추가
    favorite_ids.append(recipe_id)
    user.favorites = json.dumps(favorite_ids)
    
    try:
        db.session.commit()
        return jsonify({'message': '즐겨찾기에 추가되었습니다'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '즐겨찾기 추가 실패'}), 500

@app.route('/api/user/favorites/<int:recipe_id>', methods=['DELETE'])
def remove_favorite(recipe_id):
    """즐겨찾기에서 레시피 제거"""
    if 'user_id' not in session:
        return jsonify({'error': '로그인이 필요합니다'}), 401
    
    user = User.query.get(session['user_id'])
    if not user:
        return jsonify({'error': '사용자를 찾을 수 없습니다'}), 404
    
    # 현재 즐겨찾기 목록 가져오기
    favorite_ids = json.loads(user.favorites) if user.favorites else []
    
    # 즐겨찾기에서 제거
    if recipe_id in favorite_ids:
        favorite_ids.remove(recipe_id)
        user.favorites = json.dumps(favorite_ids)
        
        try:
            db.session.commit()
            return jsonify({'message': '즐겨찾기에서 제거되었습니다'})
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': '즐겨찾기 제거 실패'}), 500
    else:
        return jsonify({'error': '즐겨찾기에 없는 레시피입니다'}), 400

@app.route('/api/recipes/<int:recipe_id>/rating')
def get_recipe_rating(recipe_id):
    """레시피 평점 정보 조회"""
    # 레시피 존재 확인
    recipe = Recipe.query.get_or_404(recipe_id)
    
    # 리뷰 통계 계산
    reviews = Review.query.filter_by(recipe_id=recipe_id).all()
    
    if not reviews:
        return jsonify({
            'avg_rating': 0,
            'total_reviews': 0,
            'rating_counts': {str(i): 0 for i in range(1, 6)}
        })
    
    # 평균 평점 계산
    total_rating = sum(review.rating for review in reviews)
    avg_rating = round(total_rating / len(reviews), 1)
    
    # 평점별 개수 계산
    rating_counts = {str(i): 0 for i in range(1, 6)}
    for review in reviews:
        rating_counts[str(review.rating)] += 1
    
    return jsonify({
        'avg_rating': avg_rating,
        'total_reviews': len(reviews),
        'rating_counts': rating_counts
    })

@app.route('/api/user/change-password', methods=['POST'])
def change_password():
    """비밀번호 변경"""
    if 'user_id' not in session:
        return jsonify({'error': '로그인이 필요합니다'}), 401
    
    data = request.get_json()
    current_password = data.get('current_password')
    new_password = data.get('new_password')
    
    if not current_password or not new_password:
        return jsonify({'error': '현재 비밀번호와 새 비밀번호를 입력해주세요'}), 400
    
    user = User.query.get(session['user_id'])
    if not user:
        return jsonify({'error': '사용자를 찾을 수 없습니다'}), 404
    
    # 현재 비밀번호 확인
    if not bcrypt.checkpw(current_password.encode('utf-8'), user.password_hash.encode('utf-8')):
        return jsonify({'error': '현재 비밀번호가 올바르지 않습니다'}), 400
    
    # 새 비밀번호 해시화
    hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    user.password_hash = hashed_password
    
    try:
        db.session.commit()
        return jsonify({'message': '비밀번호가 변경되었습니다'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '비밀번호 변경 실패'}), 500

# 리뷰 API
@app.route('/api/recipes/<int:recipe_id>/reviews')
def get_recipe_reviews(recipe_id):
    """특정 요리의 리뷰 목록 조회"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    reviews = Review.query.filter_by(recipe_id=recipe_id)\
        .order_by(Review.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    review_list = []
    for review in reviews.items:
        user = User.query.get(review.user_id)
        user_preferences = json.loads(user.preferences) if user.preferences else {}
        
        review_list.append({
            'id': review.id,
            'rating': review.rating,
            'comment': review.comment,
            'created_at': review.created_at.strftime('%Y-%m-%d %H:%M'),
            'user_name': user_preferences.get('name', '익명'),
            'user_id': review.user_id
        })
    
    # 평균 평점 계산
    avg_rating = db.session.query(db.func.avg(Review.rating))\
        .filter_by(recipe_id=recipe_id).scalar()
    total_reviews = Review.query.filter_by(recipe_id=recipe_id).count()
    
    return jsonify({
        'reviews': review_list,
        'total': reviews.total,
        'page': page,
        'per_page': per_page,
        'total_pages': reviews.pages,
        'avg_rating': round(float(avg_rating), 1) if avg_rating else 0,
        'total_reviews': total_reviews
    })

@app.route('/api/recipes/<int:recipe_id>/reviews', methods=['POST'])
def add_recipe_review(recipe_id):
    """요리 리뷰 추가"""
    if 'user_id' not in session:
        return jsonify({'error': '로그인이 필요합니다'}), 401
    
    data = request.get_json()
    rating = data.get('rating')
    comment = data.get('comment', '')
    
    if not rating or rating < 1 or rating > 5:
        return jsonify({'error': '평점은 1-5 사이의 값이어야 합니다'}), 400
    
    # 이미 리뷰를 작성했는지 확인
    existing_review = Review.query.filter_by(
        recipe_id=recipe_id, 
        user_id=session['user_id']
    ).first()
    
    if existing_review:
        return jsonify({'error': '이미 이 요리에 대한 리뷰를 작성하셨습니다'}), 400
    
    # 요리가 존재하는지 확인
    recipe = Recipe.query.get(recipe_id)
    if not recipe:
        return jsonify({'error': '요리를 찾을 수 없습니다'}), 404
    
    # 새 리뷰 생성
    review = Review(
        recipe_id=recipe_id,
        user_id=session['user_id'],
        rating=rating,
        comment=comment
    )
    
    try:
        db.session.add(review)
        db.session.commit()
        return jsonify({'message': '리뷰가 등록되었습니다', 'review_id': review.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '리뷰 등록 실패'}), 500

@app.route('/api/reviews/<int:review_id>', methods=['PUT'])
def update_review(review_id):
    """리뷰 수정"""
    if 'user_id' not in session:
        return jsonify({'error': '로그인이 필요합니다'}), 401
    
    review = Review.query.get(review_id)
    if not review:
        return jsonify({'error': '리뷰를 찾을 수 없습니다'}), 404
    
    if review.user_id != session['user_id']:
        return jsonify({'error': '본인의 리뷰만 수정할 수 있습니다'}), 403
    
    data = request.get_json()
    rating = data.get('rating')
    comment = data.get('comment')
    
    if rating and (rating < 1 or rating > 5):
        return jsonify({'error': '평점은 1-5 사이의 값이어야 합니다'}), 400
    
    if rating:
        review.rating = rating
    if comment is not None:
        review.comment = comment
    review.updated_at = datetime.utcnow()
    
    try:
        db.session.commit()
        return jsonify({'message': '리뷰가 수정되었습니다'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': '리뷰 수정 실패'}), 500

@app.route('/api/reviews/<int:review_id>', methods=['DELETE'])
def delete_review(review_id):
    """리뷰 삭제"""
    if 'user_id' not in session:
        return jsonify({'error': '로그인이 필요합니다'}), 401
    
    review = Review.query.get(review_id)
    if not review:
        return jsonify({'error': '리뷰를 찾을 수 없습니다'}), 404
    
    if review.user_id != session['user_id']:
        return jsonify({'error': '본인의 리뷰만 삭제할 수 있습니다'}), 403
    
    try:
        db.session.delete(review)
        db.session.commit()
        return api_error_response('리뷰가 삭제되었습니다', 200)
    except Exception as e:
        db.session.rollback()
        return api_error_response('리뷰 삭제 실패', 500)

# 에러 핸들러
@app.errorhandler(404)
def not_found_error(error):
    return render_template('error.html', 
                         error_code=404, 
                         error_message='페이지를 찾을 수 없습니다'), 404

@app.errorhandler(403)
def forbidden_error(error):
    return render_template('error.html', 
                         error_code=403, 
                         error_message='접근 권한이 없습니다'), 403

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('error.html', 
                         error_code=500, 
                         error_message='서버 내부 오류가 발생했습니다'), 500

@app.errorhandler(400)
def bad_request_error(error):
    return render_template('error.html', 
                         error_code=400, 
                         error_message='잘못된 요청입니다'), 400

@app.errorhandler(Exception)
def handle_exception(e):
    # 개발 환경에서는 원래 에러를 보여주고, 운영 환경에서는 일반적인 에러 페이지
    if app.debug:
        return str(e), 500
    
    db.session.rollback()
    return render_template('error.html', 
                         error_code=500, 
                         error_message='예상치 못한 오류가 발생했습니다'), 500

# API 에러 응답 개선
def api_error_response(message, status_code=400):
    response = {
        'error': message,
        'status_code': status_code,
        'timestamp': datetime.utcnow().isoformat()
    }
    return jsonify(response), status_code

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5002)
