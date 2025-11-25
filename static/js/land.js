// ===== SHOW/HIDE LOGIN POPUP =====
function showLoginPopup() {
  document.getElementById("loginPopup").classList.add("active");
  document.body.classList.add("popup-open");
}

function closeLoginPopup() {
  document.getElementById("loginPopup").classList.remove("active");
  document.body.classList.remove("popup-open");
}

// ===== SHOW/HIDE SIGNUP POPUP =====
function showSignupPopup() {
  document.getElementById("signupPopup").classList.add("active");
  document.body.classList.add("popup-open");
}

function closeSignupPopup() {
  document.getElementById("signupPopup").classList.remove("active");
  document.body.classList.remove("popup-open");
}

// ===== CLOSE POPUP ON OUTSIDE CLICK =====
window.addEventListener("click", (e) => {
  const loginPopup = document.getElementById("loginPopup");
  const signupPopup = document.getElementById("signupPopup");
  if (e.target === loginPopup) closeLoginPopup();
  if (e.target === signupPopup) closeSignupPopup();
});

// ===== FORM VALIDATION =====
function clearErrors(form) {
  form.querySelectorAll(".error-text").forEach(el => el.remove());
  form.querySelectorAll("input, select").forEach(input => input.classList.remove("error"));
}

function showError(input, message) {
  input.classList.add("error");
  const error = document.createElement("div");
  error.className = "error-text";
  error.innerText = message;
  input.parentElement.appendChild(error);
}

// ===== VALIDATE LOGIN FORM =====
function validateLoginForm() {
  const form = document.getElementById("loginForm");
  clearErrors(form);

  const usn = form.querySelector("input[name='usn']");
  const password = form.querySelector("input[name='password']");
  let valid = true;

  if (!usn.value.trim()) { showError(usn, "Please enter your USN."); valid = false; }
  if (!password.value.trim()) { showError(password, "Please enter your password."); valid = false; }

  return valid;
}

// ===== VALIDATE SIGNUP FORM =====
function validateSignupForm() {
  const form = document.getElementById("signupForm");
  clearErrors(form);

  const name = form.querySelector("input[name='name']");
  const usn = form.querySelector("input[name='usn']");
  const mobile = form.querySelector("input[name='mobile']");
  const email = form.querySelector("input[name='email']");
  const gender = form.querySelector("select[name='gender']");
  const password = form.querySelector("input[name='password']");

  let valid = true;

  if (!name.value.trim()) { showError(name, "Please enter your full name."); valid = false; }
  if (!usn.value.trim()) { showError(usn, "Please enter your USN."); valid = false; }
  if (!mobile.value.trim()) { showError(mobile, "Please enter your mobile number."); valid = false; }
  if (!email.value.trim()) { showError(email, "Please enter your email."); valid = false; }
  if (!gender.value) { showError(gender, "Please select your gender."); valid = false; }
  if (!password.value.trim()) { showError(password, "Please enter your password."); valid = false; }

  return valid;
}

// ===== FORM SUBMIT HANDLERS =====
const loginForm = document.getElementById("loginForm");
const signupForm = document.getElementById("signupForm");

if (loginForm) {
  loginForm.addEventListener("submit", (e) => {
    if (!validateLoginForm()) {
      e.preventDefault();
      return;
    }

    // Simulate login success for demo
    e.preventDefault();
    localStorage.setItem("isLoggedIn", "true");
    alert("Login successful!");
    closeLoginPopup();
  });
}

if (signupForm) {
  signupForm.addEventListener("submit", (e) => {
    if (!validateSignupForm()) {
      e.preventDefault();
      return;
    }

    // Simulate signup success
    e.preventDefault();
    localStorage.setItem("isLoggedIn", "true");
    alert("Signup successful!");
    closeSignupPopup();
  });
}

// ===== REMOVE ERROR ON INPUT =====
document.querySelectorAll("#loginForm input, #signupForm input, #signupForm select").forEach(input => {
  input.addEventListener("input", () => {
    input.classList.remove("error");
    const err = input.parentElement.querySelector(".error-text");
    if (err) err.remove();
  });
});

// ===== NAVBAR SCROLL EFFECT WITH DEBOUNCING =====
const navbar = document.querySelector(".navbar");
let scrollTimeout;

function handleScroll() {
    if (window.scrollY > 50) {
        navbar.classList.add("scrolled");
    } else {
        navbar.classList.remove("scrolled");
    }
}

// Debounced scroll handler
function debouncedScroll() {
    clearTimeout(scrollTimeout);
    scrollTimeout = setTimeout(handleScroll, 10); // 10ms delay
}

if (navbar) {
    window.addEventListener("scroll", debouncedScroll);
    // Initial check
    handleScroll();
}

