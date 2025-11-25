from functools import wraps
from flask import session, redirect, url_for, flash
import re
from datetime import datetime


def sanitize_input(text):
    """Sanitize user input to prevent XSS attacks"""
    if not text:
        return ""
    
    # Remove potentially harmful characters
    text = re.sub(r'[<>]', '', str(text))
    return text.strip()


def validate_usn(usn):
    """Validate USN format"""
    # Example: 1CR20CS001 or similar patterns
    pattern = r'^[0-9][A-Z]{2}[0-9]{2}[A-Z]{2,4}[0-9]{3}$'
    return bool(re.match(pattern, usn.upper()))


def validate_mobile(mobile):
    """Validate Indian mobile number"""
    pattern = r'^[6-9]\d{9}$'
    return bool(re.match(pattern, mobile))


def validate_email_format(email):
    """Basic email validation"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def format_date(date_obj):
    """Format datetime object to readable string"""
    if isinstance(date_obj, datetime):
        return date_obj.strftime('%d %B %Y')
    return str(date_obj)


def calculate_age_from_year(year):
    """Calculate approximate age from year"""
    try:
        current_year = datetime.now().year
        return current_year - int(year)
    except:
        return None


def get_profile_strength(profile):
    """
    Calculate profile strength based on sections completed
    Returns: dict with strength percentage and missing sections
    """
    sections = {
        'Personal Information': bool(profile.get('personalInfo', {}).get('fullName')),
        'Education': len(profile.get('education', [])) > 0,
        'Technical Skills': bool(profile.get('technicalSkills', {}).get('programmingLanguages')),
        'Soft Skills': bool(profile.get('softSkills', {}).get('languages')),
        'Projects': len(profile.get('projects', [])) > 0,
        'Career Goals': bool(profile.get('careerGoals', {}).get('clarity')),
        'Family Background': bool(profile.get('familyBackground', {}).get('income')),
        'Declaration': len(profile.get('declaration', [])) >= 3
    }
    
    completed = sum(1 for v in sections.values() if v)
    total = len(sections)
    strength = round((completed / total) * 100) if total > 0 else 0
    
    missing = [k for k, v in sections.items() if not v]
    
    return {
        'percentage': strength,
        'completed': completed,
        'total': total,
        'missing_sections': missing
    }


def generate_resume_filename(usn, name):
    """Generate sanitized filename for resume"""
    # Remove special characters and spaces
    clean_name = re.sub(r'[^a-zA-Z0-9]', '_', name)
    clean_usn = re.sub(r'[^a-zA-Z0-9]', '', usn)
    return f"resume_{clean_usn}_{clean_name}.pdf"


def chunk_list(lst, chunk_size):
    """Split list into chunks of specified size"""
    for i in range(0, len(lst), chunk_size):
        yield lst[i:i + chunk_size]


def merge_form_arrays(form_data, field_name):
    """
    Merge related array fields from form data
    Example: merge project_title[], project_desc[], project_tech[] into list of dicts
    """
    # This is a placeholder - actual implementation depends on specific needs
    return form_data.getlist(field_name)


def get_student_statistics(students_collection):
    """
    Get comprehensive statistics about students
    Returns: dict with various metrics
    """
    from db import calculate_profile_completion
    
    students = list(students_collection.find())
    
    if not students:
        return {
            'total': 0,
            'avg_completion': 0,
            'by_branch': {},
            'by_year': {}
        }
    
    # Calculate statistics
    total = len(students)
    completions = [calculate_profile_completion(s.get('profile', {})) for s in students]
    avg_completion = sum(completions) / total if total > 0 else 0
    
    # Group by branch
    by_branch = {}
    for student in students:
        branch = student.get('profile', {}).get('personalInfo', {}).get('branch', 'Unknown')
        by_branch[branch] = by_branch.get(branch, 0) + 1
    
    # Group by year
    by_year = {}
    for student in students:
        year = student.get('profile', {}).get('personalInfo', {}).get('currentYear', 'Unknown')
        by_year[year] = by_year.get(year, 0) + 1
    
    return {
        'total': total,
        'avg_completion': round(avg_completion, 2),
        'by_branch': by_branch,
        'by_year': by_year,
        'completions': completions
    }


def log_user_action(usn, action, details=""):
    """
    Log user actions for audit trail
    In production, this should write to a file or logging service
    """
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_entry = f"[{timestamp}] USN: {usn} | Action: {action} | Details: {details}"
    
    # For now, just print. In production, write to file or database
    print(log_entry)
    
    # Optional: Write to log file
    # with open('logs/user_actions.log', 'a') as f:
    #     f.write(log_entry + '\n')


def check_session_validity():
    """Check if user session is valid and not expired"""
    if 'usn' not in session:
        return False
    
    # Add additional checks like session timeout if needed
    # For example, check last_activity timestamp
    
    return True


def get_allowed_file_extensions():
    """Return allowed file extensions for uploads"""
    return {
        'photo': ['jpg', 'jpeg', 'png', 'gif'],
        'document': ['pdf', 'doc', 'docx'],
        'certificate': ['pdf', 'jpg', 'jpeg', 'png']
    }


def is_allowed_file(filename, file_type='photo'):
    """Check if uploaded file has allowed extension"""
    allowed = get_allowed_file_extensions().get(file_type, [])
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed


def create_breadcrumb(current_page):
    """Generate breadcrumb navigation"""
    breadcrumbs = {
        'dashboard': [('Home', '/'), ('Dashboard', None)],
        'profile': [('Home', '/'), ('Dashboard', '/dashboard'), ('Profile', None)],
        'resume': [('Home', '/'), ('Dashboard', '/dashboard'), ('Resume', None)],
        'admin': [('Home', '/'), ('Admin Dashboard', None)]
    }
    return breadcrumbs.get(current_page, [('Home', '/')])


def get_default_profile_structure():
    """Return empty profile structure for new users"""
    return {
        'personalInfo': {},
        'education': [],
        'technicalSkills': {
            'programmingLanguages': [],
            'tools': [],
            'onlineCourses': []
        },
        'softSkills': {
            'languages': [],
            'leadership': [],
            'extracurricular': []
        },
        'projects': [],
        'achievements': [],
        'experience': [],
        'certifications': [],
        'careerGoals': {},
        'familyBackground': {},
        'challenges': {
            'majorChallenges': [],
            'previousTraining': []
        },
        'motivation': {
            'expectations': []
        },
        'additionalInfo': {},
        'reviews': {
            'academicImprovements': [],
            'infrastructureImprovements': [],
            'studentDevImprovements': [],
            'careerImprovements': [],
            'adminImprovements': [],
            'innovationImprovements': []
        },
        'declaration': []
    }


def validate_profile_completeness(profile):
    """
    Validate if profile has minimum required data for resume generation
    Returns: (bool, list of missing fields)
    """
    required_fields = {
        'Personal Info': profile.get('personalInfo', {}).get('fullName'),
        'Email': profile.get('personalInfo', {}).get('email'),
        'Mobile': profile.get('personalInfo', {}).get('mobile'),
        'Education': len(profile.get('education', [])) > 0,
        'Skills': profile.get('technicalSkills', {}).get('programmingLanguages')
    }
    
    missing = [field for field, value in required_fields.items() if not value]
    is_complete = len(missing) == 0
    
    return is_complete, missing


def export_student_data_to_csv(students):
    """
    Convert student list to CSV format
    Returns: CSV string
    """
    import csv
    from io import StringIO
    
    output = StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow(['USN', 'Name', 'Email', 'Branch', 'Year', 'Profile Completion %'])
    
    # Data rows
    for student in students:
        profile = student.get('profile', {})
        personal_info = profile.get('personalInfo', {})
        
        writer.writerow([
            student.get('usn', ''),
            student.get('name', ''),
            student.get('email', ''),
            personal_info.get('branch', ''),
            personal_info.get('currentYear', ''),
            calculate_profile_completion(profile)
        ])
    
    return output.getvalue()


# Error messages
ERROR_MESSAGES = {
    'invalid_usn': 'Invalid USN format. Please check and try again.',
    'invalid_mobile': 'Invalid mobile number. Must be 10 digits starting with 6-9.',
    'invalid_email': 'Invalid email format.',
    'password_mismatch': 'Passwords do not match.',
    'weak_password': 'Password must be at least 8 characters long.',
    'usn_exists': 'This USN is already registered.',
    'user_not_found': 'User not found.',
    'unauthorized': 'You are not authorized to access this page.',
    'session_expired': 'Your session has expired. Please login again.',
    'invalid_credentials': 'Invalid USN or password.',
    'missing_required': 'Please fill all required fields.',
    'file_too_large': 'File size exceeds maximum limit of 16MB.',
    'invalid_file_type': 'Invalid file type. Please upload allowed file formats only.'
}


# Success messages
SUCCESS_MESSAGES = {
    'signup_success': 'Account created successfully! Please login.',
    'login_success': 'Welcome back! Login successful.',
    'profile_saved': 'Profile saved successfully!',
    'resume_generated': 'Resume generated successfully!',
    'logout_success': 'Logged out successfully.',
    'password_changed': 'Password changed successfully.',
    'data_exported': 'Data exported successfully.'
}


def get_error_message(error_key):
    """Get user-friendly error message"""
    return ERROR_MESSAGES.get(error_key, 'An error occurred. Please try again.')


def get_success_message(success_key):
    """Get success message"""
    return SUCCESS_MESSAGES.get(success_key, 'Operation completed successfully!')