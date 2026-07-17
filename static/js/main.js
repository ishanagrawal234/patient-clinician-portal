/**
 * PCP Main JavaScript — Shared utilities.
 * CSRF setup, alert dismissal, mobile menu, dropdown menus.
 */

document.addEventListener('DOMContentLoaded', () => {
    initCSRF();
    initAlertDismissal();
    initMobileMenu();
    initUserMenu();
});


/* -------------------------------------------------------------------
   CSRF Token Setup
   Django requires CSRF tokens on POST requests.
   ------------------------------------------------------------------- */

function initCSRF() {
    const csrfToken = getCookie('csrftoken');
    if (csrfToken) {
        window.CSRF_TOKEN = csrfToken;
    }
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

/**
 * Make a fetch request with CSRF token included.
 * Use this for all POST/PUT/DELETE AJAX calls.
 */
function fetchWithCSRF(url, options = {}) {
    const defaults = {
        headers: {
            'X-CSRFToken': window.CSRF_TOKEN,
            'X-Requested-With': 'XMLHttpRequest',
        },
    };
    // Merge headers
    if (options.headers) {
        defaults.headers = { ...defaults.headers, ...options.headers };
    }
    return fetch(url, { ...defaults, ...options });
}


/* -------------------------------------------------------------------
   Alert Auto-Dismissal
   ------------------------------------------------------------------- */

function initAlertDismissal() {
    // Close button on alerts
    document.querySelectorAll('.alert-close').forEach(btn => {
        btn.addEventListener('click', () => {
            const alert = btn.closest('.alert');
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            setTimeout(() => alert.remove(), 200);
        });
    });

    // Auto-dismiss after 6 seconds
    document.querySelectorAll('[data-auto-dismiss]').forEach(alert => {
        setTimeout(() => {
            if (alert.parentNode) {
                alert.style.opacity = '0';
                alert.style.transform = 'translateY(-10px)';
                setTimeout(() => alert.remove(), 200);
            }
        }, 6000);
    });
}


/* -------------------------------------------------------------------
   Mobile Menu Toggle
   ------------------------------------------------------------------- */

function initMobileMenu() {
    const toggle = document.getElementById('navbar-toggle');
    const menu = document.getElementById('navbar-menu');

    if (!toggle || !menu) return;

    toggle.addEventListener('click', () => {
        const isOpen = toggle.getAttribute('aria-expanded') === 'true';
        toggle.setAttribute('aria-expanded', !isOpen);
        menu.classList.toggle('is-open');

        // Prevent body scroll when menu is open
        document.body.style.overflow = menu.classList.contains('is-open') ? 'hidden' : '';
    });

    // Close menu when clicking a link
    menu.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', () => {
            menu.classList.remove('is-open');
            toggle.setAttribute('aria-expanded', 'false');
            document.body.style.overflow = '';
        });
    });
}


/* -------------------------------------------------------------------
   User Dropdown Menu
   ------------------------------------------------------------------- */

function initUserMenu() {
    const btn = document.getElementById('user-menu-btn');
    const dropdown = document.getElementById('user-dropdown');

    if (!btn || !dropdown) return;

    btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const isOpen = dropdown.classList.contains('is-open');
        dropdown.classList.toggle('is-open');
        btn.setAttribute('aria-expanded', !isOpen);
    });

    // Close on outside click
    document.addEventListener('click', (e) => {
        if (!e.target.closest('#user-menu')) {
            dropdown.classList.remove('is-open');
            btn.setAttribute('aria-expanded', 'false');
        }
    });

    // Close on Escape
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            dropdown.classList.remove('is-open');
            btn.setAttribute('aria-expanded', 'false');
        }
    });
}
