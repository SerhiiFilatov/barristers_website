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
let filesBuffer = [];

document.getElementById('add-file-btn').addEventListener('click', () => {
    document.getElementById('file-input').click();
});

document.getElementById('file-input').addEventListener('change', function () {
    for (let file of this.files) {
        filesBuffer.push(file);
    }

    updateFileList();
    this.value = ''; // Чтобы можно было выбрать те же файлы снова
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

// 3. Стан кнопки під час відправки форми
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