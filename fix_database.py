from app import app, db, User
import os

def check_database():
    with app.app_context():
        try:
            # Check if database exists
            if not os.path.exists('quiz.db'):
                print("Database doesn't exist, creating...")
                db.create_all()
                print("Database created successfully")
                return

            # Check existing users
            users = User.query.all()
            print(f"Found {len(users)} users in database")

            for user in users:
                print(f"User: {user.username}, Email: {user.email}, First Name: {user.first_name}")

                # Fix any users with missing required fields
                if not user.email:
                    print(f"Fixing user {user.username} - missing email")
                    user.email = f"{user.username}@example.com"
                if not user.first_name:
                    user.first_name = "Unknown"
                if not user.last_name:
                    user.last_name = "User"
                if not user.dob:
                    from datetime import datetime
                    user.dob = datetime(2000, 1, 1).date()

            db.session.commit()
            print("Database check and fixes completed")

        except Exception as e:
            print(f"Database error: {e}")
            # If there are schema issues, recreate the database
            print("Recreating database due to schema changes...")
            if os.path.exists('quiz.db'):
                os.remove('quiz.db')
            db.create_all()
            print("Database recreated successfully")

if __name__ == '__main__':
    check_database()