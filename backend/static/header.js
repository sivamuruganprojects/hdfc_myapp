/**
 * header.js — loads header.html into #hdfc-header-container,
 * then initialises: user info, avatar initials, context-menu dropdown.
 */
(function () {
    'use strict';

    /* ── 1. Inject header HTML ───────────────────────────────────────────── */
    function loadHeader() {
        const container = document.getElementById('hdfc-header-container');
        if (!container) {
            console.error('[header.js] #hdfc-header-container not found');
            return;
        }

        fetch('/static/header.html')
            .then(function (r) { return r.text(); })
            .then(function (html) {
                container.innerHTML = html;
                initHeader();          // run all header logic after HTML is injected
            })
            .catch(function (err) {
                console.error('[header.js] Failed to load header.html', err);
            });
    }

    /* ── 2. Master init — called once header HTML is in the DOM ─────────── */
    function initHeader() {
        updateUserInfo();
        initContextMenuDropdown();
    }

    /* ── 3. Update user name, avatar initials, account number ───────────── */
    function updateUserInfo() {
        const customerId = localStorage.getItem('customerId');
        const userName   = localStorage.getItem('userName');

        // Set whatever we have from localStorage immediately (fast paint)
        if (userName) {
            setUserName(userName);
            setAvatarInitials(userName);
        }

        if (!customerId) return;

        // Fetch fresh data from API
        fetch('/api/dashboard/user/' + customerId)
            .then(function (r) { return r.json(); })
            .then(function (data) {
                if (!data.success || !data.user) return;

                const user     = data.user;
                const accounts = data.accounts || [];

                // Update localStorage so other pages see latest name
                localStorage.setItem('userName', user.name);

                setUserName(user.name);
                setAvatarInitials(user.name);
                setUserNameInDropdown(user.name, user.customer_id);

                if (accounts.length > 0) {
                    // Store first account in window so page scripts can use it
                    window.hdfcPrimaryAccount = accounts[0];
                }
            })
            .catch(function (err) {
                console.error('[header.js] updateUserInfo error', err);
            });
    }

    function setUserName(name) {
        // Top-right small name label  (e.g. "ponmalar k")
        document.querySelectorAll('.bb-ellipsis--line-clamp').forEach(function (el) {
            if (el.textContent.trim().length > 0) {
                el.textContent = name.toLowerCase();
            }
        });
    }

    function setAvatarInitials(name) {
        const parts    = name.trim().split(' ');
        let initials   = '';
        if (parts.length >= 2) {
            initials = parts[0][0] + parts[1][0];
        } else if (parts.length === 1) {
            initials = parts[0].substring(0, 2);
        }
        initials = initials.toUpperCase();

        document.querySelectorAll('[data-role="avatar-initials"]').forEach(function (el) {
            el.textContent = initials;
        });
    }

    function setUserNameInDropdown(name, customerId) {
        // Full name line inside the dropdown panel
        document.querySelectorAll('.text-wrap.account-info-color, .user-name-dropdown').forEach(function (el) {
            el.textContent = name.toUpperCase();
        });
        // Customer ID line if present
        document.querySelectorAll('.bb-subtitle .user-customer-id').forEach(function (el) {
            el.textContent = 'Customer ID: ' + customerId;
        });
    }

    /* ── 4. Avatar / user-context-menu dropdown toggle ──────────────────── */
    function initContextMenuDropdown() {
        const toggle = document.querySelector('[aria-controls="user-context-menu-dropdown"]');
        const menu   = document.getElementById('user-context-menu-dropdown');

        if (!toggle || !menu) {
            console.warn('[header.js] user-context-menu elements not found');
            return;
        }

        // Toggle on avatar click
        toggle.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopPropagation();

            const isOpen = toggle.getAttribute('aria-expanded') === 'true';
            toggle.setAttribute('aria-expanded', String(!isOpen));
            menu.classList.toggle('show', !isOpen);
        });

        // Close on outside click
        document.addEventListener('click', function (e) {
            if (!toggle.contains(e.target) && !menu.contains(e.target)) {
                toggle.setAttribute('aria-expanded', 'false');
                menu.classList.remove('show');
            }
        });

        // Close on Escape
        document.addEventListener('keydown', function (e) {
            if (e.key === 'Escape') {
                toggle.setAttribute('aria-expanded', 'false');
                menu.classList.remove('show');
            }
        });

        console.log('[header.js] context menu dropdown initialised');
    }

    /* ── 5. Bootstrap ────────────────────────────────────────────────────── */
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', loadHeader);
    } else {
        loadHeader();   // DOM already ready (script is deferred / at bottom)
    }

})();
