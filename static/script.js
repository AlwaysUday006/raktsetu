/* RaktSetu General WebApp Scripts */

// Initialize symbols using Lucide icons
function initIcons() {
    const iconMap = {
        'icon-search': 'search',
        'icon-location': 'map-pin',
        'icon-user': 'user',
        'icon-logout': 'log-out',
        'icon-blood': 'droplet',
        'icon-heart': 'heart',
        'icon-zap': 'zap',
        'icon-history': 'history',
        'icon-users': 'users',
        'icon-mail': 'mail',
        'icon-bell': 'bell'
    };

    document.querySelectorAll('.icon').forEach(el => {
        for (const [cls, iconName] of Object.entries(iconMap)) {
            if (el.classList.contains(cls)) {
                el.setAttribute('data-lucide', iconName);
            }
        }
    });

    if (window.lucide) {
        lucide.createIcons();
    }
}

document.addEventListener('DOMContentLoaded', () => {
    initIcons();

    // Conditional Field Logic for Registration
    const donatedBeforeRadios = document.querySelectorAll('input[name="donated_before"]');
    const prevDonationContainer = document.getElementById('prev-donation-container');
    const lastDonationInput = document.getElementById('last-donation-input');

    if (donatedBeforeRadios.length > 0) {
        donatedBeforeRadios.forEach(radio => {
            radio.addEventListener('change', (e) => {
                if (e.target.value === 'Yes') {
                    if (prevDonationContainer) prevDonationContainer.style.display = 'flex';
                    if (lastDonationInput) lastDonationInput.required = true;
                } else {
                    if (prevDonationContainer) prevDonationContainer.style.display = 'none';
                    if (lastDonationInput) {
                        lastDonationInput.required = false;
                        lastDonationInput.value = '';
                    }
                }
            });
        });
    }
});
