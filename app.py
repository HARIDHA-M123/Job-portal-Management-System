import os
import hashlib
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, session, send_from_directory
from functools import wraps

# Simple database connection for SQLite
class DatabaseConnection:
    def __init__(self):
        self.connection = None
    
    def connect(self):
        if self.connection is None:
            self.connection = sqlite3.connect('job_portal.db', check_same_thread=False)
            self.connection.row_factory = sqlite3.Row
        return self.connection
    
    def get_cursor(self):
        connection = self.connect()
        return connection.cursor()
    
    def commit(self):
        if self.connection:
            self.connection.commit()
    
    def rollback(self):
        if self.connection:
            self.connection.rollback()

db = DatabaseConnection()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key-for-job-portal'
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads', 'resumes')

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# User roles
JOB_SEEKER = 'job_seeker'
EMPLOYER = 'employer'
ADMIN = 'admin'

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(required_role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please log in to access this page.', 'error')
                return redirect(url_for('login'))
            if session.get('role') != required_role:
                flash('You do not have permission to access this page.', 'error')
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def get_current_user():
    if 'user_id' in session:
        cursor = db.get_cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],))
        user = cursor.fetchone()
        # Convert SQLite Row to dictionary
        if user:
            user_dict = {}
            for key in user.keys():
                user_dict[key] = user[key]
            return user_dict
    return None

@app.context_processor
def inject_user():
    return dict(current_user=get_current_user())

