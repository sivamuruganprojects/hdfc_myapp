/**
 * Dynamic Banking Application JavaScript
 * Adds backend integration to static HTML templates
 */

// Global configuration
const API_BASE = '/api';
let currentUser = null;

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializePage();
});

async function initializePage() {
    const path = window.location.pathname;
    
    // Load user data from session
    loadUserFromSession();
    
    // Route-specific initialization
    if (path.includes('login2') || path.includes('openid-connect')) {
        initializeLogin2();
    } else if (path.includes('dashboard')) {
        await initializeDashboard();
    } else if (path.includes('statement') || path.includes('download-statements')) {
        await initializeAccountStatement();
    } else if (path.includes('accounts')) {
        await initializeAccounts();
    }
}

// User session management
function loadUserFromSession() {
    const userData = sessionStorage.getItem('user_data');
    if (userData) {
        currentUser = JSON.parse(userData);
    }
}

function saveUserToSession(userData) {
    currentUser = userData;
    sessionStorage.setItem('user_data', JSON.stringify(userData));
}

function clearUserSession() {
    currentUser = null;
    sessionStorage.clear();
}

// Login2 page functionality
function initializeLogin2() {
    // Get customer ID from previous step
    const customerId = sessionStorage.getItem('customer_id');
    const usernameField = document.getElementById('username');
    const passwordField = document.getElementById('password');
    
    if (customerId && usernameField) {
        usernameField.value = customerId;
        usernameField.readOnly = true;
        if (passwordField) passwordField.focus();
    }
    
    // Replace login button functionality - find the login button and add click handler
    const loginButton = document.querySelector('.login-button, [name="login"]');
    if (loginButton) {
        // Remove existing href to prevent navigation
        loginButton.removeAttribute('href');
        
        // Add click handler
        loginButton.addEventListener('click', function(e) {
            e.preventDefault();
            handleLogin();
        });
        
        // Handle Enter key on password field
        if (passwordField) {
            passwordField.addEventListener('keypress', function(e) {
                if (e.key === 'Enter') handleLogin();
            });
        }
    }
}

async function handleLogin() {
    const customerId = document.getElementById('username')?.value?.trim();
    const password = document.getElementById('password')?.value?.trim();
    
    if (!customerId || !password) {
        showError('Please enter both Customer ID and Password.');
        return;
    }
    
    const loginBtn = document.querySelector('.login-button');
    const originalText = loginBtn?.textContent || 'Login';
    
    try {
        if (loginBtn) {
            loginBtn.textContent = 'Logging in...';
            loginBtn.disabled = true;
        }
        
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ customer_id: customerId, password: password })
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            saveUserToSession({
                customer_id: data.customer_id,
                name: data.name
            });
            
            // Clear password
            if (document.getElementById('password')) {
                document.getElementById('password').value = '';
            }
            
            // Redirect to dashboard
            window.location.href = '/retail-app/dashboard?refNo=e4c1528a9c7dbec0019c8a26a4477087';
        } else {
            showError(data.detail || 'Login failed. Please check your credentials.');
        }
    } catch (error) {
        console.error('Login error:', error);
        showError('Network error. Please try again.');
    } finally {
        if (loginBtn) {
            loginBtn.textContent = originalText;
            loginBtn.disabled = false;
        }
    }
}

