from flask import Flask, request, render_template, redirect, url_for, session, jsonify, flash, send_file
from flask_wtf.csrf import CSRFProtect
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash
import os
from db import (init_db, get_students_collection, get_resumes_collection, usn_exists, 
                insert_student, find_user_by_credentials, find_user_by_usn, 
                update_user_profile, fetch_all_students, save_resume, get_resume_by_usn, 
                get_all_resumes, delete_student_by_usn, delete_resume_by_usn,
                calculate_profile_completion)
from forms import StudentProfileForm
from xhtml2pdf import pisa
import io
from functools import wraps
from analysis.recommender import analyze_resume

app = Flask(__name__)

# Security Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['WTF_CSRF_ENABLED'] = True
app.config['WTF_CSRF_TIME_LIMIT'] = None  # No time limit for form submission

# Initialize CSRF Protection
csrf = CSRFProtect(app)

# Database initialization
mongo = init_db(app)
students_collection = get_students_collection(mongo)
resumes_collection = get_resumes_collection(mongo)

# File upload configuration
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

ADMIN_USN = os.environ.get('ADMIN_USN', 'admin001')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')


# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'usn' not in session:
            flash('Please login to access this page.', 'error')
            return redirect(url_for('landing'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            flash('Admin access required.', 'error')
            return redirect(url_for('landing'))
        return f(*args, **kwargs)
    return decorated_function


def html_to_pdf(html_string):
    """Convert HTML to PDF"""
    result = io.BytesIO()
    pdf = pisa.CreatePDF(
        io.StringIO(html_string),
        dest=result,
        link_callback=lambda uri, rel: os.path.join(os.getcwd(), uri.lstrip("/"))
    )
    if not pdf.err:
        return result.getvalue()
    return None


def transform_form_data_to_profile(form_data):
    """Transform form data into structured profile format"""
    
    profile = {
        'personalInfo': {
            'fullName': form_data.get('fullName', ''),
            'usn': form_data.get('usn', ''),
            'branch': form_data.get('branch', ''),
            'email': form_data.get('email', ''),
            'currentYear': form_data.get('currentYear', ''),
            'currentCgpa': form_data.get('currentCgpa', ''),
            'mobile': form_data.get('mobile', ''),
            'parentContact': form_data.get('parentContact', ''),
            'address': form_data.get('address', ''),
            'linkedin': form_data.get('linkedin', ''),
            'github': form_data.get('Github', ''),
            'summary': form_data.get('summary', ''),
            'photo': form_data.get('photo_filename', '')
        },
        'education': [],
        'technicalSkills': {
            'programmingLanguages': form_data.getlist('prog_lang[]'),
            'programmingOther': form_data.get('prog_lang_other', ''),
            'proficiencyLevel': form_data.get('progLevel', ''),
            'tools': form_data.getlist('tools[]'),
            'toolsOther': form_data.get('tools_other', ''),
            'onlineCourses': form_data.getlist('courses[]'),
            'coursesOther': form_data.get('courses_other', '')
        },
        'softSkills': {
            'languages': form_data.getlist('languages[]'),
            'languagesOther': form_data.get('languages_other', ''),
            'englishProficiency': {
                'speaking': form_data.get('speak', ''),
                'writing': form_data.get('write', ''),
                'reading': form_data.get('read', ''),
                'listening': form_data.get('listen', '')
            },
            'publicSpeaking': form_data.get('publicSpeaking', ''),
            'leadership': form_data.getlist('leadership[]'),
            'leadershipOther': form_data.get('leadership_other', ''),
            'extracurricular': form_data.getlist('extracurricular[]'),
            'extracurricularOther': form_data.get('extracurricular_other', '')
        },
        'projects': [],
        'achievements': [],
        'experience': [],
        'certifications': [],
        'careerGoals': {
            'clarity': form_data.get('careerGoalClarity', ''),
            'sectors': form_data.getlist('sectors[]'),
            'sectorsOther': form_data.get('sectors_other', ''),
            'roles': form_data.getlist('roles[]'),
            'rolesOther': form_data.get('roles_other', ''),
            'higherStudies': form_data.get('higherStudies', ''),
            'entrepreneurship': form_data.get('entrepreneur', '')
        },
        'familyBackground': {
            'income': form_data.get('familyIncome', ''),
            'fatherOccupation': form_data.get('fatherOccupation', ''),
            'motherOccupation': form_data.get('motherOccupation', ''),
            'firstGenGraduate': form_data.get('firstGen', ''),
            'financialSupport': form_data.get('financialSupport', '')
        },
        'challenges': {
            'majorChallenges': form_data.getlist('challenges[]'),
            'challengesOther': form_data.get('challenges_other', ''),
            'learningStyle': form_data.get('learningStyle', ''),
            'availableTime': form_data.get('availableTime', ''),
            'previousTraining': form_data.getlist('prevTraining[]'),
            'previousTrainingOther': form_data.get('prevTraining_other', '')
        },
        'motivation': {
            'level': form_data.get('motivation', ''),
            'expectations': form_data.getlist('expectations[]'),
            'expectationsOther': form_data.get('expectations_other', ''),
            'commitmentLevel': form_data.get('commitmentLevel', '')
        },
        'additionalInfo': {
            'competitiveExams': form_data.get('competitiveExam', ''),
            'specialSkills': form_data.get('specialSkills', ''),
            'healthLimitations': form_data.get('healthLimitations', ''),
            'comments': form_data.get('additionalComments', '')
        },
        'reviews': {
            'collegeRating': form_data.get('collegeRating', ''),
            'academicImprovements': form_data.getlist('improve_academic[]'),
            'infrastructureImprovements': form_data.getlist('improve_infra[]'),
            'studentDevImprovements': form_data.getlist('improve_studentdev[]'),
            'careerImprovements': form_data.getlist('improve_career[]'),
            'adminImprovements': form_data.getlist('improve_admin[]'),
            'innovationImprovements': form_data.getlist('improve_innov[]'),
            'recommendations': form_data.get('recommendations', '')
        },
        'declaration': form_data.getlist('declaration[]')
    }
    
    # Handle education array
    edu_levels = form_data.getlist('edu_level[]')
    edu_years = form_data.getlist('edu_year[]')
    edu_institutes = form_data.getlist('edu_institute[]')
    edu_percents = form_data.getlist('edu_percent[]')
    
    for i in range(len(edu_levels)):
        if edu_levels[i]:
            profile['education'].append({
                'level': edu_levels[i],
                'year': edu_years[i] if i < len(edu_years) else '',
                'institution': edu_institutes[i] if i < len(edu_institutes) else '',
                'percentage': edu_percents[i] if i < len(edu_percents) else ''
            })
    
    # Handle projects array
    project_titles = form_data.getlist('project_title[]')
    project_descs = form_data.getlist('project_desc[]')
    project_techs = form_data.getlist('project_tech[]')
    
    for i in range(len(project_titles)):
        if project_titles[i]:
            profile['projects'].append({
                'title': project_titles[i],
                'description': project_descs[i] if i < len(project_descs) else '',
                'technologies': project_techs[i] if i < len(project_techs) else ''
            })
    
    # Handle achievements array
    achievement_titles = form_data.getlist('achievement_title[]')
    achievement_descs = form_data.getlist('achievement_desc[]')
    
    for i in range(len(achievement_titles)):
        if achievement_titles[i]:
            profile['achievements'].append({
                'title': achievement_titles[i],
                'description': achievement_descs[i] if i < len(achievement_descs) else ''
            })
    
    # Handle experience array
    exp_titles = form_data.getlist('exp_title[]')
    exp_companies = form_data.getlist('exp_company[]')
    exp_durations = form_data.getlist('exp_duration[]')
    exp_descs = form_data.getlist('exp_desc[]')
    
    for i in range(len(exp_titles)):
        if exp_titles[i]:
            profile['experience'].append({
                'title': exp_titles[i],
                'company': exp_companies[i] if i < len(exp_companies) else '',
                'duration': exp_durations[i] if i < len(exp_durations) else '',
                'description': exp_descs[i] if i < len(exp_descs) else ''
            })
    
    # Handle certifications array
    cert_names = form_data.getlist('cert_name[]')
    cert_orgs = form_data.getlist('cert_org[]')
    cert_dates = form_data.getlist('cert_date[]')
    
    for i in range(len(cert_names)):
        if cert_names[i]:
            profile['certifications'].append({
                'name': cert_names[i],
                'organization': cert_orgs[i] if i < len(cert_orgs) else '',
                'date': cert_dates[i] if i < len(cert_dates) else ''
            })
    
    return profile


def prepare_resume_data(user):
    """Transform user profile data for resume template"""
    profile = user.get('profile', {})
    
    # Create a compatible structure for the resume template
    resume_data = {
        'usn': user.get('usn', ''),
        'name': user.get('name', ''),
        'email': user.get('email', ''),
        'profile': {
            'first_name': profile.get('personalInfo', {}).get('fullName', '').split()[0] if profile.get('personalInfo', {}).get('fullName') else '',
            'last_name': ' '.join(profile.get('personalInfo', {}).get('fullName', '').split()[1:]) if profile.get('personalInfo', {}).get('fullName') else '',
            'location': profile.get('personalInfo', {}).get('address', ''),
            'phone': profile.get('personalInfo', {}).get('mobile', ''),
            'email': profile.get('personalInfo', {}).get('email', ''),
            'linkedin': profile.get('personalInfo', {}).get('linkedin', ''),
            'github': profile.get('personalInfo', {}).get('github', ''),
            'summary': profile.get('personalInfo', {}).get('summary', ''),
            'education': [
                {
                    'institution': edu.get('institution', ''),
                    'degree': edu.get('level', ''),
                    'year': edu.get('year', ''),
                    'gpa': edu.get('percentage', '')
                }
                for edu in profile.get('education', [])
            ],
            'experience': [
                {
                    'title': exp.get('title', ''),
                    'company': exp.get('company', ''),
                    'duration': exp.get('duration', ''),
                    'desc': exp.get('description', '')
                }
                for exp in profile.get('experience', [])
            ],
            'projects': [
                {
                    'title': proj.get('title', ''),
                    'desc': proj.get('description', ''),
                    'tech': proj.get('technologies', '')
                }
                for proj in profile.get('projects', [])
            ],
            'skills': profile.get('technicalSkills', {}).get('programmingLanguages', []),
            'achievements': [
                {
                    'title': ach.get('title', ''),
                    'desc': ach.get('description', '')
                }
                for ach in profile.get('achievements', [])
            ],
            'certifications': [
                {
                    'name': cert.get('name', ''),
                    'org': cert.get('organization', ''),
                    'date': cert.get('date', '')
                }
                for cert in profile.get('certifications', [])
            ]
        }
    }
    
    return resume_data


@app.route('/')
def landing():
    return render_template('landing.html')


@app.route('/signup', methods=['POST'])
def signup():
    try:
        data = {
            'name': request.form['name'].strip(),
            'usn': request.form['usn'].strip(),
            'mobile': request.form['mobile'].strip(),
            'email': request.form['email'].strip(),
            'gender': request.form['gender'].strip(),
            'password': request.form['password']
        }
        
        if usn_exists(students_collection, data['usn']):
            flash("USN already exists!", "error")
            return redirect(url_for('landing'))
        
        insert_student(students_collection, data)
        flash("Signup successful! Please login.", "success")
        return redirect(url_for('landing'))
    except Exception as e:
        flash(f"Error during signup: {str(e)}", "error")
        return redirect(url_for('landing'))


@app.route('/login', methods=['POST'])
def login():
    try:
        usn = request.form['usn']
        password = request.form['password']

        # Check for admin login
        if usn == ADMIN_USN and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('admin'))
        
        # Regular user login
        user = find_user_by_credentials(students_collection, usn, password)
        if user:
            session['usn'] = usn
            flash("Login successful!", "success")
            return redirect(url_for('user_dashboard', usn=usn))
        
        flash("Invalid credentials!", "error")
        return redirect(url_for('landing'))
    except Exception as e:
        flash(f"Error during login: {str(e)}", "error")
        return redirect(url_for('landing'))


@app.route('/user_dashboard/<usn>')
@login_required
def user_dashboard(usn):
    if session['usn'] != usn:
        flash("Unauthorized access!", "error")
        return redirect(url_for('landing'))
    
    user = find_user_by_usn(students_collection, usn)
    if not user:
        flash("User not found!", "error")
        return redirect(url_for('landing'))
    
    # Create form instance for CSRF token
    form = StudentProfileForm()
    
    return render_template('user_dash.html', user=user, form=form)


@app.route('/save_profile/<usn>', methods=['POST'])
@login_required
def save_profile(usn):
    if session['usn'] != usn:
        flash("Unauthorized access!", "error")
        return redirect(url_for('landing'))
    
    form = StudentProfileForm()
    
    # Validate form ive disableed it as i type error waas encountered
    # if form.validate_on_submit():
        
    if request.method == 'POST':
        try:
            # Handle file upload
            photo_filename = None
            if form.photo.data:
                file = form.photo.data
                filename = secure_filename(f"{usn}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                photo_filename = filename
            
            # Transform form data to profile structure
            profile_data = transform_form_data_to_profile(request.form)
            
            if photo_filename:
                profile_data['personalInfo']['photo'] = photo_filename
            
            # Update user profile in DB
            update_user_profile(students_collection, usn, profile_data)
            
            # Auto-update the resume HTML in DB
            user = find_user_by_usn(students_collection, usn)
            resume_user_data = prepare_resume_data(user)
            html_content = render_template('resume.html', user=resume_user_data)
            save_resume(resumes_collection, usn, html_content)
            
            flash("Profile saved successfully!", "success")
            
            # Check if logout action
            action = request.form.get('action')
            if action == 'save_and_logout':
                return redirect(url_for('logout'))
            
            return redirect(url_for('user_dashboard', usn=usn))
        
        except Exception as e:
            flash(f"Error saving profile: {str(e)}", "error")
            return redirect(url_for('user_dashboard', usn=usn))
    else:
        # Form validation failed - show errors
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"{field}: {error}", "error")
        return redirect(url_for('user_dashboard', usn=usn))


@app.route("/generate_resume/<usn>")
@login_required
def generate_resume(usn):
    if session['usn'] != usn:
        flash("Unauthorized access!", "error")
        return redirect(url_for('landing'))
    
    user = find_user_by_usn(students_collection, usn)
    if not user:
        flash("User not found!", "error")
        return redirect(url_for('landing'))
    
    resume_user_data = prepare_resume_data(user)
    html_content = render_template('resume.html', user=resume_user_data)
    save_resume(resumes_collection, usn, html_content)
    
    return render_template('resume.html', user=resume_user_data)


@app.route("/view_resume/<usn>")
def view_resume(usn):
    if not (session.get('admin_logged_in') or (session.get('usn') and session.get('usn') == usn)):
        flash("Unauthorized access!", "error")
        return redirect(url_for('landing'))
    
    user = find_user_by_usn(students_collection, usn)
    if not user:
        flash("User not found!", "error")
        return redirect(url_for('landing'))
    
    resume = get_resume_by_usn(resumes_collection, usn)
    if not resume:
        return redirect(url_for('generate_resume', usn=usn))
    
    return resume['content']


@app.route("/download_resume/<usn>")
def download_resume(usn):
    if not (session.get('admin_logged_in') or (session.get('usn') and session.get('usn') == usn)):
        flash("Unauthorized access!", "error")
        return redirect(url_for('landing'))
    
    user = find_user_by_usn(students_collection, usn)
    if not user:
        flash("User not found!", "error")
        return redirect(url_for('landing'))
    
    resume = get_resume_by_usn(resumes_collection, usn)
    if not resume:
        resume_user_data = prepare_resume_data(user)
        html_content = render_template('resume.html', user=resume_user_data)
        save_resume(resumes_collection, usn, html_content)
        resume = get_resume_by_usn(resumes_collection, usn)
    
    pdf = html_to_pdf(resume['content'])
    
    if pdf:
        return send_file(
            io.BytesIO(pdf),
            as_attachment=True,
            download_name=f"resume_{usn}.pdf",
            mimetype='application/pdf'
        )
    else:
        flash("Error generating PDF!", "error")
        return redirect(url_for('user_dashboard', usn=usn))

@app.route("/analysis/<usn>")
@login_required
def analysis(usn):
    # ✅ 1. Fetch student details
    student = find_user_by_usn(students_collection, usn)
    if not student:
        return "Student not found", 404

    form = StudentProfileForm(data=student)

    # ✅ 2. Build resume-like text
    resume_text = f"""
    Name: {form.fullName.data or ''}
    Branch: {form.branch.data or ''}
    Skills: {', '.join(form.prog_lang.data or [])}
    Tools: {', '.join(form.tools.data or [])}
    Courses: {', '.join(form.courses.data or [])}
    Other Skills: {form.prog_lang_other.data or ''}, {form.tools_other.data or ''}, {form.courses_other.data or ''}
    Special Skills: {form.specialSkills.data or ''}
    Career Interests: {', '.join(form.roles.data or [])}
    Other Role: {form.roles_other.data or ''}
    Preferred Sector: {', '.join(form.sectors.data or [])}
    Projects: {', '.join(form.project_title.data or [])}
    Project Tech: {', '.join(form.project_tech.data or [])}
    Experience: {', '.join(form.exp_title.data or [])}
    Certifications: {', '.join(form.cert_name.data or [])}
    Summary: {form.summary.data or ''}
    """

    # ✅ 3. Get interested job roles (for skill gap)
    interested_roles = []
    if form.roles.data:
        interested_roles.extend(form.roles.data)
    if form.roles_other.data:
        interested_roles.append(form.roles_other.data)

    # ✅ 4. Run recommender
    roles, skill_gaps = analyze_resume(resume_text, interested_roles)

    # ✅ 5. Render results
    return render_template(
        "analysis.html",
        user=student,
        usn=usn,
        roles=roles,          # top 3 recommended roles
        skill_gaps=skill_gaps  # skill gap info
    )


@app.route('/delete_student/<usn>', methods=['POST'])
@admin_required
def delete_student(usn):
    try:
        student_result = delete_student_by_usn(students_collection, usn)
        resume_result = delete_resume_by_usn(resumes_collection, usn)
        
        if student_result.deleted_count > 0:
            return jsonify({
                "success": True,
                "student_deleted": student_result.deleted_count,
                "resume_deleted": resume_result.deleted_count
            }), 200
        else:
            return jsonify({"error": "Student not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/admin")
@admin_required
def admin():
    students = fetch_all_students(students_collection)
    student_list = []
    
    for student in students:
        profile = student.get('profile', {})
        completion = calculate_profile_completion(profile)
        
        student_list.append({
            'usn': student['usn'],
            'name': student['name'],
            'email': student['email'],
            'branch': profile.get('personalInfo', {}).get('branch', 'N/A'),
            'profile_completion': completion,
        })
    
    return render_template('admin_dashboard2.html', students=student_list)


@app.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    session.pop('usn', None)
    flash("Logged out successfully!", "success")
    return redirect(url_for('landing'))


# Error handlers
@app.errorhandler(404)
def not_found(e):
    flash("Page not found!", "error")
    return redirect(url_for('landing'))


@app.errorhandler(500)
def server_error(e):
    flash("Internal server error!", "error")
    return redirect(url_for('landing'))


if __name__ == '__main__':
    app.run(debug=True, port=5001)