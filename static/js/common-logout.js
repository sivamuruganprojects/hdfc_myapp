// ── Logout Modal Handler ────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', function() {
    console.log('Logout modal handler loaded');

    function showLogoutModal(logoutUrl) {
        // Remove any existing modal
        var existing = document.getElementById('_logoutModal');
        if (existing) existing.remove();

        var modal = document.createElement('div');
        modal.id = '_logoutModal';
        modal.innerHTML = `
            <ngb-modal-backdrop style="z-index: 1055;" aria-hidden="true" class="modal-backdrop fade show"></ngb-modal-backdrop>
            <ngb-modal-window tabindex="-1" class="d-block modal safe-deposits-locker-modal fade show">
                <div class="modal-dialog modal-dialog-centered" style="display: block;margin-top:10%;">
                    <div class="modal-content">
                        <div tabindex="0" class="cdk-visually-hidden cdk-focus-trap-anchor" aria-hidden="true"></div>
                        <div cdktrapfocus="" class="modal-content-container" role="alertdialog" aria-modal="true"
                            aria-describedby="bb_element_12">
                            <div data-role="modal-header" class="modal-header bb-heading-2 pb-0">
                                <div class="bb-block bb-block--lg text-center m-auto">
                                    <img bbadobecdn="" src="http://127.0.0.1:3000/svg/shield.jpeg" width="68" height="68" alt="Logout Icon" class="pb-1" loading="lazy" fetchpriority="auto">
                                </div>
                            </div>
                            <bb-modal-body-ui class="bb-text-default" data-role="modal-body">
                                <div class="modal-body" id="bb_element_12" data-role="modal-body">
                                    <p class="text-center bb-heading-2 ng-star-inserted">Are you sure you want to logout?</p>
                                </div>
                            </bb-modal-body-ui>
                            <div data-role="modal-footer" class="modal-footer p-4">
                                <div class="bb-button-bar justify-content-center">
                                    <button class="bb-button-bar__button ms-0 btn btn-primary btn-md" type="button" onclick="window.location.href='${logoutUrl}'">Logout</button>
                                    <button bbbutton="" class="bb-button-bar__button me-sm-3 me-0 btn-secondary btn btn-md" type="button" onclick="document.getElementById('_logoutModal').remove()">Cancel</button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </ngb-modal-window>
        `;
        document.body.appendChild(modal);
        console.log('Logout modal shown');
    }

    document.addEventListener('click', function(e) {
        // Handle logout link in dropdown menu
        var logoutLink = e.target.closest('a[href*="logoutuser"]');
        if (logoutLink) {
            e.preventDefault();
            e.stopPropagation();
            showLogoutModal(logoutLink.getAttribute('href'));
            return;
        }

        // Handle logout icon in top nav bar
        var logoutIcon = e.target.closest('.logout-icon-container');
        if (logoutIcon) {
            e.preventDefault();
            e.stopPropagation();
            showLogoutModal('https://now.hdfc.bank.in/retail-app/logoutuser');
            return;
        }
    }, true);
});