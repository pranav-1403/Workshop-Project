from app import app, db, User
from werkzeug.security import generate_password_hash
from datetime import datetime

def test_registration():
    with app.app_context():
        # Clear existing users for testing
        User.query.delete()
        db.session.commit()

        # Test user creation
        test_user = User(
            first_name='Test',
            last_name='User',
            username='testuser',
            email='test@example.com',
            password=generate_password_hash('password123'),
            dob=datetime(2000, 1, 1).date(),
            phone='1234567890',
            role='user'
        )

        try:
            db.session.add(test_user)
            db.session.commit()
            print("✅ User registration test passed!")

            # Verify user was created
            user = User.query.filter_by(username='testuser').first()
            if user:
                print(f"✅ User created successfully: {user.username}, {user.email}")
            else:
                print("❌ User was not found after creation")

        except Exception as e:
            print(f"❌ User registration test failed: {e}")
            db.session.rollback()

if __name__ == '__main__':
    test_registration()