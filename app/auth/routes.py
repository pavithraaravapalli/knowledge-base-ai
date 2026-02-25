from flask import Blueprint, render_template, redirect, url_for, flash, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User
from app.services.captcha import verify_captcha

auth = Blueprint('auth', __name__)


@auth.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('documents.dashboard'))
    return render_template('landing.html')


@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('documents.dashboard'))

    if request.method == 'POST':
        # Verify captcha
        captcha_token = request.form.get('h-captcha-response')
        if not captcha_token or not verify_captcha(captcha_token):
            flash('Captcha verification failed. Please try again.', 'danger')
            return redirect(url_for('auth.register'))

        username = request.form.get('username').strip()
        email    = request.form.get('email').strip()
        password = request.form.get('password')

        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return redirect(url_for('auth.register'))

        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'danger')
            return redirect(url_for('auth.register'))

        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')


@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('documents.dashboard'))

    if request.method == 'POST':
        # Verify captcha
        captcha_token = request.form.get('h-captcha-response')
        if not captcha_token or not verify_captcha(captcha_token):
            flash('Captcha verification failed. Please try again.', 'danger')
            return redirect(url_for('auth.login'))

        email    = request.form.get('email').strip()
        password = request.form.get('password')
        user     = User.query.filter_by(email=email).first()

        if not user or not check_password_hash(user.password_hash, password):
            flash('Invalid email or password.', 'danger')
            return redirect(url_for('auth.login'))

        login_user(user)
        return redirect(url_for('documents.dashboard'))

    return render_template('auth/login.html')


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('auth.login'))


@auth.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        form_type        = request.form.get('form_type')
        new_username     = request.form.get('username', '').strip()
        current_password = request.form.get('current_password', '')
        new_password     = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')

        if form_type == 'username':
            if not new_username:
                flash('Username cannot be empty.', 'danger')
                return redirect(url_for('auth.profile'))

            if new_username == current_user.username:
                flash('That is already your username.', 'info')
                return redirect(url_for('auth.profile'))

            if User.query.filter_by(username=new_username).first():
                flash('Username already taken.', 'danger')
                return redirect(url_for('auth.profile'))

            current_user.username = new_username
            db.session.commit()
            flash('Username updated successfully!', 'success')

        elif form_type == 'password':
            if not current_password:
                flash('Please enter your current password.', 'danger')
                return redirect(url_for('auth.profile'))

            if not check_password_hash(current_user.password_hash, current_password):
                flash('Current password is incorrect.', 'danger')
                return redirect(url_for('auth.profile'))

            if not new_password:
                flash('Please enter a new password.', 'danger')
                return redirect(url_for('auth.profile'))

            if len(new_password) < 6:
                flash('New password must be at least 6 characters.', 'danger')
                return redirect(url_for('auth.profile'))

            if new_password != confirm_password:
                flash('New passwords do not match.', 'danger')
                return redirect(url_for('auth.profile'))

            current_user.password_hash = generate_password_hash(new_password)
            db.session.commit()
            flash('Password updated successfully!', 'success')

    from app.models import Document, ChatSession
    doc_count  = Document.query.filter_by(user_id=current_user.id).count()
    chat_count = ChatSession.query.filter_by(user_id=current_user.id).count()

    return render_template('profile.html',
                           doc_count=doc_count,
                           chat_count=chat_count)