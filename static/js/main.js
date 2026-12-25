// main.js — Spendly interactive features

document.addEventListener('DOMContentLoaded', () => {
    // ------------------------------------------------------------------ //
    // Password Toggle Logic                                               //
    // ------------------------------------------------------------------ //
    const toggleButtons = document.querySelectorAll('.password-toggle');

    toggleButtons.forEach(button => {
        button.addEventListener('click', () => {
            const targetId = button.getAttribute('data-target');
            const passwordInput = document.getElementById(targetId);

            if (passwordInput.type === 'password') {
                passwordInput.type = 'text';
                button.textContent = 'Hide';
            } else {
                passwordInput.type = 'password';
                button.textContent = 'Show';
            }
        });
    });

    // ------------------------------------------------------------------ //
    // Flash Message Auto-dismiss (Optional but good UX)                  //
    // ------------------------------------------------------------------ //
    const flashes = document.querySelectorAll('.flash');
    flashes.forEach(flash => {
        // Allow clicking to dismiss immediately
        flash.addEventListener('click', () => {
            flash.style.opacity = '0';
            setTimeout(() => flash.remove(), 300);
        });

        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            if (document.body.contains(flash)) {
                flash.style.opacity = '0';
                setTimeout(() => flash.remove(), 300);
            }
        }, 5000);
    });
});
