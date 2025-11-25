document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("studentForm");
    const sections = document.querySelectorAll(".form-section");
    const nextBtn = document.getElementById("nextBtn");
    const prevBtn = document.getElementById("prevBtn");
    const submitBtn = document.getElementById("submitBtn");
    const tabs = document.querySelectorAll(".tab");

    let currentSection = 0;

    // ---------- Show Section ----------
    function showSection(index) {
        sections.forEach((section, i) => {
            section.classList.toggle("active", i === index);
        });
        tabs.forEach((tab, i) => {
            tab.classList.toggle("active", i === index);
        });

        prevBtn.style.display = index === 0 ? "none" : "inline-block";
        nextBtn.style.display = index === sections.length - 1 ? "none" : "inline-block";
        submitBtn.style.display = index === sections.length - 1 ? "inline-block" : "none";

        const formContainer = document.querySelector('#student-info .form-container .container');
        if (formContainer) {
            formContainer.scrollTop = 0;
        }
        
        // ALSO scroll to top of the main container for mobile
        const mainContainer = document.querySelector('.form-container .container');
        if (mainContainer) {
            mainContainer.scrollTop = 0;
        }
    }

    // ---------- Validate all sections ----------
    function validateAllSections() {
        let allValid = true;
        sections.forEach(section => {
            const requiredFields = section.querySelectorAll("[required]");
            requiredFields.forEach(field => {
                if (!field.checkValidity()) allValid = false;
            });
        });
        return allValid;
    }

    // ---------- Sidebar tab click ----------
    tabs.forEach((tab, i) => {
        tab.addEventListener("click", () => {
            currentSection = i;
            showSection(currentSection);
        });
    });

    // ---------- Next / Previous ----------
    nextBtn.addEventListener("click", () => {
        if (currentSection < sections.length - 1) {
            currentSection++;
            showSection(currentSection);
        }
    });

    prevBtn.addEventListener("click", () => {
        if (currentSection > 0) {
            currentSection--;
            showSection(currentSection);
        }
    });

    // ---------- Form submission ----------
    form.addEventListener("submit", e => {
        if (!validateAllSections()) {
            e.preventDefault();
            alert("Please fill in all required fields before submitting.");
        } else {
            alert("Form submitted successfully!");
        }
    });


    // ---------- Repeater Functions ----------
    window.addProject = function () {
        const container = document.getElementById("projects-repeater");
        const count = container.querySelectorAll(".entry").length + 1;

        const newEntry = document.createElement("div");
        newEntry.classList.add("entry");
        newEntry.innerHTML = `
      <label for="project_title_${count}">${count}. Project Title*</label>
      <input id="project_title_${count}" name="project_title[]" type="text" required placeholder="Enter project title">

      <label for="project_desc_${count}">Description*</label>
      <textarea id="project_desc_${count}" name="project_desc[]" rows="3" required placeholder="Briefly describe your project"></textarea>

      <label for="project_tech_${count}">Technologies Used*</label>
      <input id="project_tech_${count}" name="project_tech[]" type="text" required placeholder="e.g., HTML, CSS, JavaScript">
    `;
        container.appendChild(newEntry);
    };


    window.addEducation = function () {
        const container = document.getElementById("education-repeater");
        const count = container.querySelectorAll(".entry").length + 1;

        const newEntry = document.createElement("div");
        newEntry.classList.add("entry");
        newEntry.innerHTML = `
    <hr style="margin:16px 0;">
    <label for="edu_level_${count}">${count}. Education Level*</label>
    <select id="edu_level_${count}" name="edu_level[]" required>
      <option value="">Select Level</option>
      <option value="SSLC / 10th">SSLC / 10th</option>
      <option value="PUC / 12th">PUC / 12th</option>
      <option value="Diploma">Diploma</option>
      <option value="Undergraduate">Undergraduate</option>
      <option value="Postgraduate">Postgraduate</option>
      <option value="Other">Other</option>
    </select>

    <label for="edu_year_${count}">Year of Completion*</label>
    <input id="edu_year_${count}" name="edu_year[]" type="text" required placeholder="e.g., 2022">

    <label for="edu_institute_${count}">Institution Name*</label>
    <input id="edu_institute_${count}" name="edu_institute[]" type="text" required placeholder="Enter institution name">

    <label for="edu_percent_${count}">Percentage / CGPA*</label>
    <input id="edu_percent_${count}" name="edu_percent[]" type="text" required placeholder="e.g., 88% or 9.2 CGPA">
  `;

        container.appendChild(newEntry);
    };


    window.addAchievement = function () {
        const container = document.getElementById("achievements-repeater");
        const count = container.querySelectorAll(".entry").length + 1;

        const newEntry = document.createElement("div");
        newEntry.classList.add("entry");
        newEntry.innerHTML = `
      <label for="achievement_title_${count}">${count}. Achievement Title*</label>
      <input id="achievement_title_${count}" name="achievement_title[]" type="text" required placeholder="Enter achievement title">

      <label for="achievement_desc_${count}">Description*</label>
      <textarea id="achievement_desc_${count}" name="achievement_desc[]" rows="3" required placeholder="Briefly describe your achievement"></textarea>
    `;
        container.appendChild(newEntry);
    };

    window.addExperience = function () {
        const container = document.getElementById("experience-repeater");
        const count = container.querySelectorAll(".entry").length + 1;

        const newEntry = document.createElement("div");
        newEntry.classList.add("entry");
        newEntry.innerHTML = `
      <label for="exp_title_${count}">${count}. Job Title*</label>
      <input id="exp_title_${count}" name="exp_title[]" type="text" required placeholder="Enter job title or position">

      <label for="exp_company_${count}">Company / Organization*</label>
      <input id="exp_company_${count}" name="exp_company[]" type="text" required placeholder="Enter company or organization">

      <label for="exp_duration_${count}">Duration*</label>
      <input id="exp_duration_${count}" name="exp_duration[]" type="text" required placeholder="e.g., Jan 2024 – Apr 2024">

      <label for="exp_desc_${count}">Description / Responsibilities*</label>
      <textarea id="exp_desc_${count}" name="exp_desc[]" rows="3" required placeholder="Describe role, responsibilities, and key achievements"></textarea>
    `;
        container.appendChild(newEntry);
    };

    window.addCertification = function () {
        const container = document.getElementById("certifications-repeater");
        const count = container.querySelectorAll(".entry").length + 1;

        const newEntry = document.createElement("div");
        newEntry.classList.add("entry");
        newEntry.innerHTML = `
      <label for="cert_name_${count}">${count}. Certificate Name*</label>
      <input id="cert_name_${count}" name="cert_name[]" type="text" required placeholder="Enter certificate name">

      <label for="cert_org_${count}">Issuing Organization*</label>
      <input id="cert_org_${count}" name="cert_org[]" type="text" required placeholder="Enter organization name">

      <label for="cert_date_${count}">Date of Certification*</label>
      <input id="cert_date_${count}" name="cert_date[]" type="date" required>
    `;
        container.appendChild(newEntry);
    };

    // ---------- Initialize ----------
    showSection(currentSection);
});


