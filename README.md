# Student Record System

A simple and secure Student Record System built using Flask and SQLite.

## Features

- **Authentication System**: Secure login and logout functionality.
- **Admin Role**: Only administrators can register new users.
- **Student Management**: Full CRUD (Create, Read, Update, Delete) operations for student records.
- **Form Validation**: Comprehensive validation for names, age, email, phone numbers, and addresses.
- **Modern UI**: Clean and responsive interface using HTML templates and custom CSS.

## Tech Stack

- **Backend**: Python, Flask
- **Database**: SQLite
- **Security**: Password hashing with Werkzeug
- **Frontend**: HTML5, CSS3, Jinja2 Templates

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/DeepakRajput18/Student-record-system.git
   cd Student-record-system
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```
   The app will be available at `http://127.0.0.1:5000/`.

## Default Admin Credentials

- **Username**: `admin123`
- **Password**: `admin@07`

## Project Structure

- `app.py`: Main Flask application and database logic.
- `templates/`: HTML templates for the frontend.
- `requirements.txt`: List of Python dependencies.
- `students.db`: SQLite database (generated on first run).
- `.gitignore`: Files and folders to be ignored by Git.
