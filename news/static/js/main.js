// Open and close the mobile menu
var menuButton = document.querySelector('.menu-button');
var mainMenu = document.querySelector('.main-menu');

if (menuButton && mainMenu) {
    menuButton.addEventListener('click', function () {
        var isOpen = mainMenu.classList.toggle('open');
        menuButton.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    });
}

// Turn dark mode on or off
var themeButton = document.querySelector('.theme-button');

if (themeButton) {
    if (localStorage.getItem('buzznaija-theme') === 'dark') {
        document.body.classList.add('dark');
        themeButton.textContent = 'Light';
    }

    themeButton.addEventListener('click', function () {
        var isDark = document.body.classList.toggle('dark');
        localStorage.setItem('buzznaija-theme', isDark ? 'dark' : 'light');
        themeButton.textContent = isDark ? 'Light' : 'Dark';
    });
}
