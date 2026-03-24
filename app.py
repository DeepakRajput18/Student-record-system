import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import os
import re

app = Flask(__name__)
app.secret_key = 'super-secret-key-for-session'
DB_FILE = 'students.db'

# Admin Credentials (Hardcoded)
ADMIN_USERNAME = "admin123"
ADMIN_PASSWORD = "admin@07"

# --- Validation Helper Functions ---

def validate_name(name):
    if not name or len(name) < 2:
        return "Name must be at least 2 characters long."
    if not re.match(r"^[A-Za-z\s]+$", name):
        return "Name should only contain alphabets and spaces."
    return None

def validate_age(age):
    if not str(age).isdigit():
        return "Age must be a numeric value."
    age_int = int(age)
    if age_int < 1 or age_int > 100:
        return "Age must be between 1 and 100."
    return None

def validate_course(course):
    if not course or len(course) < 2:
        return "Course name must be at least 2 characters long."
    return None

def validate_email(email):
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_regex, email):
        return "Invalid email format (e.g., user@example.com)."
    return None

def validate_phone(phone):
    # Support 10 digits or +91 format
    phone_clean = phone.replace("+91", "").strip()
    if not phone_clean.isdigit() or len(phone_clean) != 10:
        return "Phone number must be exactly 10 digits."
    return None

def validate_address(address):
    if not address or len(address) < 5:
        return "Address must be at least 5 characters long."
    return None

def validate_username(username):
    if not username or len(username) < 4:
        return "Username must be at least 4 characters long."
    if " " in username:
        return "Username cannot contain spaces."
    return None

def validate_password(password):
    if len(password) < 6:
        return "Password must be at least 6 characters long."
    if not any(char.isdigit() for char in password) or not any(char.isalpha() for char in password):
        return "Password must contain at least one letter and one number."
    return None

# --- Database Functions ---

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            course TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            address TEXT
        )
    ''')
    cursor = conn.execute('PRAGMA table_info(students)')
    columns = [row[1] for row in cursor.fetchall()]
    if 'email' not in columns:
        conn.execute('ALTER TABLE students ADD COLUMN email TEXT')
    if 'phone' not in columns:
        conn.execute('ALTER TABLE students ADD COLUMN phone TEXT')
    if 'address' not in columns:
        conn.execute('ALTER TABLE students ADD COLUMN address TEXT')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- Routes ---

@app.route("/")
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    students = conn.execute('SELECT * FROM students').fetchall()
    conn.close()
    return render_template("index.html", students=students, 
                           username=session.get('username'), 
                           role=session.get('role'))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['user_id'] = 0
            session['username'] = ADMIN_USERNAME
            session['role'] = 'admin'
            return redirect(url_for('index'))
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = 'user'
            return redirect(url_for('index'))
        flash("Invalid username or password.", "danger")
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get('role') != 'admin':
        flash("Access Denied: Only Admin can register new users.", "danger")
        return redirect(url_for('index'))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        # Validation
        errors = []
        u_err = validate_username(username)
        p_err = validate_password(password)
        if u_err: errors.append(u_err)
        if p_err: errors.append(p_err)
        if errors:
            for err in errors: flash(err, "danger")
            return render_template("register.html", role=session.get('role'), 
                                   form_data={'username': username})
        hashed_password = generate_password_hash(password)
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed_password))
            conn.commit()
            flash(f"User '{username}' registered successfully!", "success")
            return redirect(url_for('index'))
        except sqlite3.IntegrityError:
            flash("Username already exists.", "danger")
        finally:
            conn.close()
    return render_template("register.html", role=session.get('role'))

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

@app.route("/add", methods=["GET", "POST"])
def add_student():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == "POST":
        form_data = {
            "name": request.form.get("name", "").strip(),
            "age": request.form.get("age", "").strip(),
            "course": request.form.get("course", "").strip(),
            "email": request.form.get("email", "").strip(),
            "phone": request.form.get("phone", "").strip(),
            "address": request.form.get("address", "").strip()
        }
        # Validation
        errors = [
            validate_name(form_data['name']),
            validate_age(form_data['age']),
            validate_course(form_data['course']),
            validate_email(form_data['email']),
            validate_phone(form_data['phone']),
            validate_address(form_data['address'])
        ]
        errors = [e for e in errors if e]
        if errors:
            for err in errors: flash(err, "danger")
            return render_template("add.html", role=session.get('role'), form_data=form_data)
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO students (name, age, course, email, phone, address) 
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (form_data['name'], int(form_data['age']), form_data['course'], 
              form_data['email'], form_data['phone'], form_data['address']))
        conn.commit()
        conn.close()
        flash("Student added successfully!", "success")
        return redirect(url_for("index"))
    return render_template("add.html", role=session.get('role'))

@app.route("/update/<int:student_id>", methods=["GET", "POST"])
def update_student(student_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    student = conn.execute('SELECT * FROM students WHERE id = ?', (student_id,)).fetchone()
    if student is None:
        conn.close()
        return redirect(url_for("index"))
    if request.method == "POST":
        form_data = {
            "name": request.form.get("name", "").strip(),
            "age": request.form.get("age", "").strip(),
            "course": request.form.get("course", "").strip(),
            "email": request.form.get("email", "").strip(),
            "phone": request.form.get("phone", "").strip(),
            "address": request.form.get("address", "").strip()
        }
        # Validation
        errors = [
            validate_name(form_data['name']),
            validate_age(form_data['age']),
            validate_course(form_data['course']),
            validate_email(form_data['email']),
            validate_phone(form_data['phone']),
            validate_address(form_data['address'])
        ]
        errors = [e for e in errors if e]
        if errors:
            for err in errors: flash(err, "danger")
            return render_template("update.html", student=form_data, role=session.get('role'), id=student_id)
        conn.execute('''
            UPDATE students 
            SET name = ?, age = ?, course = ?, email = ?, phone = ?, address = ? 
            WHERE id = ?
        ''', (form_data['name'], int(form_data['age']), form_data['course'], 
              form_data['email'], form_data['phone'], form_data['address'], student_id))
        conn.commit()
        conn.close()
        flash("Student updated successfully!", "success")
        return redirect(url_for("index"))
    conn.close()
    return render_template("update.html", student=student, role=session.get('role'))

@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    conn.execute('DELETE FROM students WHERE id = ?', (student_id,))
    conn.commit()
    conn.close()
    flash("Student deleted successfully!", "info")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