// Dashboard functionality
async function initializeDashboard() {
    if (!currentUser) {
        window.location.href = '/login';
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/dashboard/user/${currentUser.customer_id}`);
        const data = await response.json();
        
        if (data.success) {
            updateDashboardUI(data);
        }
    } catch (error) {
        console.error('Dashboard error:', error);
    }
}

function updateDashboardUI(data) {
    // Update page title
    const title = document.querySelector('title');
    if (title) {
        title.textContent = `Dashboard Hdfc Bank ${data.user.name.toUpperCase()}`;
    }
    
    // Update user name displays
    const userNameElements = document.querySelectorAll('[class*="name"], #user-name-header');
    userNameElements.forEach(el => {
        if (el.textContent.toLowerCase().includes('ponmalar') || el.textContent === 'Loading...') {
            el.textContent = data.user.name.toLowerCase();
        }
    });
    
    // Update welcome message
    const welcomeElements = document.querySelectorAll('[class*="welcome"], #welcome-message');
    welcomeElements.forEach(el => {
        if (el.textContent.includes('Welcome') || el.textContent === 'Welcome') {
            el.textContent = `Welcome, ${data.user.name.toLowerCase()}`;
        }
    });
    
    // Update balance displays
    const balanceElements = document.querySelectorAll('[class*="balance"], #account-balance');
    balanceElements.forEach(el => {
        if (el.textContent.includes('XXXXXXXX') || el.textContent === 'Loading...') {
            el.textContent = `₹${formatCurrency(data.total_balance)}`;
        }
    });
}

// Account Statement — pagination state
const TX_PAGE_SIZE = 10;
const TX_MAX_RECORDS = 20;   // show only the 20 most recent transactions
let txCurrentPage = 1;
let txTotalPages = 1;
let txTotal = 0;

async function initializeAccountStatement() {
    if (!currentUser) {
        window.location.href = '/login';
        return;
    }
    await fetchTransactionPage(1);
    addPDFDownloadHandlers();
}

async function fetchTransactionPage(page) {
    txCurrentPage = page;
    const container = document.querySelector('bb-transaction-list');
    if (!container) return;

    container.innerHTML = buildSkeletonHTML();

    try {
        const url = `${API_BASE}/transactions/customer/${currentUser.customer_id}?page=${page}&page_size=${TX_PAGE_SIZE}&max_records=${TX_MAX_RECORDS}`;
        const response = await fetch(url);
        const data = await response.json();

        if (data.success && data.transactions) {
            txTotal = data.total || 0;
            txTotalPages = data.total_pages || Math.max(1, Math.ceil(txTotal / TX_PAGE_SIZE));
            renderTransactions(container, data.transactions, page);
        } else {
            container.innerHTML = buildEmptyStateHTML();
        }
    } catch (err) {
        console.error('Transaction fetch error:', err);
        container.innerHTML = buildErrorHTML();
    }
}

function renderTransactions(container, transactions, page) {
    if (!transactions.length) {
        container.innerHTML = buildEmptyStateHTML();
        return;
    }

    const rowsHTML = transactions.map(txn => {
        const rawDate = txn.transaction_date ? txn.transaction_date.split('T')[0] : '';
        const dateObj = rawDate ? new Date(rawDate + 'T00:00:00') : null;
        const dateStr = dateObj
            ? dateObj.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' })
            : '—';
        const isDebit = txn.debit_amount > 0;
        const amount = isDebit ? txn.debit_amount : txn.credit_amount;
        const sign = isDebit ? '−' : '+';
        const amtColor = isDebit ? '#d0021b' : '#1a7a3c';
        const arrowSvg = isDebit
            ? `<svg width="10" height="10" viewBox="0 0 10 10" fill="none" style="margin-right:2px"><path d="M5 2v6M2 5l3 3 3-3" stroke="#d0021b" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>`
            : `<svg width="10" height="10" viewBox="0 0 10 10" fill="none" style="margin-right:2px"><path d="M5 8V2M2 5l3-3 3 3" stroke="#1a7a3c" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
        const desc = txn.description || txn.narration || '—';
        const ref = txn.reference_id || '';
        const narration = txn.narration && txn.narration !== desc ? ` · ${txn.narration}` : '';
        return `<div class="hdfc-txn-row">
            <div class="hdfc-txn-date">${dateStr}</div>
            <div class="hdfc-txn-desc">
                <span class="hdfc-txn-title">${desc}${narration}</span>
                ${ref ? `<span class="hdfc-txn-ref">${ref}</span>` : ''}
            </div>
            <div class="hdfc-txn-amount" style="color:${amtColor}">
                ${arrowSvg}${sign}\u20b9${formatCurrency(amount)}
            </div>
        </div>`;
    }).join('');

    const start = (page - 1) * TX_PAGE_SIZE + 1;
    const end = Math.min(page * TX_PAGE_SIZE, txTotal);

    container.innerHTML = `
        <div class="hdfc-txn-list">${rowsHTML}</div>
        ${buildPaginationHTML(page, txTotalPages, start, end, txTotal)}
    `;

    // Set up pagination event listeners
    setupPaginationEventListeners();
}

