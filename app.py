from flask import Flask, render_template, redirect, url_for, request, flash
from extensions import db, login_manager
from models import User, MoodEntry
from flask_login import login_user, logout_user, login_required, current_user
import os
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key-mymindscape' # Change for production
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mindscape.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/', methods=['GET', 'POST'])
@login_required
def index():
    if request.method == 'POST':
        content = request.form.get('content')
        rating = request.form.get('rating')
        
        if not content or not rating:
            flash('Please describe your mood and give it a rating.', 'warning')
        else:
            new_entry = MoodEntry(content=content, rating=int(rating), author=current_user)
            db.session.add(new_entry)
            db.session.commit()
            flash('Mood tracked successfully!', 'success')
            return redirect(url_for('index'))
            
    return render_template('index.html', name=current_user.username)

def get_mood_emoji(rating):
    if rating <= 2:
        return "😭"
    elif rating <= 4:
        return "😔"
    elif rating <= 6:
        return "😐"
    elif rating <= 8:
        return "🙂"
    else:
        return "🤩"

@app.route('/mood-over-time')
@login_required
def mood_over_time():
    moods = MoodEntry.query.filter_by(user_id=current_user.id).order_by(MoodEntry.timestamp.asc()).all()
    
    dates = [mood.timestamp.strftime('%Y-%m-%d %H:%M') for mood in moods]
    ratings = [mood.rating for mood in moods]
        
    return render_template('mood_over_time.html', dates=dates, ratings=ratings)

@app.route('/settings')
@login_required
def settings():
    return render_template('settings.html')

@app.route('/delete-memories', methods=['POST'])
@login_required
def delete_memories():
    MoodEntry.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()
    flash('All memories have been deleted.', 'info')
    return redirect(url_for('index'))

@app.route('/delete-account', methods=['POST'])
@login_required
def delete_account():
    user = User.query.get(current_user.id)
    # Delete moods first (though cascade might handle it, explicit is safer without checking models deeply)
    MoodEntry.query.filter_by(user_id=current_user.id).delete()
    db.session.delete(user)
    db.session.commit()
    logout_user()
    flash('Your account has been deleted.', 'info')
    return redirect(url_for('register'))

@app.route('/history')
@login_required
def history():
    # Get all moods for current user, ordered by newest first
    moods = MoodEntry.query.filter_by(user_id=current_user.id).order_by(MoodEntry.timestamp.desc()).all()
    return render_template('history.html', moods=moods)

@app.route('/cheer-up')
def cheer_up():
    activities = [
        "Take a 10-minute walk outside.",
        "Listen to your favorite upbeat song.",
        "Drink a glass of water.",
        "Practice 4-7-8 breathing: Inhale for 4s, hold for 7s, exhale for 8s.",
        "Write down three things you are grateful for.",
        "Call a friend just to say hi.",
        "Watch a funny cat video.",
        "Stretch your body for 5 minutes.",
        "Read a chapter of a book.",
        "Do a random act of kindness."
    ]
    suggestion = random.choice(activities)
    return render_template('cheer_up.html', suggestion=suggestion, activities=activities)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        question = request.form.get('security_question')
        answer = request.form.get('security_answer')
        
        if len(password) < 8:
            flash('Password must be at least 8 characters long.', 'danger')
        elif User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
        elif User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
        else:
            new_user = User(
                first_name=first_name,
                last_name=last_name,
                username=username,
                email=email,
                security_question=question
            )
            new_user.set_password(password)
            new_user.set_security_answer(answer)
            
            db.session.add(new_user)
            db.session.commit()
            
            login_user(new_user)
            return redirect(url_for('index'))
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    step = request.args.get('step', '1') # Step 1: Username, Step 2: Question
    user_id = request.args.get('user_id')
    
    if request.method == 'POST':
        if step == '1':
            username = request.form.get('username')
            user = User.query.filter_by(username=username).first()
            if user:
                return redirect(url_for('forgot_password', step='2', user_id=user.id))
            else:
                flash('User not found.', 'danger')
        
        elif step == '2':
            ans = request.form.get('security_answer')
            new_pass = request.form.get('new_password')
            user = User.query.get(user_id)
            
            if user and user.check_security_answer(ans):
                user.set_password(new_pass)
                db.session.commit()
                flash('Password reset successfully! Please login.', 'success')
                return redirect(url_for('login'))
            else:
                flash('Incorrect answer.', 'danger')
                return redirect(url_for('forgot_password', step='2', user_id=user_id))

    # Render template logic
    question = None
    if step == '2' and user_id:
        user = User.query.get(user_id)
        if user:
            question = user.security_question
            
    return render_template('forgot_password.html', step=step, question=question, user_id=user_id)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
