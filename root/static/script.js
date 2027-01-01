// 1. Ініціалізація маски телефону (IMask)
document.addEventListener('DOMContentLoaded', function () {
    const phoneInput = document.getElementById('mail');
    if (phoneInput && typeof IMask !== 'undefined') {
        IMask(phoneInput, {
            mask: '+{38} (000) 000-00-00',
            lazy: true // Маска з'явиться при натисканні, щоб не псувати дизайн
        });
    }
});

// 2. Логіка роботи з файлами
let filesBuffer = [];

document.addEventListener('DOMContentLoaded', function () {
    const addFileBtn = document.getElementById('add-file-btn');
    const fileInput = document.getElementById('file-input');

    if (!addFileBtn || !fileInput) return;

    addFileBtn.addEventListener('click', () => {
        document.getElementById('file-input').click();
    });

    fileInput.addEventListener('change', function () {
        for (let file of this.files) {
            filesBuffer.push(file);
        }
        updateFileList();
        this.value = '';
    });
});

function updateFileList() {
    const list = document.getElementById('file-list');
    const hiddenInputs = document.getElementById('hidden-inputs');
    list.innerHTML = '';
    hiddenInputs.innerHTML = '';

    const dataTransfer = new DataTransfer();

    filesBuffer.forEach((file, index) => {
        const li = document.createElement('li');
        li.textContent = file.name;

        const removeBtn = document.createElement('button');
        removeBtn.type = 'button';
        removeBtn.textContent = '×';
        removeBtn.style.marginLeft = '10px';
        removeBtn.style.cursor = 'pointer';
        removeBtn.style.color = 'red';
        removeBtn.style.border = 'none';
        removeBtn.style.background = 'transparent';
        removeBtn.style.fontWeight = 'bold';
        removeBtn.style.fontSize = '1.2rem';
        removeBtn.title = document.documentElement.lang === 'ru' ? 'Удалить файл' : 'Видалити файл';

        removeBtn.addEventListener('click', () => {
            filesBuffer.splice(index, 1);
            updateFileList();
        });

        li.appendChild(removeBtn);
        list.appendChild(li);

        dataTransfer.items.add(file);
    });

    const realInput = document.createElement('input');
    realInput.type = 'file';
    realInput.name = 'document';
    realInput.multiple = true;
    realInput.files = dataTransfer.files;
    realInput.style.display = 'none';
    realInput.id = 'file-input';

    hiddenInputs.appendChild(realInput);

    realInput.addEventListener('change', function () {
        for (let file of this.files) {
            filesBuffer.push(file);
        }
        updateFileList();
        this.value = '';
    });
}

// 3. Трекінг контактів у Google Tag Manager (dataLayer)
document.addEventListener('DOMContentLoaded', function () {
    window.dataLayer = window.dataLayer || [];

    document.querySelectorAll('a[href^="tel:"]').forEach(function (link) {
        link.addEventListener('click', function () {
            dataLayer.push({
                'event': 'phone_click',
                'event_category': 'contact',
                'event_label': link.getAttribute('href')
            });
        });
    });

    document.querySelectorAll('a[href*="t.me/"]').forEach(function (link) {
        link.addEventListener('click', function () {
            dataLayer.push({
                'event': 'telegram_click',
                'event_category': 'contact',
                'event_label': link.getAttribute('href')
            });
        });
    });

    document.querySelectorAll('a[href*="wa.me/"]').forEach(function (link) {
        link.addEventListener('click', function () {
            dataLayer.push({
                'event': 'whatsapp_click',
                'event_category': 'contact',
                'event_label': link.getAttribute('href')
            });
        });
    });

    document.querySelectorAll('a[href^="viber:"]').forEach(function (link) {
        link.addEventListener('click', function () {
            dataLayer.push({
                'event': 'viber_click',
                'event_category': 'contact',
                'event_label': link.getAttribute('href')
            });
        });
    });
});

// 4. Відправка форми + подія form_submit у dataLayer
document.addEventListener('DOMContentLoaded', function () {
    const form = document.getElementById('contact-form');

    if (form) {
        form.addEventListener('submit', function () {
            if (!form.checkValidity()) {
                return;
            }

            window.dataLayer = window.dataLayer || [];
            window.dataLayer.push({
                'event': 'form_submit',
                'event_category': 'contact',
                'event_label': window.location.pathname
            });

            const submitBtn = form.querySelector('.submit-button');
            if (submitBtn) {
                submitBtn.value = document.documentElement.lang === 'ru'
                    ? 'Отправка данных...'
                    : 'Відправлення даних...';
                submitBtn.disabled = true;
                submitBtn.style.cursor = 'wait';
            }
        });
    }
});

// 5. Автоприховування flash-повідомлень
document.addEventListener('DOMContentLoaded', function () {
    const flashMessages = document.getElementById('flash-messages');

    if (flashMessages) {
        setTimeout(function () {
            flashMessages.style.transition = 'opacity 0.5s ease-out';
            flashMessages.style.opacity = '0';

            setTimeout(function () {
                flashMessages.remove();
            }, 500);
        }, 2000);
    }
});

// 6. Мобільне меню
function initMenu() {
    const menuBtn = document.getElementById('menu_btn');
    const menu = document.getElementById('menu');
    if (!menuBtn || !menu) return;

    function setMenu(open) {
        menuBtn.classList.toggle('open', open);
        menu.classList.toggle('menu-open', open);
        menuBtn.setAttribute('aria-expanded', String(open));
        document.body.style.overflow = open ? 'hidden' : '';
    }

    menuBtn.addEventListener('click', () => setMenu(!menu.classList.contains('menu-open')));
    menu.querySelectorAll('.menu-item, .menu_cta').forEach(l => l.addEventListener('click', () => setMenu(false)));
    document.addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });
}

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initMenu);
} else {
    initMenu();
}