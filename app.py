from flask import Flask, render_template, request, redirect, url_for, flash, session
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key'  # Change this to a secure secret key

# MongoDB connection
client = MongoClient('mongodb://localhost:27017/')
db = client['user_database']
users = db['users']
courses = db['courses']
certificates = db['certificates']
meetings = db['meetings']
settings = db['settings']
contacts = db['contacts']

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        name = request.form.get('name')
        
        # Check if user already exists
        if users.find_one({'email': email}):
            flash('Email already registered')
            return redirect(url_for('register'))
        
        # Create new user
        user = {
            'email': email,
            'password': generate_password_hash(password),
            'name': name,
            'created_at': datetime.datetime.utcnow()
        }
        users.insert_one(user)
        flash('Registration successful! Please login.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = users.find_one({'email': email})
        if user and check_password_hash(user['password'], password):
            session['user'] = email
            session['user_name'] = user.get('name', '')
            return redirect(url_for('dashboard'))
        
        flash('Invalid email or password')
    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    user_data = users.find_one({'email': session['user']})
    return render_template('dashboard.html', user=user_data)

@app.route('/courses')
@login_required
def courses_page():
    user_courses = courses.find({'user_email': session['user']})
    return render_template('courses.html', courses=user_courses)

@app.route('/progress')
@login_required
def progress():
    user_progress = courses.find({'user_email': session['user']})
    return render_template('progress.html', progress=user_progress)

@app.route('/certificates')
@login_required
def certificates_page():
    user_certificates = certificates.find({'user_email': session['user']})
    return render_template('certificates.html', certificates=user_certificates)

@app.route('/meetings')
@login_required
def meetings_page():
    user_meetings = meetings.find({'user_email': session['user']})
    return render_template('meetings.html', meetings=user_meetings)

@app.route('/settings')
@login_required
def settings_page():
    user_settings = settings.find_one({'user_email': session['user']})
    if request.method == 'POST':
        # Update user settings
        settings.update_one(
            {'user_email': session['user']},
            {'$set': request.form.to_dict()},
            upsert=True
        )
        flash('Settings updated successfully!')
        return redirect(url_for('settings_page'))
    return render_template('settings.html', settings=user_settings)

@app.route('/contact', methods=['GET', 'POST'])
@login_required
def contact():
    if request.method == 'POST':
        contact_data = {
            'user_email': session['user'],
            'subject': request.form.get('subject'),
            'message': request.form.get('message'),
            'created_at': datetime.datetime.utcnow()
        }
        contacts.insert_one(contact_data)
        flash('Message sent successfully!')
        return redirect(url_for('contact'))
    return render_template('contact.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('user_name', None)
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