function buildPaginationHTML(current, total, start, end, txTotal) {
    const isFirst = current === 1;
    const isLast = current === total;
    const totalPages = Math.max(1, Math.ceil(txTotal / TX_PAGE_SIZE));

    // Static HTML structure with required IDs to match the screenshot design
    return `
        <div id="dynamic-pagination" style="margin-top:16px;text-align:center;padding:8px 0;">
            <ul style="display:inline-flex;align-items:center;gap:2px;list-style:none;padding:0;margin:0 0 8px 0;">
                <li id="page-first-item" class="page-item ${isFirst ? 'disabled' : ''}" style="margin:0;padding:0;">
                    <a id="page-first-link" href="#" aria-label="First page" 
                       style="display:inline-flex;align-items:center;justify-content:center;min-width:24px;height:24px;padding:2px 4px;border:none;background:transparent;font-size:12px;font-weight:400;text-decoration:none;cursor:${isFirst ? 'default' : 'pointer'};border-radius:2px;transition:all 0.1s ease;color:${isFirst ? '#e4e4e7' : '#a1a1aa'};"
                       ${isFirst ? 'tabindex="-1"' : ''}>
                        ⟪
                    </a>
                </li>
                <li id="page-prev-item" class="page-item ${isFirst ? 'disabled' : ''}" style="margin:0;padding:0;">
                    <a id="page-prev-link" href="#" aria-label="Previous page"
                       style="display:inline-flex;align-items:center;justify-content:center;min-width:24px;height:24px;padding:2px 4px;border:none;background:transparent;font-size:12px;font-weight:400;text-decoration:none;cursor:${isFirst ? 'default' : 'pointer'};border-radius:2px;transition:all 0.1s ease;color:${isFirst ? '#e4e4e7' : '#a1a1aa'};"
                       ${isFirst ? 'tabindex="-1"' : ''}>
                        ⟨
                    </a>
                </li>
                <li id="page-current-item" class="page-item ${current === 1 ? 'active' : ''}" style="margin:0;padding:0;">
                    <a id="page-current-link" href="#" 
                       style="display:inline-flex;align-items:center;justify-content:center;min-width:24px;height:24px;padding:2px 4px;border:none;background:${current === 1 ? '#3b82f6' : 'transparent'};font-size:12px;font-weight:${current === 1 ? '500' : '400'};text-decoration:none;cursor:pointer;border-radius:2px;transition:all 0.1s ease;color:${current === 1 ? '#ffffff' : '#a1a1aa'};"
                       ${current === 1 ? 'aria-current="page"' : ''}>
                        1
                    </a>
                </li>
                <li id="page-next-number-item" class="page-item ${current === 2 ? 'active' : ''}" style="margin:0;padding:0;${totalPages < 2 ? 'display:none;' : ''}">
                    <a id="page-next-number-link" href="#"
                       style="display:inline-flex;align-items:center;justify-content:center;min-width:24px;height:24px;padding:2px 4px;border:none;background:${current === 2 ? '#3b82f6' : 'transparent'};font-size:12px;font-weight:${current === 2 ? '500' : '400'};text-decoration:none;cursor:pointer;border-radius:2px;transition:all 0.1s ease;color:${current === 2 ? '#ffffff' : '#a1a1aa'};"
                       ${current === 2 ? 'aria-current="page"' : ''}>
                        2
                    </a>
                </li>
                <li id="page-next-item" class="page-item ${isLast ? 'disabled' : ''}" style="margin:0;padding:0;">
                    <a id="page-next-link" href="#" aria-label="Next page"
                       style="display:inline-flex;align-items:center;justify-content:center;min-width:24px;height:24px;padding:2px 4px;border:none;background:transparent;font-size:12px;font-weight:400;text-decoration:none;cursor:${isLast ? 'default' : 'pointer'};border-radius:2px;transition:all 0.1s ease;color:${isLast ? '#e4e4e7' : '#a1a1aa'};"
                       ${isLast ? 'tabindex="-1"' : ''}>
                        ⟩
                    </a>
                </li>
                <li id="page-last-item" class="page-item ${isLast ? 'disabled' : ''}" style="margin:0;padding:0;">
                    <a id="page-last-link" href="#" aria-label="Last page"
                       style="display:inline-flex;align-items:center;justify-content:center;min-width:24px;height:24px;padding:2px 4px;border:none;background:transparent;font-size:12px;font-weight:400;text-decoration:none;cursor:${isLast ? 'default' : 'pointer'};border-radius:2px;transition:all 0.1s ease;color:${isLast ? '#e4e4e7' : '#a1a1aa'};"
                       ${isLast ? 'tabindex="-1"' : ''}>
                        ⟫
                    </a>
                </li>
            </ul>
            <div id="page-summary-text" style="font-size:11px;color:#a1a1aa;text-align:center;font-weight:400;margin-top:2px;">
                Showing ${start} - ${end} of ${txTotal} Transactions
            </div>
        </div>`;
}

