import sqlite3
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database configuration
DB_FILE = 'job_portal.db'

def create_database():
    """Create the job_portal database if it doesn't exist"""
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()
    
    try:
        # Create tables
        create_tables(cursor)
        
        connection.commit()
        print("All tables created successfully.")
        
    except sqlite3.Error as err:
        print(f"Error: {err}")
        connection.rollback()
    finally:
        cursor.close()
        connection.close()

def create_tables(cursor):
    """Create all required tables"""
    
    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('job_seeker', 'employer', 'admin')),
            first_name TEXT,
            last_name TEXT,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Job seekers table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS job_seekers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            resume_path TEXT,
            skills TEXT,
            experience INTEGER,
            education TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    
    # Employers table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            company_name TEXT,
            company_description TEXT,
            website TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    
    # Jobs table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employer_id INTEGER,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            requirements TEXT,
            skills_required TEXT,
            experience_level TEXT,
            location TEXT,
            salary REAL,
            job_type TEXT CHECK(job_type IN ('full_time', 'part_time', 'contract', 'internship')),
            status TEXT DEFAULT 'active' CHECK(status IN ('active', 'inactive')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (employer_id) REFERENCES employers(id) ON DELETE CASCADE
        )
    """)
    
    # Applications table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER,
            job_seeker_id INTEGER,
            resume_path TEXT,
            cover_letter TEXT,
            status TEXT DEFAULT 'applied' CHECK(status IN ('applied', 'shortlisted', 'interview_scheduled', 'rejected')),
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
            FOREIGN KEY (job_seeker_id) REFERENCES job_seekers(id) ON DELETE CASCADE
        )
    """)
    
    print("Tables created successfully.")

def insert_sample_data():
    """Insert sample data for testing"""
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()
    
    try:
        # Insert admin user (using INSERT OR IGNORE to avoid duplicates)
        cursor.execute("""
            INSERT OR IGNORE INTO users (username, email, password, role, first_name, last_name)
            VALUES ('admin', 'admin@jobportal.com', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'admin', 'Admin', 'User')
        """)
        
        # Insert sample employer
        cursor.execute("""
            INSERT OR IGNORE INTO users (username, email, password, role, first_name, last_name)
            VALUES ('employer1', 'employer@company.com', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'employer', 'John', 'Doe')
        """)
        
        cursor.execute("""
            INSERT OR IGNORE INTO employers (user_id, company_name, company_description)
            VALUES (2, 'Tech Solutions Inc.', 'A leading technology company')
        """)
        
        # Insert sample job seeker
        cursor.execute("""
            INSERT OR IGNORE INTO users (username, email, password, role, first_name, last_name)
            VALUES ('jobseeker1', 'jobseeker@example.com', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'job_seeker', 'Jane', 'Smith')
        """)
        
        cursor.execute("""
            INSERT OR IGNORE INTO job_seekers (user_id, skills, experience)
            VALUES (3, 'Python, JavaScript, SQL', 5)
        """)
        
        # Insert sample job
        cursor.execute("""
            INSERT OR IGNORE INTO jobs (employer_id, title, description, requirements, skills_required, experience_level, location, salary, job_type)
            VALUES (1, 'Software Engineer', 'Develop web applications using Python and JavaScript', 'Bachelors degree in Computer Science', 'Python, JavaScript, SQL', 'mid_level', 'San Francisco, CA', 95000.00, 'full_time')
        """)
        
        connection.commit()
        print("Sample data inserted successfully.")
        
    except sqlite3.Error as err:
        print(f"Error inserting sample data: {err}")
        connection.rollback()
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    print("Initializing Job Portal Database...")
    create_database()
    insert_sample_data()
    print("Database initialization complete!")