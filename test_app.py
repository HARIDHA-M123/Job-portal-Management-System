import unittest
import os
import sys

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

class TestJobPortal(unittest.TestCase):
    
    def test_project_structure(self):
        """Test that all required files and directories exist"""
        required_files = [
            'app.py',
            'config.py',
            'requirements.txt',
            'README.md',
            '.env',
            'init_db.py',
            'run.py',
            'run.bat',
            'database/connection.py',
            'database/db.sql',
            'static/css/style.css',
            'static/js/script.js',
            'static/images/logo.png',
            'templates/base.html',
            'templates/index.html',
            'templates/common/header.html',
            'templates/common/footer.html',
            'templates/auth/login.html',
            'templates/auth/register.html',
            'templates/jobseeker/dashboard.html',
            'templates/jobseeker/view_jobs.html',
            'templates/jobseeker/job_details.html',
            'templates/jobseeker/apply_job.html',
            'templates/jobseeker/my_applications.html',
            'templates/employer/dashboard.html',
            'templates/employer/post_job.html',
            'templates/employer/manage_jobs.html',
            'templates/employer/view_applicants.html',
            'templates/admin/dashboard.html',
            'templates/admin/manage_users.html',
            'templates/admin/manage_jobs.html'
        ]
        
        for file_path in required_files:
            full_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), file_path)
            self.assertTrue(os.path.exists(full_path), f"Missing file: {file_path}")
    
    def test_imports(self):
        """Test that main modules can be imported"""
        try:
            import app
            import config
            import database.connection
        except ImportError as e:
            self.fail(f"Import failed: {e}")

if __name__ == '__main__':
    unittest.main()