// Pagination control functions
function setupPaginationEventListeners() {
    // Hook up pagination button clicks
    var pageOneLink = document.getElementById('page-current-link');
    var firstLink = document.getElementById('page-first-link');
    var prevLink = document.getElementById('page-prev-link');
    var nextLink = document.getElementById('page-next-link');
    var lastLink = document.getElementById('page-last-link');
    var nextNumberLink = document.getElementById('page-next-number-link');

    if (pageOneLink) {
        pageOneLink.addEventListener('click', function (e) {
            e.preventDefault();
            if (txCurrentPage !== 1) {
                loadPage(1);
            }
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    if (firstLink) {
        firstLink.addEventListener('click', function (e) {
            e.preventDefault();
            if (txCurrentPage !== 1) {
                loadPage(1);
            }
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    if (prevLink) {
        prevLink.addEventListener('click', function (e) {
            e.preventDefault();
            if (txCurrentPage > 1) {
                loadPage(txCurrentPage - 1);
            }
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    if (nextLink) {
        nextLink.addEventListener('click', function (e) {
            e.preventDefault();
            if (txCurrentPage < txTotalPages) {
                loadPage(txCurrentPage + 1);
            }
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    if (lastLink) {
        lastLink.addEventListener('click', function (e) {
            e.preventDefault();
            if (txCurrentPage !== txTotalPages) {
                loadPage(txTotalPages);
            }
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    if (nextNumberLink) {
        nextNumberLink.addEventListener('click', function (e) {
            e.preventDefault();
            // second page number should always navigate to page 2
            if (txCurrentPage !== 2) {
                loadPage(2);
            }
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }
}

function loadPage(pageNumber) {
    fetchTransactionPage(pageNumber);
}

function updatePaginationControls() {
    var paginationContainer = document.getElementById('dynamic-pagination');
    var firstItem = document.getElementById('page-first-item');
    var prevItem = document.getElementById('page-prev-item');
    var nextItem = document.getElementById('page-next-item');
    var lastItem = document.getElementById('page-last-item');
    var page1Item = document.getElementById('page-current-item');
    var page2Item = document.getElementById('page-next-number-item');
    var nextNumberItem = document.getElementById('page-next-number-item');
    var summary = document.getElementById('page-summary-text');

    // Hide pagination if no transactions
    if (paginationContainer) {
        if (txTotal === 0) {
            paginationContainer.style.display = 'none';
            return;
        } else {
            paginationContainer.style.display = '';
        }
    }

    if (!firstItem || !prevItem || !nextItem || !lastItem || !page1Item || !summary) {
        return;
    }

    var isFirst = txCurrentPage === 1;
    var isLast = txCurrentPage === txTotalPages;

    firstItem.classList.toggle('disabled', isFirst);
    prevItem.classList.toggle('disabled', isFirst);
    nextItem.classList.toggle('disabled', isLast);
    lastItem.classList.toggle('disabled', isLast);

    // Always show page "1" and "2" pills when there are at least 2 pages
    if (nextNumberItem) {
        if (txTotalPages >= 2) {
            nextNumberItem.style.display = '';
        } else {
            nextNumberItem.style.display = 'none';
        }
    }

    // Toggle active page styling between page 1 and page 2
    if (page1Item) {
        page1Item.classList.toggle('active', txCurrentPage === 1);
        if (txCurrentPage === 1) {
            page1Item.setAttribute('aria-current', 'page');
        } else {
            page1Item.removeAttribute('aria-current');
        }
    }

    if (page2Item) {
        page2Item.classList.toggle('active', txCurrentPage === 2);
        if (txCurrentPage === 2) {
            page2Item.setAttribute('aria-current', 'page');
        } else {
            page2Item.removeAttribute('aria-current');
        }
    }

    var start = txTotal === 0 ? 0 : (txCurrentPage - 1) * TX_PAGE_SIZE + 1;
    var end = Math.min(txTotal, txCurrentPage * TX_PAGE_SIZE);
    summary.textContent = 'Showing ' + start + ' - ' + end + ' of ' + txTotal + ' Transactions';
}

function buildSkeletonHTML() {
    const rows = Array(TX_PAGE_SIZE).fill('').map(() =>
        `<div class="hdfc-txn-row hdfc-txn-skeleton">
            <div class="skel-block" style="width:80px;height:13px"></div>
            <div class="skel-block" style="width:220px;height:13px"></div>
            <div class="skel-block" style="width:70px;height:13px"></div>
        </div>`
    ).join('');
    return `<div class="hdfc-txn-list">${rows}</div>`;
}

function buildEmptyStateHTML() {
    return `<div style="text-align:center;padding:48px 16px;color:#888">
        <div style="font-size:14px">No transactions found</div>
        <div style="font-size:12px;margin-top:4px">Try adjusting your filters or date range</div>
    </div>`;
}

function buildErrorHTML() {
    return `<div style="text-align:center;padding:48px 16px;color:#d0021b">
        <div style="font-size:14px">Failed to load transactions</div>
        <button onclick="fetchTransactionPage(txCurrentPage)" style="margin-top:12px;padding:6px 16px;border:1px solid #d0021b;background:transparent;color:#d0021b;border-radius:4px;cursor:pointer;font-size:13px">Retry</button>
    </div>`;
}

function injectPaginationStyles() {
    if (document.getElementById('hdfc-pagination-styles')) return;
    const style = document.createElement('style');
    style.id = 'hdfc-pagination-styles';
    style.textContent = `
        .hdfc-txn-list { width: 100%; }
        .hdfc-txn-row {
            display: grid;
            grid-template-columns: 110px 1fr auto;
            align-items: center;
            gap: 12px;
            padding: 14px 16px;
            border-bottom: 1px solid #e8e8e8;
            font-size: 13px;
        }
        .hdfc-txn-row:last-child { border-bottom: none; }
        .hdfc-txn-date { color: #555; font-size: 12px; white-space: nowrap; }
        .hdfc-txn-desc { display: flex; flex-direction: column; gap: 2px; }
        .hdfc-txn-title { color: #222; font-size: 13px; line-height: 1.4; }
        .hdfc-txn-ref { color: #888; font-size: 11px; }
        .hdfc-txn-amount {
            font-size: 13px;
            font-weight: 500;
            white-space: nowrap;
            display: flex;
            align-items: center;
            justify-content: flex-end;
        }
        .hdfc-txn-skeleton { display: flex !important; gap: 16px !important; }
        @keyframes hdfc-shimmer {
            0% { background-position: -400px 0; }
            100% { background-position: 400px 0; }
        }
        .skel-block {
            border-radius: 4px;
            background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
            background-size: 800px 100%;
            animation: hdfc-shimmer 1.4s infinite linear;
        }
        .bb-pagination .pagination {
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 4px;
            list-style: none;
            padding: 0;
            margin: 0 0 8px 0;
        }
        .bb-pagination .page-link {
            display: flex;
            align-items: center;
            justify-content: center;
            min-width: 32px;
            height: 32px;
            padding: 0 4px;
            border: none;
            background: transparent;
            color: #1a56db;
            font-size: 14px;
            border-radius: 50%;
            cursor: pointer;
            text-decoration: none;
            transition: background 0.15s;
        }
        .bb-pagination .page-link .material-icons { font-size: 18px; line-height: 1; }
        .bb-pagination .page-link:hover { background: #eef2ff; }
        .bb-pagination .page-item.active .page-link {
            background: #1a56db;
            color: #fff;
            font-weight: 600;
            border-radius: 50%;
        }
        .bb-pagination .page-item.disabled .page-link {
            color: #bbb;
            cursor: not-allowed;
            pointer-events: none;
        }
        .bb-text-default.bb-support {
            font-size: 12px;
            color: #555;
            margin-top: 4px;
        }
    `;
    document.head.appendChild(style);
}

// Accounts functionality
async function initializeAccounts() {
    if (!currentUser) {
        window.location.href = '/login';
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/accounts?customer_id=${currentUser.customer_id}`);
        const data = await response.json();
        
        if (data.accounts) {
            updateAccountsList(data.accounts);
        }
    } catch (error) {
        console.error('Accounts error:', error);
    }
}

function updateAccountsList(accounts) {
    // Update account displays with real data
    accounts.forEach((account, index) => {
        const accountElements = document.querySelectorAll(`[class*="account-${index}"], [data-account="${index}"]`);
        accountElements.forEach(el => {
            if (el.textContent.includes('XXXXXXXX')) {
                el.textContent = `₹${formatCurrency(account.available_balance)}`;
            }
        });
    });
}

// PDF Download functionality
function addPDFDownloadHandlers() {
    const pdfButtons = document.querySelectorAll('button[class*="pdf"], .pdf-Button, [class*="download"]');
    
    pdfButtons.forEach(button => {
        button.addEventListener('click', async function(e) {
            e.preventDefault();
            await downloadStatementPDF();
        });
    });
}

async function downloadStatementPDF() {
    if (!currentUser) return;
    
    try {
        const endDate = new Date().toISOString().split('T')[0];
        const startDate = new Date(Date.now() - 365 * 24 * 60 * 60 * 1000).toISOString().split('T')[0];
        
        const response = await fetch(`${API_BASE}/transactions/download-statement-pdf?customer_id=${currentUser.customer_id}&start_date=${startDate}&end_date=${endDate}`);
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `HDFC_Statement_${currentUser.customer_id}_${startDate}_to_${endDate}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
        }
    } catch (error) {
        console.error('PDF download error:', error);
        alert('Failed to download statement. Please try again.');
    }
}

// Utility functions
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    }).format(amount);
}

function showError(message) {
    // Remove existing errors
    const existingError = document.querySelector('.dynamic-error-message');
    if (existingError) existingError.remove();
    
    // Create error element
    const errorDiv = document.createElement('div');
    errorDiv.className = 'dynamic-error-message alert alert-danger mt-3';
    errorDiv.style.cssText = 'background-color: #f8d7da; border: 1px solid #f5c6cb; color: #721c24; padding: 12px; border-radius: 4px; margin: 15px 0;';
    errorDiv.textContent = message;
    
    // Insert before login button or at top of form
    const form = document.querySelector('form, .login-button').parentNode;
    if (form) {
        form.insertBefore(errorDiv, form.firstChild);
    }
    
    // Auto-hide after 5 seconds
    setTimeout(() => errorDiv.remove(), 5000);
}

// Logout functionality
function logout() {
    clearUserSession();
    window.location.href = '/logout';
}

// Add logout handlers
document.addEventListener('click', function(e) {
    if (e.target.matches('[href*="logout"], [onclick*="logout"]')) {
        e.preventDefault();
        logout();
    }
});