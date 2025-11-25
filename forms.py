from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SelectMultipleField, RadioField, FileField, HiddenField
from wtforms.validators import DataRequired, Email, Optional, Length, Regexp
from flask_wtf.file import FileAllowed

class StudentProfileForm(FlaskForm):

    # SECTION 1: PERSONAL INFORMATION
    fullName = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    usn = StringField('USN', validators=[DataRequired(), Length(min=5, max=20)])
    branch = SelectField('Branch', validators=[DataRequired()], 
                        choices=[('', 'Select Your Branch'), ('AIML', 'Artificial Intelligence & Machine Learning'),
                                ('CSE', 'Computer Science'), ('ECE', 'Electronics & Communication'),
                                ('CSD', 'Computer Science & Design'), ('EEE', 'Electronics & Electrical'),
                                ('ME', 'Mechanical'), ('CE', 'Civil')])
    email = StringField('Email', validators=[DataRequired(), Email()])
    currentYear = SelectField('Current Year', validators=[DataRequired()],
                             choices=[('', 'Select'), ('1st Year', '1st Year'), ('2nd Year', '2nd Year'),
                                     ('3rd Year', '3rd Year'), ('4th Year', '4th Year')])
    currentCgpa = StringField('Current CGPA', validators=[Optional()])
    mobile = StringField('Mobile Number', validators=[DataRequired(), 
                        Regexp(r'^\d{10}$', message="Must be 10 digits")])
    parentContact = StringField('Parent Contact', validators=[DataRequired(),
                               Regexp(r'^\d{10}$', message="Must be 10 digits")])
    address = TextAreaField('Address', validators=[DataRequired()])
    linkedin = StringField('LinkedIn', validators=[DataRequired()])
    Github = StringField('Github', validators=[DataRequired()])
    summary = TextAreaField('Summary', validators=[Optional()])
    photo = FileField('Photo', validators=[Optional(), FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')])
    
    # SECTION 2: EDUCATIONAL QUALIFICATIONS (Arrays)
    edu_level = SelectMultipleField('Education Level', validators=[Optional()])
    edu_year = SelectMultipleField('Year', validators=[Optional()])
    edu_institute = SelectMultipleField('Institution', validators=[Optional()])
    edu_percent = SelectMultipleField('Percentage', validators=[Optional()])
    
    # SECTION 3: TECHNICAL SKILLS (removed as it's section 4 in your form)
    
    # SECTION 4: TECHNICAL SKILLS ASSESSMENT
    prog_lang = SelectMultipleField('Programming Languages', validators=[Optional()])
    prog_lang_other = StringField('Other Programming Language', validators=[Optional()])
    progLevel = SelectField('Programming Level', validators=[Optional()])
    tools = SelectMultipleField('Software Tools', validators=[Optional()])
    tools_other = StringField('Other Tools', validators=[Optional()])
    courses = SelectMultipleField('Online Courses', validators=[Optional()])
    courses_other = StringField('Other Courses', validators=[Optional()])
    
    # SECTION 5: COMMUNICATION & SOFT SKILLS
    languages = SelectMultipleField('Languages Known', validators=[Optional()])
    languages_other = StringField('Other Language', validators=[Optional()])
    speak = RadioField('Speaking', validators=[DataRequired()],
                      choices=[('Excellent', 'Excellent'), ('Good', 'Good'), ('Average', 'Average'),
                              ('Below Average', 'Below Average'), ('Poor', 'Poor')])
    write = RadioField('Writing', validators=[DataRequired()],
                      choices=[('Excellent', 'Excellent'), ('Good', 'Good'), ('Average', 'Average'),
                              ('Below Average', 'Below Average'), ('Poor', 'Poor')])
    read = RadioField('Reading', validators=[DataRequired()],
                     choices=[('Excellent', 'Excellent'), ('Good', 'Good'), ('Average', 'Average'),
                             ('Below Average', 'Below Average'), ('Poor', 'Poor')])
    listen = RadioField('Listening', validators=[DataRequired()],
                       choices=[('Excellent', 'Excellent'), ('Good', 'Good'), ('Average', 'Average'),
                               ('Below Average', 'Below Average'), ('Poor', 'Poor')])
    publicSpeaking = SelectField('Public Speaking', validators=[DataRequired()])
    leadership = SelectMultipleField('Leadership Experience', validators=[Optional()])
    leadership_other = StringField('Other Leadership', validators=[Optional()])
    extracurricular = SelectMultipleField('Extracurricular Activities', validators=[Optional()])
    extracurricular_other = StringField('Other Extracurricular', validators=[Optional()])
    
    # SECTION 6: PROJECTS (Arrays)
    project_title = SelectMultipleField('Project Titles', validators=[Optional()])
    project_desc = SelectMultipleField('Project Descriptions', validators=[Optional()])
    project_tech = SelectMultipleField('Project Technologies', validators=[Optional()])
    
    # SECTION 7: ACHIEVEMENTS (Arrays)
    achievement_title = SelectMultipleField('Achievement Titles', validators=[Optional()])
    achievement_desc = SelectMultipleField('Achievement Descriptions', validators=[Optional()])
    
    # SECTION 8: EXPERIENCE (Arrays)
    exp_title = SelectMultipleField('Job Titles', validators=[Optional()])
    exp_company = SelectMultipleField('Companies', validators=[Optional()])
    exp_duration = SelectMultipleField('Durations', validators=[Optional()])
    exp_desc = SelectMultipleField('Experience Descriptions', validators=[Optional()])
    
    # SECTION 9: CERTIFICATIONS (Arrays)
    cert_name = SelectMultipleField('Certificate Names', validators=[Optional()])
    cert_org = SelectMultipleField('Organizations', validators=[Optional()])
    cert_date = SelectMultipleField('Certification Dates', validators=[Optional()])
    
    # SECTION 10: CAREER ASPIRATIONS & GOALS
    careerGoalClarity = SelectField('Career Goal Clarity', validators=[DataRequired()])
    sectors = SelectMultipleField('Preferred Sectors', validators=[Optional()])
    sectors_other = StringField('Other Sector', validators=[Optional()])
    roles = SelectMultipleField('Preferred Roles', validators=[Optional()])
    roles_other = StringField('Other Role', validators=[Optional()])
    higherStudies = SelectField('Higher Studies Plans', validators=[Optional()])
    entrepreneur = SelectField('Entrepreneurship Interest', validators=[Optional()])
    
    # SECTION 11: FAMILY & BACKGROUND
    familyIncome = SelectField('Family Income', validators=[DataRequired()])
    fatherOccupation = SelectField('Father Occupation', validators=[DataRequired()])
    motherOccupation = SelectField('Mother Occupation', validators=[DataRequired()])
    firstGen = SelectField('First Generation Graduate', validators=[DataRequired()])
    financialSupport = SelectField('Financial Support', validators=[DataRequired()])
    
    # SECTION 12: CURRENT CHALLENGES & SUPPORT NEEDS
    challenges = SelectMultipleField('Major Challenges', validators=[Optional()])
    challenges_other = StringField('Other Challenges', validators=[Optional()])
    learningStyle = SelectField('Learning Style', validators=[DataRequired()])
    availableTime = SelectField('Available Time', validators=[DataRequired()])
    prevTraining = SelectMultipleField('Previous Training', validators=[Optional()])
    prevTraining_other = StringField('Other Training', validators=[Optional()])
    
    # SECTION 13: MOTIVATION & EXPECTATIONS
    motivation = RadioField('Motivation Level', validators=[Optional()],
                           choices=[('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'),
                                   ('6', '6'), ('7', '7'), ('8', '8'), ('9', '9'), ('10', '10')])
    expectations = SelectMultipleField('Expectations', validators=[Optional()])
    expectations_other = StringField('Other Expectations', validators=[Optional()])
    commitmentLevel = SelectField('Commitment Level', validators=[DataRequired()])
    
    # SECTION 14: ADDITIONAL INFORMATION
    competitiveExam = StringField('Competitive Exams', validators=[Optional()])
    specialSkills = TextAreaField('Special Skills', validators=[Optional()])
    healthLimitations = TextAreaField('Health Limitations', validators=[Optional()])
    additionalComments = TextAreaField('Additional Comments', validators=[Optional()])
    
    # SECTION 15: REVIEWS AND FEEDBACK
    collegeRating = HiddenField('College Rating', validators=[Optional()])
    improve_academic = SelectMultipleField('Academic Improvements', validators=[Optional()])
    improve_infra = SelectMultipleField('Infrastructure Improvements', validators=[Optional()])
    improve_studentdev = SelectMultipleField('Student Development Improvements', validators=[Optional()])
    improve_career = SelectMultipleField('Career Improvements', validators=[Optional()])
    improve_admin = SelectMultipleField('Admin Improvements', validators=[Optional()])
    improve_innov = SelectMultipleField('Innovation Improvements', validators=[Optional()])
    recommendations = TextAreaField('Recommendations', validators=[Optional(), Length(max=2000)])
    
    # SECTION 16: DECLARATION
    declaration = SelectMultipleField('Declaration', validators=[DataRequired()])
    
    # Hidden field for action (save vs save_and_logout)
    action = HiddenField('Action', validators=[Optional()])