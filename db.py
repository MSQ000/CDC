from flask_pymongo import PyMongo
from pymongo import MongoClient, ASCENDING
from bson import ObjectId
import datetime
from werkzeug.security import generate_password_hash, check_password_hash


def init_db(app):
    """Initialize MongoDB with indexes"""
    app.config["MONGO_URI"] = "mongodb://localhost:27017/CDC"
    mongo = PyMongo(app).db
    
    # Create indexes for better performance
    students_collection = mongo['students']
    resumes_collection = mongo['resumes']
    
    students_collection.create_index([("usn", ASCENDING)], unique=True)
    students_collection.create_index([("email", ASCENDING)])
    resumes_collection.create_index([("usn", ASCENDING)], unique=True)
    
    return mongo


def get_students_collection(mongo):
    return mongo['students']


def get_resumes_collection(mongo):
    return mongo['resumes']


def usn_exists(students_collection, usn):
    return students_collection.find_one({'usn': usn}) is not None


def insert_student(students_collection, data):
    """Insert student with hashed password"""
    # Hash the password before storing
    if 'password' in data:
        data['password'] = generate_password_hash(data['password'])
    
    # Initialize empty profile structure
    data['profile'] = {
        'personalInfo': {},
        'education': [],
        'technicalSkills': {},
        'softSkills': {},
        'projects': [],
        'achievements': [],
        'experience': [],
        'certifications': [],
        'careerGoals': {},
        'familyBackground': {},
        'challenges': {},
        'motivation': {},
        'additionalInfo': {},
        'reviews': {},
        'declaration': []
    }
    
    students_collection.insert_one(data)


def find_user_by_credentials(students_collection, usn, password):
    """Find user and verify password"""
    user = students_collection.find_one({'usn': usn})
    if user and check_password_hash(user['password'], password):
        return user
    return None


def find_user_by_usn(students_collection, usn):
    return students_collection.find_one({'usn': usn})


def update_user_profile(students_collection, usn, profile_data):
    """Update user profile with structured data"""
    students_collection.update_one(
        {'usn': usn}, 
        {'$set': {'profile': profile_data, 'updated_at': datetime.datetime.utcnow()}}
    )


def fetch_all_students(students_collection):
    return list(students_collection.find())


def save_resume(resumes_collection, usn, html_content):
    resume_data = {
        'usn': usn,
        'content': html_content,
        'last_updated': datetime.datetime.utcnow()
    }
    
    existing_resume = resumes_collection.find_one({'usn': usn})
    
    if existing_resume:
        resumes_collection.update_one(
            {'usn': usn},
            {'$set': resume_data}
        )
        return existing_resume['_id']
    else:
        result = resumes_collection.insert_one(resume_data)
        return result.inserted_id


def get_resume_by_usn(resumes_collection, usn):
    return resumes_collection.find_one({'usn': usn})


def get_all_resumes(resumes_collection):
    return list(resumes_collection.find())


def delete_student_by_usn(students_collection, usn):
    return students_collection.delete_one({'usn': usn})


def delete_resume_by_usn(resumes_collection, usn):
    return resumes_collection.delete_one({'usn': usn})


def calculate_profile_completion(profile):
    """Calculate profile completion percentage"""
    required_sections = [
        'personalInfo', 'education', 'technicalSkills', 'softSkills',
        'careerGoals', 'familyBackground', 'declaration'
    ]
    
    total_weight = len(required_sections)
    completed = 0
    
    for section in required_sections:
        if section in profile and profile[section]:
            # Check if section has meaningful data
            if isinstance(profile[section], dict):
                if any(profile[section].values()):
                    completed += 1
            elif isinstance(profile[section], list):
                if len(profile[section]) > 0:
                    completed += 1
    
    return round((completed / total_weight) * 100) if total_weight > 0 else 0