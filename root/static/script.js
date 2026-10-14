// 1. Ініціалізація маски телефону (IMask)
document.addEventListener('DOMContentLoaded', function () {
    const phoneInput = document.getElementById('mail');
    if (phoneInput) {
        IMask(phoneInput, {
            mask: '+{38} (000) 000-00-00',
            lazy: true // Маска з'явиться при натисканні, щоб не псувати дизайн
        });
    }
});

// 2. Логіка роботи з файлами
//
// Ці елементи (#add-file-btn, #file-input) існують лише на сторінці
// complaint_form.html. Код загорнуто в DOMContentLoaded і перевірку на
// існування елементів — якщо їх немає на сторінці, блок просто тихо
// пропускається, не обриваючи виконання решти файлу.
let filesBuffer = [];

document.addEventListener('DOMContentLoaded', function () {
    const addFileBtn = document.getElementById('add-file-btn');
    const fileInput = document.getElementById('file-input');

    if (!addFileBtn || !fileInput) return; // цієї форми немає на цій сторінці — і це нормально

    addFileBtn.addEventListener('click', () => {
        document.getElementById('file-input').click();
    });

    fileInput.addEventListener('change', function () {
        for (let file of this.files) {
            filesBuffer.push(file);
        }
        updateFileList();
        this.value = ''; // Чтобы можно было выбрать те же файлы снова
    });
});

function updateFileList() {
    const list = document.getElementById('file-list');
    const hiddenInputs = document.getElementById('hidden-inputs');
    list.innerHTML = '';
    hiddenInputs.innerHTML = '';

    const dataTransfer = new DataTransfer();

    filesBuffer.forEach((file, index) => {
        // Создаем элемент списка с именем файла
        const li = document.createElement('li');
        li.textContent = file.name;

        // Создаем кнопку удаления
        const removeBtn = document.createElement('button');
        removeBtn.type = 'button';
        removeBtn.textContent = '×'; // крестик
        removeBtn.style.marginLeft = '10px';
        removeBtn.style.cursor = 'pointer';
        removeBtn.style.color = 'red';
        removeBtn.style.border = 'none';
        removeBtn.style.background = 'transparent';
        removeBtn.style.fontWeight = 'bold';
        removeBtn.style.fontSize = '1.2rem';
        removeBtn.title = 'Видалити файл';

        // Обработчик удаления файла из filesBuffer
        removeBtn.addEventListener('click', () => {
            filesBuffer.splice(index, 1); // удалить файл по индексу
            updateFileList();
        });

        li.appendChild(removeBtn);
        list.appendChild(li);

        dataTransfer.items.add(file);
    });

    // Создаем новый input[type=file] с обновленным списком файлов
    const realInput = document.createElement('input');
    realInput.type = 'file';
    realInput.name = 'document';
    realInput.multiple = true;
    realInput.files = dataTransfer.files;
    realInput.style.display = 'none';
    realInput.id = 'file-input';

    hiddenInputs.appendChild(realInput);

    // Обновляем слушатель на новый input
    realInput.addEventListener('change', function () {
        for (let file of this.files) {
            filesBuffer.push(file);
        }
        updateFileList();
        this.value = '';
    });
}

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


    document.querySelectorAll('a[href*="instagram.com/"]').forEach(function (link) {
        link.addEventListener('click', function () {
            dataLayer.push({
                'event': 'instagram_click',
                'event_category': 'contact',
                'event_label': link.getAttribute('href')
            });
        });
    });
});

document.addEventListener('DOMContentLoaded', function () {
    const form = document.getElementById('contact-form');

    if (form) {
        form.addEventListener('submit', function (e) {
    // Якщо форма не пройшла валідацію HTML5 (наприклад, немає галочки),
    // зупиняємо виконання скрипта і дозволяємо браузеру показати помилку
            if (!form.checkValidity()) {
                return;
            }

            const submitBtn = form.querySelector('.submit-button');
            if (submitBtn) {
                submitBtn.value = 'Відправлення даних...';
                submitBtn.disabled = true;
                submitBtn.style.cursor = 'wait';
            }
        });
    }
});
document.addEventListener('DOMContentLoaded', function () {
    const flashMessages = document.getElementById('flash-messages');

    // Проверяем, есть ли на странице блок с уведомлениями
    if (flashMessages) {
        // Запускаем таймер на 2000 миллисекунд (2 секунды)
        setTimeout(function () {
            // Добавляем плавность исчезновения
            flashMessages.style.transition = 'opacity 0.5s ease-out';
            flashMessages.style.opacity = '0';

            // Ждем еще 500мс, пока пройдет анимация, и полностью удаляем блок,
            // чтобы он не перекрывал клики по элементам под ним
            setTimeout(function () {
                flashMessages.remove();
            }, 500);
        }, 2000);
    }
});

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