// Rating functionality for Reviews & Feedback section
document.addEventListener('DOMContentLoaded', function() {
    const ratingButtons = document.querySelectorAll('.rating-buttons button');
    const collegeRatingInput = document.getElementById('collegeRating');
    
    ratingButtons.forEach(button => {
        button.addEventListener('click', function() {
            const ratingValue = this.getAttribute('data-rating');
            
            // Update hidden input value
            collegeRatingInput.value = ratingValue;
            
            // Remove active class from all buttons
            ratingButtons.forEach(btn => {
                btn.classList.remove('active');
            });
            
            // Add active class to clicked button
            this.classList.add('active');
            
            console.log('Rating selected:', ratingValue); // For debugging
        });
    });
    
    // Optional: Pre-select rating if already saved
    if (collegeRatingInput.value) {
        const selectedButton = document.querySelector(`.rating-buttons button[data-rating="${collegeRatingInput.value}"]`);
        if (selectedButton) {
            selectedButton.classList.add('active');
        }
    }
});

window.addAcademicImprovement = function () {
    const container = document.getElementById("academic-improvements-repeater");
    const newEntry = document.createElement("div");
    newEntry.classList.add("entry");
    newEntry.innerHTML = `<input name="improve_academic[]" type="text" required>`;
    container.appendChild(newEntry);
};

window.addInfraImprovement = function () {
    const container = document.getElementById("infra-improvements-repeater");
    const newEntry = document.createElement("div");
    newEntry.classList.add("entry");
    newEntry.innerHTML = `<input name="improve_infra[]" type="text" required>`;
    container.appendChild(newEntry);
};

window.addStudentDevImprovement = function () {
    const container = document.getElementById("studentdev-improvements-repeater");
    const newEntry = document.createElement("div");
    newEntry.classList.add("entry");
    newEntry.innerHTML = `<input name="improve_studentdev[]" type="text" required>`;
    container.appendChild(newEntry);
};

window.addCareerImprovement = function () {
    const container = document.getElementById("career-improvements-repeater");
    const newEntry = document.createElement("div");
    newEntry.classList.add("entry");
    newEntry.innerHTML = `<input name="improve_career[]" type="text" required>`;
    container.appendChild(newEntry);
};

window.addAdminImprovement = function () {
    const container = document.getElementById("admin-improvements-repeater");
    const newEntry = document.createElement("div");
    newEntry.classList.add("entry");
    newEntry.innerHTML = `<input name="improve_admin[]" type="text" required>`;
    container.appendChild(newEntry);
};

window.addInnovationImprovement = function () {
    const container = document.getElementById("innovation-improvements-repeater");
    const newEntry = document.createElement("div");
    newEntry.classList.add("entry");
    newEntry.innerHTML = `<input name="improve_innov[]" type="text" required>`;
    container.appendChild(newEntry);
};

window.addDeclaration = function () {
    const container = document.getElementById("declaration-repeater");
    const newEntry = document.createElement("div");
    newEntry.classList.add("entry");
    newEntry.innerHTML = `<input name="declaration[]" type="text" required>`;
    container.appendChild(newEntry);
};
