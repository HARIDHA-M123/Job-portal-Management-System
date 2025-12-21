# Job Portal Management System

A web-based platform that connects job seekers and employers. Employers can post job openings and manage applications, while job seekers can search and apply for jobs easily.

## Features

### For Job Seekers
- User registration and login
- Browse and search for jobs
- Apply for jobs with resume upload
- Track application status

### For Employers
- Post new job openings
- Manage job postings
- View and review applications
- Update application status

### For Admin (Optional)
- Manage users (job seekers and employers)
- Approve or remove job postings
- Monitor platform activity

## Technology Stack

### Frontend
- HTML5
- CSS3
- Bootstrap 5
- JavaScript

### Backend
- Python
- Flask (Web Framework)
- MySQL (Database)

### Database Tables
- Users
- Job Seekers
- Employers
- Jobs
- Applications

## Installation

1. Clone the repository
2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Set up the MySQL database using the schema in `database/db.sql`
4. Configure the database connection in `database/connection.py`
5. Run the application:
   ```
   python app.py
   ```

## Project Structure

```
Job_Portal_Management_System/
├── app.py
├── config.py
├── requirements.txt
├── database/
│   ├── db.sql
│   └── connection.py
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   └── images/
│       └── logo.png
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── common/
│   │   ├── header.html
│   │   └── footer.html
│   ├── auth/
│   │   ├── login.html
│   │   └── register.html
│   ├── jobseeker/
│   │   ├── dashboard.html
│   │   ├── view_jobs.html
│   │   ├── apply_job.html
│   │   └── my_applications.html
│   ├── employer/
│   │   ├── dashboard.html
│   │   ├── post_job.html
│   │   ├── manage_jobs.html
│   │   └── view_applicants.html
│   └── admin/
│       ├── dashboard.html
│       ├── manage_users.html
│       └── manage_jobs.html
├── uploads/
│   └── resumes/
└── README.md
```

## Future Enhancements

- Email notifications
- Resume parsing
- Admin analytics dashboard
- Role-based authentication
- Deployment on cloud platforms

