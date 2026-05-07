from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, Email
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///quiz.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    first_name = db.Column(db.String(100), nullable=True, default='')
    last_name = db.Column(db.String(100), nullable=True, default='')
    email = db.Column(db.String(150), unique=True, nullable=False)
    dob = db.Column(db.Date, nullable=True)
    phone = db.Column(db.String(20), nullable=True, default='')
    role = db.Column(db.String(50), nullable=False, default='user')

class Quiz(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    questions = db.relationship('Question', backref='quiz', lazy=True)

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    option1 = db.Column(db.String(200), nullable=False)
    option2 = db.Column(db.String(200), nullable=False)
    option3 = db.Column(db.String(200), nullable=False)
    option4 = db.Column(db.String(200), nullable=False)
    correct_option = db.Column(db.Integer, nullable=False)  # 1,2,3,4

class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    date_taken = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

# Forms
class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class RegisterForm(FlaskForm):
    first_name = StringField('First Name', validators=[DataRequired(), Length(min=1, max=100)])
    last_name = StringField('Last Name', validators=[DataRequired(), Length(min=1, max=100)])
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=150)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(min=5, max=150)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    dob = StringField('Date of Birth', validators=[DataRequired()])
    phone = StringField('Phone Number (Optional)', validators=[Length(max=20)])
    submit = SubmitField('Register')

class QuizForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired()])
    description = TextAreaField('Description')
    submit = SubmitField('Create Quiz')

class QuestionForm(FlaskForm):
    question_text = TextAreaField('Question', validators=[DataRequired()])
    option1 = StringField('Option 1', validators=[DataRequired()])
    option2 = StringField('Option 2', validators=[DataRequired()])
    option3 = StringField('Option 3', validators=[DataRequired()])
    option4 = StringField('Option 4', validators=[DataRequired()])
    correct_option = SelectField('Correct Option', choices=[(1, 'Option 1'), (2, 'Option 2'), (3, 'Option 3'), (4, 'Option 4')], coerce=int, validators=[DataRequired()])
    submit = SubmitField('Add Question')

# Routes
@app.route('/')
def home():
    try:
        if 'user_id' in session:
            user = User.query.get(session['user_id'])
            if user and user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user:
                return redirect(url_for('user_dashboard'))
    except Exception as e:
        print(f"Session error: {e}")
        session.clear()  # Clear invalid session
    return render_template('login.html', form=LoginForm())

