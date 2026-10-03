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
// complaint_form.html. Раніше код звертався до них одразу, без перевірки
// на null і без очікування DOMContentLoaded — якщо елемента не було
// (тобто на будь-якій іншій сторінці сайту), виклик .addEventListener()
// на null кидав помилку й ОБРИВАВ виконання всього файлу в цьому місці.
// Через це весь код нижче — зокрема відстеження кліків по телефону й
// Telegram — ніколи не встигав зареєструватись на жодній сторінці,
// крім цієї. Тепер усе загорнуто в перевірку на існування елемента.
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

// 4. Відстеження кліків по телефону і Telegram у Google Analytics
//
// Без цього GA4 бачить лише сам факт візиту на сайт, але не бачить
// найважливішого сигналу наміру — що людина реально натиснула подзвонити
// чи написати в Telegram. Спрацьовує саме в момент кліку, ще до того,
// як відкриється дзвінок чи Telegram, тому фіксується навіть якщо людина
// потім передумає або дзвінок обірветься.
//
// ВАЖЛИВО: наразі base.html підключає Google Tag Manager, а не прямий
// gtag.js — тому window.gtag, найімовірніше, не визначений, і перевірка
// нижче відсіює ВСІ події. Якщо GA4-відстеження переведено на GTM —
// цей блок потрібно замінити на dataLayer.push({...}) або налаштувати
// тег кліків безпосередньо в самому GTM.
document.addEventListener('DOMContentLoaded', function () {
    if (typeof gtag !== 'function') return; // GA4 ще не завантажився — нічого не трекаємо

    document.querySelectorAll('a[href^="tel:"]').forEach(function (link) {
        link.addEventListener('click', function () {
            gtag('event', 'phone_click', {
                event_category: 'contact',
                event_label: link.getAttribute('href')
            });
        });
    });

    document.querySelectorAll('a[href*="t.me/"]').forEach(function (link) {
        link.addEventListener('click', function () {
            gtag('event', 'telegram_click', {
                event_category: 'contact',
                event_label: link.getAttribute('href')
            });
        });
    });
});

//
// Раніше тут одразу показувався alert "заявка відправлена" — ще до
// того, як сервер хоч якось відповів. Якщо сервер повертав помилку,
// людина все одно бачила "успішно відправлено" і йшла з сайту,
// думаючи, що з нею зв'яжуться. Тепер ми лише показуємо, що дані
// відправляються; реальний результат (успіх або помилка) приходить
// зі сторінки після перезавантаження — див. flash-повідомлення в
// base.html.
document.addEventListener('DOMContentLoaded', function () {
    const form = document.getElementById('contact-form');

    if (form) {
        form.addEventListener('submit', function (e) {
            const submitBtn = form.querySelector('.submit-button');
            if (submitBtn) {
                submitBtn.value = 'Відправлення даних...';
                submitBtn.disabled = true;
                submitBtn.style.cursor = 'wait';
            }
        });
    }
});
