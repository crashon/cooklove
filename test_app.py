#!/usr/bin/env python3
"""
CookLove Application Test Suite
Comprehensive tests for API endpoints, database operations, and core functionality
"""

import unittest
import json
import tempfile
import os
from app import app, db, Recipe, User, Review, MealPlan, BlogPost
import bcrypt

class CookLoveTestCase(unittest.TestCase):
    """Base test case for CookLove application"""
    
    def setUp(self):
        """Set up test fixtures before each test method"""
        # Create a temporary database
        self.db_fd, app.config['DATABASE'] = tempfile.mkstemp()
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        app.config['WTF_CSRF_ENABLED'] = False
        
        self.app = app.test_client()
        self.app_context = app.app_context()
        self.app_context.push()
        
        # Create all database tables
        db.create_all()
        
        # Create test data
        self.create_test_data()
    
    def tearDown(self):
        """Clean up after each test method"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
        os.close(self.db_fd)
        os.unlink(app.config['DATABASE'])
    
    def create_test_data(self):
        """Create sample data for testing"""
        # Create test recipes
        recipe1 = Recipe(
            name='김치찌개',
            category='["한식"]',
            ingredients='["김치", "돼지고기", "두부", "대파"]',
            recipe_text='1. 김치를 볶는다\n2. 물을 넣고 끓인다\n3. 돼지고기와 두부를 넣는다',
            calories=350,
            price=8000,
            cooking_time=30,
            difficulty='쉬움',
            history='한국의 전통 음식',
            tips='김치는 잘 익은 것을 사용하세요'
        )
        
        recipe2 = Recipe(
            name='스파게티',
            category='["양식"]',
            ingredients='["스파게티면", "토마토소스", "마늘", "올리브오일"]',
            recipe_text='1. 면을 삶는다\n2. 소스를 만든다\n3. 면과 소스를 섞는다',
            calories=450,
            price=12000,
            cooking_time=25,
            difficulty='보통',
            history='이탈리아의 전통 파스타',
            tips='면은 알덴테로 삶으세요'
        )
        
        # Create test user
        hashed_password = bcrypt.hashpw('testpass123'.encode('utf-8'), bcrypt.gensalt())
        user = User(
            email='test@cooklove.com',
            password_hash=hashed_password.decode('utf-8'),
            preferences='{"name": "테스트유저", "interests": ["한식", "양식"]}',
            favorites='[]',
            daily_calories=2000
        )
        
        # Create test review
        review = Review(
            user_id=1,
            recipe_id=1,
            rating=5,
            comment='정말 맛있어요!'
        )
        
        # Create test blog post
        blog_post = BlogPost(
            title='건강한 요리 팁',
            content='건강한 요리를 위한 다양한 팁들을 소개합니다.',
            author='CookLove 팀',
            category='팁'
        )
        
        db.session.add_all([recipe1, recipe2, user, review, blog_post])
        db.session.commit()

class RecipeAPITestCase(CookLoveTestCase):
    """Test cases for Recipe API endpoints"""
    
    def test_get_recipes(self):
        """Test recipe list API"""
        response = self.app.get('/api/recipes')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('recipes', data)
        self.assertGreater(len(data['recipes']), 0)
        self.assertEqual(data['recipes'][0]['name'], '김치찌개')
    
    def test_get_recipe_by_id(self):
        """Test single recipe retrieval"""
        response = self.app.get('/api/recipes/1')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['name'], '김치찌개')
        self.assertEqual(data['calories'], 350)
    
    def test_get_nonexistent_recipe(self):
        """Test 404 for non-existent recipe"""
        response = self.app.get('/api/recipes/999')
        self.assertEqual(response.status_code, 404)
    
    def test_recipe_search(self):
        """Test recipe search functionality"""
        response = self.app.get('/api/recipes?search=김치')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertGreater(len(data['recipes']), 0)
        self.assertIn('김치', data['recipes'][0]['name'])
    
    def test_recipe_category_filter(self):
        """Test recipe filtering by category"""
        response = self.app.get('/api/recipes?category=한식')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertGreater(len(data['recipes']), 0)

class UserAPITestCase(CookLoveTestCase):
    """Test cases for User API endpoints"""
    
    def test_user_registration(self):
        """Test user registration"""
        user_data = {
            'email': 'newuser@test.com',
            'password': 'newpass123',
            'name': '새로운유저',
            'interests': ['한식'],
            'dailyCalories': 1800
        }
        
        response = self.app.post('/api/auth/register',
                               data=json.dumps(user_data),
                               content_type='application/json')
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertIn('user_id', data)
    
    def test_user_registration_duplicate_email(self):
        """Test registration with duplicate email"""
        user_data = {
            'email': 'test@cooklove.com',  # Already exists
            'password': 'newpass123'
        }
        
        response = self.app.post('/api/auth/register',
                               data=json.dumps(user_data),
                               content_type='application/json')
        
        self.assertEqual(response.status_code, 409)
    
    def test_user_login(self):
        """Test user login"""
        login_data = {
            'email': 'test@cooklove.com',
            'password': 'testpass123'
        }
        
        response = self.app.post('/api/auth/login',
                               data=json.dumps(login_data),
                               content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['email'], 'test@cooklove.com')
    
    def test_user_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        login_data = {
            'email': 'test@cooklove.com',
            'password': 'wrongpassword'
        }
        
        response = self.app.post('/api/auth/login',
                               data=json.dumps(login_data),
                               content_type='application/json')
        
        self.assertEqual(response.status_code, 401)

class FavoritesAPITestCase(CookLoveTestCase):
    """Test cases for Favorites API endpoints"""
    
    def login_user(self):
        """Helper method to login test user"""
        login_data = {
            'email': 'test@cooklove.com',
            'password': 'testpass123'
        }
        
        response = self.app.post('/api/auth/login',
                               data=json.dumps(login_data),
                               content_type='application/json')
        return response
    
    def test_add_favorite(self):
        """Test adding recipe to favorites"""
        self.login_user()
        
        response = self.app.post('/api/user/favorites/1')
        self.assertEqual(response.status_code, 201)
        
        data = json.loads(response.data)
        self.assertIn('message', data)
    
    def test_get_favorites(self):
        """Test getting user favorites"""
        self.login_user()
        
        # Add a favorite first
        self.app.post('/api/user/favorites/1')
        
        # Get favorites
        response = self.app.get('/api/user/favorites')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIsInstance(data, list)
    
    def test_remove_favorite(self):
        """Test removing recipe from favorites"""
        self.login_user()
        
        # Add a favorite first
        self.app.post('/api/user/favorites/1')
        
        # Remove it
        response = self.app.delete('/api/user/favorites/1')
        self.assertEqual(response.status_code, 200)

class MealPlanAPITestCase(CookLoveTestCase):
    """Test cases for Meal Plan API endpoints"""
    
    def login_user(self):
        """Helper method to login test user"""
        login_data = {
            'email': 'test@cooklove.com',
            'password': 'testpass123'
        }
        
        response = self.app.post('/api/auth/login',
                               data=json.dumps(login_data),
                               content_type='application/json')
        return response
    
    def test_generate_meal_plan(self):
        """Test meal plan generation"""
        meal_plan_data = {
            'selectedRecipes': [1, 2],
            'dailyCalories': 2000,
            'period': 'weekly',
            'budget': 15000,
            'mealsPerDay': 3,
            'dietType': '일반식'
        }
        
        response = self.app.post('/api/meal-plan/generate',
                               data=json.dumps(meal_plan_data),
                               content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('meals', data)
        self.assertIn('total_calories', data)
    
    def test_save_meal_plan(self):
        """Test saving meal plan"""
        self.login_user()
        
        meal_plan_data = {
            'period': 'weekly',
            'total_calories': 14000,
            'total_price': 105000,
            'meals': [
                [{'name': '김치찌개', 'calories': 350, 'price': 8000}]
            ],
            'preferences': {}
        }
        
        response = self.app.post('/api/meal-plan/save',
                               data=json.dumps(meal_plan_data),
                               content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])

class ReviewAPITestCase(CookLoveTestCase):
    """Test cases for Review API endpoints"""
    
    def login_user(self):
        """Helper method to login test user"""
        login_data = {
            'email': 'test@cooklove.com',
            'password': 'testpass123'
        }
        
        response = self.app.post('/api/auth/login',
                               data=json.dumps(login_data),
                               content_type='application/json')
        return response
    
    def test_get_recipe_reviews(self):
        """Test getting reviews for a recipe"""
        response = self.app.get('/api/recipes/1/reviews')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('reviews', data)
        self.assertIn('total_reviews', data)
    
    def test_add_review(self):
        """Test adding a review"""
        self.login_user()
        
        review_data = {
            'rating': 4,
            'comment': '맛있어요!'
        }
        
        response = self.app.post('/api/recipes/2/reviews',
                               data=json.dumps(review_data),
                               content_type='application/json')
        
        self.assertEqual(response.status_code, 201)
    
    def test_get_recipe_rating(self):
        """Test getting recipe rating statistics"""
        response = self.app.get('/api/recipes/1/rating')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('avg_rating', data)
        self.assertIn('total_reviews', data)
        self.assertIn('rating_counts', data)

class BlogAPITestCase(CookLoveTestCase):
    """Test cases for Blog API endpoints"""
    
    def test_get_blog_posts(self):
        """Test getting blog posts"""
        response = self.app.get('/api/blog')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('posts', data)
        self.assertGreater(len(data['posts']), 0)
    
    def test_get_blog_post_by_id(self):
        """Test getting single blog post"""
        response = self.app.get('/api/blog/1')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertEqual(data['title'], '건강한 요리 팁')

class DatabaseTestCase(CookLoveTestCase):
    """Test cases for database operations"""
    
    def test_recipe_model(self):
        """Test Recipe model"""
        recipe = Recipe.query.filter_by(name='김치찌개').first()
        self.assertIsNotNone(recipe)
        self.assertEqual(recipe.calories, 350)
        
        # Test JSON fields
        categories = json.loads(recipe.category)
        self.assertIn('한식', categories)
    
    def test_user_model(self):
        """Test User model"""
        user = User.query.filter_by(email='test@cooklove.com').first()
        self.assertIsNotNone(user)
        
        # Test password verification
        self.assertTrue(bcrypt.checkpw('testpass123'.encode('utf-8'), 
                                     user.password_hash.encode('utf-8')))
    
    def test_review_model(self):
        """Test Review model"""
        review = Review.query.first()
        self.assertIsNotNone(review)
        self.assertEqual(review.rating, 5)
        self.assertEqual(review.recipe_id, 1)

if __name__ == '__main__':
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_classes = [
        RecipeAPITestCase,
        UserAPITestCase,
        FavoritesAPITestCase,
        MealPlanAPITestCase,
        ReviewAPITestCase,
        BlogAPITestCase,
        DatabaseTestCase
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print(f"\n{'='*50}")
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    print(f"{'='*50}")