@app.route('/test_register', methods=['GET', 'POST'])
def test_register():
    form = RegisterForm()
    if request.method == 'POST':
        if form.validate_on_submit():
            return f"Form is valid! Data: {form.data}"
        else:
            return f"Form validation failed: {form.errors}"
    return render_template('register.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        print(f"Form data: {form.data}")  # Debug logging
        existing_user = User.query.filter_by(username=form.username.data).first()
        existing_email = User.query.filter_by(email=form.email.data).first()
        if existing_user:
            flash('Username already exists. Please choose a different one.', 'danger')
            return render_template('register.html', form=form)
        if existing_email:
            flash('Email already exists. Please choose a different one.', 'danger')
            return render_template('register.html', form=form)
        try:
            if not form.dob.data:
                flash('Date of birth is required.', 'danger')
                return render_template('register.html', form=form)
            dob = datetime.strptime(form.dob.data, '%Y-%m-%d').date()
            print(f"Parsed DOB: {dob}")  # Debug logging
        except ValueError as e:
            print(f"Date parsing error: {e}, received: '{form.dob.data}'")  # Debug logging
            flash('Invalid date format. Please select a valid date of birth.', 'danger')
            return render_template('register.html', form=form)
        hashed_password = generate_password_hash(form.password.data, method='pbkdf2:sha256')
        new_user = User(
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            username=form.username.data,
            email=form.email.data,
            password=hashed_password,
            dob=dob,
            phone=form.phone.data,
            role='user'
        )
        try:
            db.session.add(new_user)
            db.session.commit()
            print("User created successfully")  # Debug logging
            flash('Account created successfully!', 'success')
            return redirect(url_for('home'))
        except Exception as e:
            print(f"Database error: {e}")  # Debug logging
            db.session.rollback()
            flash('An error occurred while creating your account. Please try again.', 'danger')
            return render_template('register.html', form=form)
    else:
        print(f"Form validation failed: {form.errors}")  # Debug logging
    return render_template('register.html', form=form)

@app.route('/login', methods=['POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        # Check for admin login with default credentials
        if form.username.data == 'admin' and form.password.data == 'admin@1234':
            # Find or create admin user
            admin_user = User.query.filter_by(username='admin').first()
            if not admin_user:
                # Create admin user if doesn't exist
                admin_user = User(username='admin', password=generate_password_hash('admin@1234'), email='admin@quiz.com', role='admin')
                db.session.add(admin_user)
                db.session.commit()
            session['user_id'] = admin_user.id
            flash('Logged in successfully!', 'success')
            return redirect(url_for('admin_dashboard'))
        
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password, form.password.data):
            session['user_id'] = user.id
            flash('Logged in successfully!', 'success')
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid username or password', 'danger')
    return redirect(url_for('home'))

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Logged out successfully!', 'success')
    return redirect(url_for('home'))

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'user_id' not in session or User.query.get(session['user_id']).role != 'admin':
        return redirect(url_for('home'))
    user = User.query.get(session['user_id'])
    quizzes = Quiz.query.filter_by(admin_id=session['user_id']).all()
    return render_template('admin_dashboard.html', quizzes=quizzes, user=user)

@app.route('/admin/create_quiz', methods=['GET', 'POST'])
def create_quiz():
    if 'user_id' not in session or User.query.get(session['user_id']).role != 'admin':
        return redirect(url_for('home'))
    user = User.query.get(session['user_id'])
    form = QuizForm()
    if form.validate_on_submit():
        new_quiz = Quiz(title=form.title.data, description=form.description.data, admin_id=session['user_id'])
        db.session.add(new_quiz)
        db.session.commit()
        flash('Quiz created successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('create_quiz.html', form=form, user=user)

@app.route('/admin/quiz/<int:quiz_id>/add_question', methods=['GET', 'POST'])
def add_question(quiz_id):
    if 'user_id' not in session or User.query.get(session['user_id']).role != 'admin':
        return redirect(url_for('home'))
    user = User.query.get(session['user_id'])
    quiz = Quiz.query.get_or_404(quiz_id)
    if quiz.admin_id != session['user_id']:
        return redirect(url_for('home'))
    form = QuestionForm()
    if form.validate_on_submit():
        new_question = Question(
            quiz_id=quiz_id,
            question_text=form.question_text.data,
            option1=form.option1.data,
            option2=form.option2.data,
            option3=form.option3.data,
            option4=form.option4.data,
            correct_option=form.correct_option.data
        )
        db.session.add(new_question)
        db.session.commit()
        flash('Question added successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('add_question.html', form=form, quiz=quiz, user=user)

@app.route('/admin/quiz/<int:quiz_id>/question/<int:question_id>/edit', methods=['GET', 'POST'])
def edit_question(quiz_id, question_id):
    if 'user_id' not in session or User.query.get(session['user_id']).role != 'admin':
        return redirect(url_for('home'))
    user = User.query.get(session['user_id'])
    quiz = Quiz.query.get_or_404(quiz_id)
    question = Question.query.get_or_404(question_id)
    if quiz.admin_id != session['user_id'] or question.quiz_id != quiz_id:
        return redirect(url_for('home'))
    form = QuestionForm()
    if form.validate_on_submit():
        question.question_text = form.question_text.data
        question.option1 = form.option1.data
        question.option2 = form.option2.data
        question.option3 = form.option3.data
        question.option4 = form.option4.data
        question.correct_option = form.correct_option.data
        db.session.commit()
        flash('Question updated successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
    elif request.method == 'GET':
        form.question_text.data = question.question_text
        form.option1.data = question.option1
        form.option2.data = question.option2
        form.option3.data = question.option3
        form.option4.data = question.option4
        form.correct_option.data = question.correct_option
    return render_template('edit_question.html', form=form, quiz=quiz, question=question, user=user)

@app.route('/admin/quiz/<int:quiz_id>/question/<int:question_id>/delete')
def delete_question(quiz_id, question_id):
    if 'user_id' not in session or User.query.get(session['user_id']).role != 'admin':
        return redirect(url_for('home'))
    quiz = Quiz.query.get_or_404(quiz_id)
    question = Question.query.get_or_404(question_id)
    if quiz.admin_id != session['user_id'] or question.quiz_id != quiz_id:
        return redirect(url_for('home'))
    db.session.delete(question)
    db.session.commit()
    flash('Question deleted successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/quiz/<int:quiz_id>/delete')
def delete_quiz(quiz_id):
    if 'user_id' not in session or User.query.get(session['user_id']).role != 'admin':
        return redirect(url_for('home'))
    quiz = Quiz.query.get_or_404(quiz_id)
    if quiz.admin_id != session['user_id']:
        return redirect(url_for('home'))
    # Delete all questions first due to foreign key constraint
    Question.query.filter_by(quiz_id=quiz_id).delete()
    # Delete all results for this quiz
    Result.query.filter_by(quiz_id=quiz_id).delete()
    # Delete the quiz
    db.session.delete(quiz)
    db.session.commit()
    flash('Quiz deleted successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/user/dashboard')
def user_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('home'))
    user = User.query.get(session['user_id'])
    if user.role == 'admin':
        return redirect(url_for('admin_dashboard'))
    quizzes = Quiz.query.all()
    results = Result.query.filter_by(user_id=session['user_id']).all()
    quiz_titles = {q.id: q.title for q in Quiz.query.all()}
    return render_template('user_dashboard.html', quizzes=quizzes, results=results, user=user, quiz_titles=quiz_titles)

@app.route('/quiz/<int:quiz_id>')
def take_quiz(quiz_id):
    if 'user_id' not in session:
        return redirect(url_for('home'))
    user = User.query.get(session['user_id'])
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz_id).all()
    return render_template('take_quiz.html', quiz=quiz, questions=questions, user=user)

@app.route('/submit_quiz/<int:quiz_id>', methods=['POST'])
def submit_quiz(quiz_id):
    if 'user_id' not in session:
        return redirect(url_for('home'))
    quiz = Quiz.query.get_or_404(quiz_id)
    questions = Question.query.filter_by(quiz_id=quiz_id).all()
    score = 0
    for question in questions:
        answer = request.form.get(f'question_{question.id}')
        if answer and int(answer) == question.correct_option:
            score += 1
    result = Result(user_id=session['user_id'], quiz_id=quiz_id, score=score, total_questions=len(questions))
    db.session.add(result)
    db.session.commit()
    flash(f'Quiz submitted! Your score: {score}/{len(questions)}', 'success')
    return redirect(url_for('user_dashboard'))

@app.route('/results/<int:result_id>')
def view_result(result_id):
    if 'user_id' not in session:
        return redirect(url_for('home'))
    result = Result.query.get_or_404(result_id)
    if result.user_id != session['user_id']:
        return redirect(url_for('home'))
    user = User.query.get(session['user_id'])
    quiz = Quiz.query.get(result.quiz_id)
    return render_template('result.html', result=result, quiz=quiz, user=user)

@app.route('/leaderboard')
def leaderboard():
    if 'user_id' not in session:
        return redirect(url_for('home'))
    user = User.query.get(session['user_id'])
    # Simple leaderboard: top scores per quiz
    results = db.session.query(
        Result.quiz_id,
        Quiz.title,
        Result.user_id,
        User.username,
        Result.score,
        Result.total_questions,
        (Result.score * 100.0 / Result.total_questions).label('percentage')
    ).join(Quiz, Result.quiz_id == Quiz.id).join(User, Result.user_id == User.id).order_by(Result.quiz_id, db.desc('percentage')).all()
    return render_template('leaderboard.html', results=results, user=user)

if __name__ == '__main__':
    try:
        with app.app_context():
            db.drop_all()  # Drop all tables to ensure fresh schema
            db.create_all()
            print("Database initialized successfully")
    except Exception as e:
        print(f"Database initialization error: {e}")
        exit(1)

    import socket
    hostname = socket.gethostname()
    try:
        local_ip = socket.gethostbyname(hostname)
    except Exception:
        local_ip = '127.0.0.1'

    print("Starting Flask app...")
    print("Use one of these URLs in your browser on this PC:")
    print("  http://127.0.0.1:5000")
    print("  http://localhost:5000")
    print(f"If your devices are on the same network, use this IP from other devices:")
    print(f"  http://{local_ip}:5000")

    try:
        app.run(host='0.0.0.0', port=5000, debug=True)
    except Exception as e:
        print(f"Failed to start Flask app: {e}")
        exit(1)