# Routes

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_password = hash_password(password)
        
        cursor = db.get_cursor()
        cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", 
                      (username, hashed_password))
        user = cursor.fetchone()
        
        if user:
            session['user_id'] = user['id']
            session['role'] = user['role']
            flash('Logged in successfully!', 'success')
            
            # Redirect based on role
            if user['role'] == JOB_SEEKER:
                return redirect(url_for('jobseeker_dashboard'))
            elif user['role'] == EMPLOYER:
                return redirect(url_for('employer_dashboard'))
            elif user['role'] == ADMIN:
                return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password.', 'error')
    
    return render_template('auth/login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        role = request.form['role']
        username = request.form['username']
        email = request.form['email']
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        # Validation
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('auth/register.html')
        
        # Check if username or email already exists
        cursor = db.get_cursor()
        cursor.execute("SELECT * FROM users WHERE username = ? OR email = ?", 
                      (username, email))
        existing_user = cursor.fetchone()
        
        if existing_user:
            flash('Username or email already exists.', 'error')
            return render_template('auth/register.html')
        
        # Hash password
        hashed_password = hash_password(password)
        
        # Insert user
        try:
            cursor.execute("""INSERT INTO users (username, email, password, role, first_name, last_name) 
                          VALUES (?, ?, ?, ?, ?, ?)""",
                          (username, email, hashed_password, role, first_name, last_name))
            db.commit()
            
            # Get the inserted user ID
            user_id = cursor.lastrowid
            
            # Create role-specific profile
            if role == JOB_SEEKER:
                cursor.execute("INSERT INTO job_seekers (user_id) VALUES (?)", (user_id,))
            elif role == EMPLOYER:
                cursor.execute("INSERT INTO employers (user_id) VALUES (?)", (user_id,))
            
            db.commit()
            
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.rollback()
            flash('Registration failed. Please try again.', 'error')
    
    return render_template('auth/register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))

# Job Seeker Routes
@app.route('/jobseeker/dashboard')
@login_required
@role_required(JOB_SEEKER)
def jobseeker_dashboard():
    return render_template('jobseeker/dashboard.html')

# Employer Routes
@app.route('/employer/dashboard')
@login_required
@role_required(EMPLOYER)
def employer_dashboard():
    return render_template('employer/dashboard.html')

# Admin Routes
@app.route('/admin/dashboard')
@login_required
@role_required(ADMIN)
def admin_dashboard():
    return render_template('admin/dashboard.html')

# Jobs Routes
@app.route('/jobs')
def jobs():
    cursor = db.get_cursor()
    cursor.execute("SELECT j.*, e.company_name FROM jobs j JOIN employers e ON j.employer_id = e.id WHERE j.status = 'active'")
    jobs_list = cursor.fetchall()
    return render_template('jobseeker/view_jobs.html', jobs=jobs_list)

# Additional routes for job seeker functionality
@app.route('/job/<int:job_id>')
def job_details(job_id):
    cursor = db.get_cursor()
    cursor.execute("""SELECT j.*, e.company_name FROM jobs j 
                  JOIN employers e ON j.employer_id = e.id 
                  WHERE j.id = ? AND j.status = 'active'""", (job_id,))
    job = cursor.fetchone()
    
    if not job:
        flash('Job not found.', 'error')
        return redirect(url_for('jobs'))
    
    return render_template('jobseeker/job_details.html', job=job)

@app.route('/job/<int:job_id>/apply', methods=['GET', 'POST'])
@login_required
@role_required(JOB_SEEKER)
def apply_job(job_id):
    cursor = db.get_cursor()
    cursor.execute("""SELECT j.*, e.company_name FROM jobs j 
                  JOIN employers e ON j.employer_id = e.id 
                  WHERE j.id = ? AND j.status = 'active'""", (job_id,))
    job = cursor.fetchone()
    
    if not job:
        flash('Job not found.', 'error')
        return redirect(url_for('jobs'))
    
    if request.method == 'POST':
        # Handle job application submission
        cover_letter = request.form.get('cover_letter', '')
        
        # In a real application, you would handle file upload here
        resume_path = 'sample_resume.pdf'  # Placeholder
        
        try:
            cursor.execute("""INSERT INTO applications (job_id, job_seeker_id, resume_path, cover_letter) 
                          VALUES (?, ?, ?, ?)""",
                          (job_id, session['user_id'], resume_path, cover_letter))
            db.commit()
            flash('Application submitted successfully!', 'success')
            return redirect(url_for('jobseeker_applications'))
        except Exception as e:
            db.rollback()
            flash('Failed to submit application. Please try again.', 'error')
    
    return render_template('jobseeker/apply_job.html', job=job)

@app.route('/jobseeker/my-applications')
@login_required
@role_required(JOB_SEEKER)
def jobseeker_applications():
    cursor = db.get_cursor()
    cursor.execute("""SELECT a.*, j.title as job_title, e.company_name 
                  FROM applications a 
                  JOIN jobs j ON a.job_id = j.id 
                  JOIN employers e ON j.employer_id = e.id 
                  WHERE a.job_seeker_id = ? 
                  ORDER BY a.applied_at DESC""", (session['user_id'],))
    applications = cursor.fetchall()
    
    return render_template('jobseeker/my_applications.html', applications=applications)

# Additional routes for employer functionality
@app.route('/employer/post-job', methods=['GET', 'POST'])
@login_required
@role_required(EMPLOYER)
def employer_post_job():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        requirements = request.form.get('requirements', '')
        skills_required = request.form.get('skills_required', '')
        experience_level = request.form.get('experience_level', '')
        job_type = request.form.get('job_type', '')
        location = request.form.get('location', '')
        salary = request.form.get('salary', None)
        
        if salary:
            salary = float(salary)
        
        try:
            cursor = db.get_cursor()
            cursor.execute("SELECT id FROM employers WHERE user_id = ?", (session['user_id'],))
            employer = cursor.fetchone()
            
            cursor.execute("""INSERT INTO jobs (employer_id, title, description, requirements, 
                          skills_required, experience_level, location, salary, job_type) 
                          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                          (employer['id'], title, description, requirements, skills_required,
                           experience_level, location, salary, job_type))
            db.commit()
            flash('Job posted successfully!', 'success')
            return redirect(url_for('employer_manage_jobs'))
        except Exception as e:
            db.rollback()
            flash('Failed to post job. Please try again.', 'error')
    
    return render_template('employer/post_job.html')

@app.route('/employer/manage-jobs')
@login_required
@role_required(EMPLOYER)
def employer_manage_jobs():
    cursor = db.get_cursor()
    cursor.execute("""SELECT j.*, COUNT(a.id) as applicant_count 
                  FROM jobs j 
                  LEFT JOIN applications a ON j.id = a.job_id 
                  WHERE j.employer_id = (SELECT id FROM employers WHERE user_id = ?) 
                  GROUP BY j.id 
                  ORDER BY j.created_at DESC""", (session['user_id'],))
    jobs = cursor.fetchall()
    
    return render_template('employer/manage_jobs.html', jobs=jobs)

@app.route('/employer/view-applicants')
@login_required
@role_required(EMPLOYER)
def employer_view_applicants():
    cursor = db.get_cursor()
    cursor.execute("""SELECT a.*, j.title as job_title, 
                  u.first_name || ' ' || u.last_name as applicant_name 
                  FROM applications a 
                  JOIN jobs j ON a.job_id = j.id 
                  JOIN job_seekers js ON a.job_seeker_id = js.id 
                  JOIN users u ON js.user_id = u.id 
                  WHERE j.employer_id = (SELECT id FROM employers WHERE user_id = ?) 
                  ORDER BY a.applied_at DESC""", (session['user_id'],))
    applications = cursor.fetchall()
    
    # Get jobs for the filter dropdown
    cursor.execute("SELECT id, title FROM jobs WHERE employer_id = (SELECT id FROM employers WHERE user_id = ?)", 
                  (session['user_id'],))
    jobs = cursor.fetchall()
    
    return render_template('employer/view_applicants.html', applications=applications, jobs=jobs)

# Additional routes for admin functionality
@app.route('/admin/manage-users')
@login_required
@role_required(ADMIN)
def admin_manage_users():
    cursor = db.get_cursor()
    cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
    users = cursor.fetchall()
    
    return render_template('admin/manage_users.html', users=users)

@app.route('/admin/manage-jobs')
@login_required
@role_required(ADMIN)
def admin_manage_jobs():
    cursor = db.get_cursor()
    cursor.execute("""SELECT j.*, e.company_name, 
                  u.first_name || ' ' || u.last_name as posted_by 
                  FROM jobs j 
                  JOIN employers e ON j.employer_id = e.id 
                  JOIN users u ON e.user_id = u.id 
                  ORDER BY j.created_at DESC""")
    jobs = cursor.fetchall()
    
    return render_template('admin/manage_jobs.html', jobs=jobs)

if __name__ == '__main__':
    app.run(debug=True)