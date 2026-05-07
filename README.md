# Quiz Management System

A Flask-based web application for managing quizzes with user authentication, admin quiz creation, and leaderboard functionality.

## Features

- User registration and login
- Admin dashboard for creating quizzes and adding questions
- User dashboard for taking quizzes
- Automatic evaluation and result storage
- Leaderboard showing top scores per quiz
- Bootstrap-based responsive UI
- SQLite database for local storage

## Installation

1. Install Python 3.7+
2. Clone or download the project
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Run the application:
   ```
   python app.py
   ```
5. Open http://127.0.0.1:5000 in your browser

## Usage

- Register as a user or admin
- Admins can create quizzes and add multiple-choice questions
- Users can take available quizzes
- View results and leaderboard

## Technologies Used

- Flask
- SQLAlchemy
- WTForms
- Bootstrap 5
- SQLite