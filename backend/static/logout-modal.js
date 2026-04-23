/**
 * Logout confirmation modal - shows popup on logout click, Logout redirects to /logged-out, Cancel closes
 */
(function() {
    var style = document.createElement('style');
    style.textContent = [
        '#logout-confirm-modal{display:none;position:fixed;top:0;left:0;right:0;bottom:0;background:rgba(0,0,0,0.45);z-index:99999;align-items:center;justify-content:center;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}',
        '#logout-confirm-modal.show{display:flex}',
        '#logout-confirm-modal .modal-box{background:#fff;border-radius:16px;box-shadow:0 8px 32px rgba(0,0,0,0.15);padding:40px 36px;width:90%;max-width:420px;text-align:center}',
        '#logout-confirm-modal .modal-icon{margin:0 auto 24px;width:64px;height:64px;background:#fff5ed;border-radius:50%;display:flex;align-items:center;justify-content:center}',
        '#logout-confirm-modal .modal-icon svg{width:36px;height:36px}',
        '#logout-confirm-modal .modal-message{font-size:17px;font-weight:600;color:#333;line-height:1.5;margin-bottom:32px;text-align:center}',
        '#logout-confirm-modal .modal-actions{display:flex;gap:16px;justify-content:center;flex-wrap:wrap}',
        '#logout-confirm-modal .btn{padding:12px 32px;border-radius:8px;font-size:14px;font-weight:600;cursor:pointer;transition:opacity 0.2s}',
        '#logout-confirm-modal .btn:hover{opacity:0.9}',
        '#logout-confirm-modal .btn-cancel{background:transparent;color:#0A3C9E;border:2px solid #0A3C9E}',
        '#logout-confirm-modal .btn-logout{background:#0A3C9E;color:#fff;border:2px solid #0A3C9E}'
    ].join('');
    document.head.appendChild(style);

    var shieldSvg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" fill="#F2994A"/><path d="M9 12l2 2 4-4" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>';
    var modalHtml = [
        '<div id="logout-confirm-modal" role="dialog" aria-labelledby="logout-modal-message">',
        '  <div class="modal-box">',
        '    <div class="modal-icon">' + shieldSvg + '</div>',
        '    <p id="logout-modal-message" class="modal-message">Are you sure you want to logout?</p>',
        '    <div class="modal-actions">',
        '      <button type="button" class="btn btn-cancel" id="logout-modal-cancel">Cancel</button>',
        '      <button type="button" class="btn btn-logout" id="logout-modal-ok">Logout</button>',
        '    </div>',
        '  </div>',
        '</div>'
    ].join('');

    function showLogoutModal() {
        var m = document.getElementById('logout-confirm-modal');
        if (m) m.classList.add('show');
    }
    function hideLogoutModal() {
        var m = document.getElementById('logout-confirm-modal');
        if (m) m.classList.remove('show');
    }
    function doLogout() {
        try { localStorage.removeItem('customerId'); } catch (e) {}
        try { localStorage.removeItem('userName'); } catch (e) {}
        try { sessionStorage.clear(); } catch (e) {}
        window.location.href = '/retail-app/logoutuser';
    }

    document.addEventListener('DOMContentLoaded', function() {
        var wrap = document.createElement('div');
        wrap.innerHTML = modalHtml;
        document.body.appendChild(wrap.firstElementChild);

        document.getElementById('logout-modal-cancel').addEventListener('click', hideLogoutModal);
        document.getElementById('logout-modal-ok').addEventListener('click', doLogout);
        document.getElementById('logout-confirm-modal').addEventListener('click', function(e) {
            if (e.target.id === 'logout-confirm-modal') hideLogoutModal();
        });

        document.addEventListener('click', function(e) {
            var btn = e.target.closest('[data-logout-trigger]');
            if (btn) { e.preventDefault(); e.stopPropagation(); showLogoutModal(); }
        });
    });
})();