// ===== OPTIMIZED CAROUSEL WITH LAZY LOADING =====
const carousel = document.querySelector(".resume-cards");
const cards = document.querySelectorAll(".resume-card");
const leftArrow = document.querySelector(".arrow-left");
const rightArrow = document.querySelector(".arrow-right");

let currentIndex = 0;
let autoSlideInterval;
let isCarouselInView = false;

function updateCarousel(index) {
    cards.forEach((card, i) => {
        card.classList.remove("left", "right", "active");
        if (i === index) {
            card.classList.add("active");
            // Preload next images when this card becomes active
            preloadAdjacentImages(i);
        }
        else if (i === (index - 1 + cards.length) % cards.length) card.classList.add("left");
        else if (i === (index + 1) % cards.length) card.classList.add("right");
    });
}

// Preload adjacent images for smoother transitions
function preloadAdjacentImages(currentIndex) {
    const prevIndex = (currentIndex - 1 + cards.length) % cards.length;
    const nextIndex = (currentIndex + 1) % cards.length;
    
    [prevIndex, nextIndex].forEach(index => {
        const img = cards[index].querySelector('img');
        if (img && img.dataset.src && !img.classList.contains('loaded')) {
            const tempImg = new Image();
            tempImg.src = img.dataset.src;
            tempImg.onload = () => {
                img.src = img.dataset.src;
                img.classList.add('loaded');
            };
        }
    });
}

// Intersection Observer for carousel auto-play
function initCarouselObserver() {
    const carouselObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            isCarouselInView = entry.isIntersecting;
            if (isCarouselInView) {
                startAutoSlide();
            } else {
                clearInterval(autoSlideInterval);
            }
        });
    }, { threshold: 0.5 });

    if (carousel) {
        carouselObserver.observe(carousel);
    }
}

function startAutoSlide() {
    if (!isCarouselInView) return;
    
    clearInterval(autoSlideInterval);
    autoSlideInterval = setInterval(() => {
        currentIndex = (currentIndex + 1) % cards.length;
        updateCarousel(currentIndex);
    }, 5000);
}

function resetAutoSlide() {
    if (!isCarouselInView) return;
    
    clearInterval(autoSlideInterval);
    startAutoSlide();
}

// Arrow click handlers (keep your existing ones, just add resetAutoSlide)
if (leftArrow && rightArrow) {
    leftArrow.addEventListener("click", () => {
        currentIndex = (currentIndex - 1 + cards.length) % cards.length;
        updateCarousel(currentIndex);
        resetAutoSlide();
    });

    rightArrow.addEventListener("click", () => {
        currentIndex = (currentIndex + 1) % cards.length;
        updateCarousel(currentIndex);
        resetAutoSlide();
    });
}

// Initialize carousel observer
if (cards.length > 0) {
    initCarouselObserver();
    updateCarousel(currentIndex);
}

// ===== FAQ TOGGLE =====
function toggleFAQ(element) {
  const item = element.parentElement;
  const answer = item.querySelector('.faq-answer');
  const toggle = item.querySelector('.faq-toggle');
  const allItems = document.querySelectorAll('.faq-item');

  // Close all other items
  allItems.forEach(otherItem => {
    if (otherItem !== item) {
      otherItem.classList.remove('active');
      otherItem.querySelector('.faq-answer').style.display = 'none';
      otherItem.querySelector('.faq-toggle').textContent = '+';
    }
  });

  // Toggle the clicked item
  if (item.classList.contains('active')) {
    item.classList.remove('active');
    answer.style.display = 'none';
    toggle.textContent = '+';
  } else {
    item.classList.add('active');
    answer.style.display = 'block';
    toggle.textContent = '−'; // Change to minus sign when open
  }
}

// ===== LAZY LOADING FOR CAROUSEL IMAGES =====
function lazyLoadImages() {
    const images = document.querySelectorAll('.resume-card img[loading="lazy"]');
    
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                // Load high-quality image when visible
                if (img.dataset.src) {
                    img.src = img.dataset.src;
                }
                img.classList.add('loaded');
                imageObserver.unobserve(img);
            }
        });
    }, {
        rootMargin: '50px 0px', // Start loading 50px before image enters viewport
        threshold: 0.1
    });

    images.forEach(img => {
        // Set low-quality placeholder first
        const lowQualitySrc = img.src + '?w=50&q=10'; // Low quality version
        img.src = lowQualitySrc;
        img.style.filter = 'blur(5px)';
        img.style.transition = 'filter 0.3s ease';
        
        imageObserver.observe(img);
        
        // Remove blur when high-quality image loads
        img.addEventListener('load', () => {
            img.style.filter = 'none';
        });
    });
}

// Initialize lazy loading when DOM is ready
document.addEventListener('DOMContentLoaded', lazyLoadImages);