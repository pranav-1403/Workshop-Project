from app import app, db
import os

with app.app_context():
    # Remove existing database
    if os.path.exists('quiz.db'):
        os.remove('quiz.db')
        print("Removed existing database")

    # Create new database with updated schema
    db.create_all()
    print("Created new database with updated schema")

print("Database reset complete!")