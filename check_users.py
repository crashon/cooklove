#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
사용자 데이터베이스 확인 스크립트
"""

from app import app, db, User
import bcrypt

def check_users():
    """데이터베이스의 사용자 정보 확인"""
    with app.app_context():
        users = User.query.all()
        
        print("📊 데이터베이스 사용자 정보:")
        print(f"총 사용자 수: {len(users)}")
        print()
        
        for user in users:
            print(f"ID: {user.id}")
            print(f"이메일: {user.email}")
            print(f"비밀번호 해시: {user.password_hash[:50]}...")
            print(f"생성일: {user.created_at}")
            print("-" * 50)
            
        # 비밀번호 검증 테스트
        print("\n🔐 비밀번호 검증 테스트:")
        test_passwords = {
            'admin@cooklove.com': 'admin123',
            'chef@cooklove.com': 'chef123'
        }
        
        for email, password in test_passwords.items():
            user = User.query.filter_by(email=email).first()
            if user:
                is_valid = bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8'))
                print(f"{email}: {'✅ 비밀번호 일치' if is_valid else '❌ 비밀번호 불일치'}")
            else:
                print(f"{email}: ❌ 사용자 없음")

if __name__ == '__main__':
    check_users()
