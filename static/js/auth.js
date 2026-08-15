/**
 * Authentication Form Handlers (Login / Signup)
 */

document.addEventListener('DOMContentLoaded', () => {
    initPasswordToggles();
    initLoginForm();
    initSignupForm();
});

// Toggle password visibility (eye icon)
function initPasswordToggles() {
    const toggleBtns = document.querySelectorAll('.toggle-password');
    toggleBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetId = btn.getAttribute('data-target');
            const input = document.getElementById(targetId);
            const icon = btn.querySelector('i');

            if (input.type === 'password') {
                input.type = 'text';
                icon.className = 'fa-solid fa-eye-slash';
            } else {
                input.type = 'password';
                icon.className = 'fa-solid fa-eye';
            }
        });
    });
}

function showAlert(message, type = 'error') {
    const alertBox = document.getElementById('auth-alert');
    if (!alertBox) return;
    alertBox.className = `auth-alert ${type}`;
    alertBox.textContent = message;
    alertBox.classList.remove('hidden');
}

function hideAlert() {
    const alertBox = document.getElementById('auth-alert');
    if (alertBox) alertBox.classList.add('hidden');
}

// Login Form Handler
function initLoginForm() {
    const loginForm = document.getElementById('login-form');
    if (!loginForm) return;

    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        hideAlert();

        const email = document.getElementById('login-email').value.trim();
        const password = document.getElementById('login-password').value;
        const submitBtn = document.getElementById('login-submit-btn');

        if (!email || !password) {
            showAlert('Please enter both email/username and password.');
            return;
        }

        submitBtn.disabled = true;
        submitBtn.querySelector('span').textContent = 'Signing in...';

        const result = await fetchAPI('/api/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password })
        });

        submitBtn.disabled = false;
        submitBtn.querySelector('span').textContent = 'Sign In';

        if (result.success) {
            showAlert('Logged in successfully! Redirecting...', 'success');
            setTimeout(() => {
                window.location.href = '/chat';
            }, 1000);
        } else {
            showAlert(result.message || 'Login failed.');
        }
    });
}

// Signup Form Handler
function initSignupForm() {
    const signupForm = document.getElementById('signup-form');
    if (!signupForm) return;

    signupForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        hideAlert();

        const username = document.getElementById('signup-username').value.trim();
        const email = document.getElementById('signup-email').value.trim();
        const password = document.getElementById('signup-password').value;
        const confirmPassword = document.getElementById('signup-confirm-password').value;
        const submitBtn = document.getElementById('signup-submit-btn');

        if (password !== confirmPassword) {
            showAlert('Passwords do not match.');
            return;
        }

        submitBtn.disabled = true;
        submitBtn.querySelector('span').textContent = 'Creating account...';

        const result = await fetchAPI('/api/auth/signup', {
            method: 'POST',
            body: JSON.stringify({
                username,
                email,
                password,
                confirm_password: confirmPassword
            })
        });

        submitBtn.disabled = false;
        submitBtn.querySelector('span').textContent = 'Create Account';

        if (result.success) {
            showAlert('Account created successfully! Redirecting to chat...', 'success');
            setTimeout(() => {
                window.location.href = '/chat';
            }, 1000);
        } else {
            showAlert(result.message || 'Registration failed.');
        }
    });
}
