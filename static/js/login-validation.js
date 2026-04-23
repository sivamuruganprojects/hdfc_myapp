// Minimal login validation without breaking design
document.addEventListener('DOMContentLoaded', function() {
    // Find the login button (it's an anchor tag with href="dashboard1.html")
    const loginButton = document.querySelector('a[href="dashboard1.html"]');
    
    if (loginButton) {
        loginButton.addEventListener('click', function(e) {
            e.preventDefault(); // Prevent default navigation
            
            // Get form values
            const username = document.getElementById('username').value.trim();
            const password = document.getElementById('password').value.trim();
            
            // Basic validation
            if (!username) {
                showError('Please enter your Customer ID/User ID');
                return;
            }
            
            if (!password) {
                showError('Please enter your password');
                return;
            }
            
            // Show loading state
            showLoading(true);
            
            // Call backend API
            validateLogin(username, password);
        });
    }
});

function validateLogin(username, password) {
    fetch('/api/auth/login', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            customer_id: username,
            password: password
        })
    })
    .then(response => response.json())
    .then(data => {
        showLoading(false);
        
        if (data.success) {
            // Store user info in sessionStorage for dashboard
            sessionStorage.setItem('user_info', JSON.stringify({
                customer_id: data.customer_id,
                name: data.name
            }));
            
            // Navigate to dashboard
            window.location.href = '/dashboard';
        } else {
            showError(data.detail || 'Login failed. Please check your credentials.');
        }
    })
    .catch(error => {
        showLoading(false);
        console.error('Login error:', error);
        showError('Login failed. Please try again.');
    });
}

function showError(message) {
    // Find existing error container or create one
    let errorContainer = document.getElementById('login-errors');
    
    if (!errorContainer) {
        // Create error container if it doesn't exist
        errorContainer = document.createElement('div');
        errorContainer.id = 'login-errors';
        errorContainer.className = 'alert alert-danger mb-3';
        errorContainer.style.display = 'none';
        
        // Insert before the form
        const form = document.getElementById('kc-form-login');
        if (form) {
            form.parentNode.insertBefore(errorContainer, form);
        }
    }
    
    errorContainer.innerHTML = `
        <div class="alert-body">
            <div class="error-img"></div>
            <div class="alert-content-section ms-2">
                <div class="alert-heading">Login Failed</div>
                <div class="alert-description">${message}</div>
            </div>
        </div>
    `;
    errorContainer.style.display = 'block';
    errorContainer.classList.remove('d-none');
    
    // Hide error after 5 seconds
    setTimeout(() => {
        errorContainer.style.display = 'none';
        errorContainer.classList.add('d-none');
    }, 5000);
}

function showLoading(show) {
    const loginButton = document.querySelector('a[href="dashboard1.html"]');
    
    if (loginButton) {
        if (show) {
            loginButton.style.opacity = '0.6';
            loginButton.style.pointerEvents = 'none';
            loginButton.textContent = 'Logging in...';
        } else {
            loginButton.style.opacity = '1';
            loginButton.style.pointerEvents = 'auto';
            loginButton.textContent = 'Login';
        }
    }
}