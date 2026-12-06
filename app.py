from flask import Flask, render_template, redirect, url_for, request, flash, send_from_directory, abort
from flask_login import LoginManager, login_user, login_required, logout_user
from werkzeug.security import generate_password_hash, check_password_hash
from forms import RegisterForm, LoginForm
from models import db, User, Student
from pathlib import Path
import subprocess
import sys
import json
import os

app = Flask(__name__, instance_relative_config=True)

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'change-me-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

OUTPUTS_DIR = Path("outputs").resolve()

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.route('/')
def home():
    return render_template('home.html', name="Prince Marwel S. Ladrera", section="BSECE-1C")

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        existing = User.query.filter_by(email=form.email.data).first()
        if existing:
            flash("An account with that email already exists.")
            return render_template('register.html', form=form)
        hashed_pw = generate_password_hash(form.password.data)
        user = User(email=form.email.data, password=hashed_pw)
        db.session.add(user)
        db.session.commit()
        flash("Registration successful! Please sign in.")
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash("Logged in successfully.")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid email or password.")
    return render_template('login.html', form=form)

@app.route('/outputs/<path:filename>')
@login_required
def serve_output(filename):
    target = (OUTPUTS_DIR / filename).resolve()
    if not str(target).startswith(str(OUTPUTS_DIR)) or not target.is_file():
        abort(404)
    return send_from_directory(target.parent, target.name)

@app.route('/dashboard')
@login_required
def dashboard():
    results_path = OUTPUTS_DIR / "tables" / "results.json"
    if not results_path.is_file():
        flash("Results file not found. Click 'Refresh Analysis Results' to generate it.")
        return redirect(url_for('home'))
    try:
        data = json.loads(results_path.read_text(encoding="utf-8"))
    except Exception as exc:
        flash(f"Could not read analysis results: {exc}")
        return redirect(url_for('home'))
    return render_template('dashboard.html', data=data)

@app.route('/refresh-analysis', methods=['POST'])
@login_required
def refresh_analysis():
    try:
        subprocess.run([sys.executable, "main.py"], check=True)
        flash("Analysis pipeline refreshed successfully.")
    except Exception as exc:
        flash(f"Pipeline execution error: {exc}")
    return redirect(url_for('dashboard'))

@app.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return render_template('logout.html')

@app.route('/students')
@login_required
def students():
    student_list = Student.query.all()
    return render_template('students.html', students=student_list)

@app.route('/add-student', methods=['POST'])
@login_required
def add_student():
    name = request.form['name']
    email = request.form['email']
    student = Student(full_name=name, email=email)
    db.session.add(student)
    db.session.commit()
    return redirect(url_for('students'))

@app.route('/delete-student/<int:id>')
@login_required
def delete_student(id):
    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()
    return redirect(url_for('students'))

if __name__ == '__main__':
    os.makedirs(app.instance_path, exist_ok=True)
    with app.app_context():
        db.create_all()
    app.run(debug=True)