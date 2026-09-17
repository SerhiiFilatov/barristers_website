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
const fileInput = document.getElementById('file-input');
const addFileBtn = document.getElementById('add-file-btn');
const fileList = document.getElementById('file-list');

// Відкриття діалогу вибору файлів
addFileBtn.addEventListener('click', () => {
    fileInput.click();
});

// Обробка вибору файлів
fileInput.addEventListener('change', function () {
    for (let file of this.files) {
        // Перевірка на дублікати за назвою та розміром (опціонально)
        if (!filesBuffer.some(f => f.name === file.name && f.size === file.size)) {
            filesBuffer.push(file);
        }
    }
    updateFileList();
    this.value = ''; // Скидаємо значення, щоб можна було вибрати той самий файл знову
});

function updateFileList() {
    fileList.innerHTML = '';
    const dataTransfer = new DataTransfer();

    filesBuffer.forEach((file, index) => {
        // Створюємо елемент списку
        const li = document.createElement('li');
        li.className = 'file-item'; // Можна додати стилі в CSS
        li.style.display = 'flex';
        li.style.justifyContent = 'space-between';
        li.style.alignItems = 'center';
        li.style.marginBottom = '5px';
        
        li.innerHTML = `
            <span>${file.name}</span>
            <button type="button" class="remove-btn" data-index="${index}" 
                    style="color:red; border:none; background:none; cursor:pointer; font-weight:bold; font-size:1.2rem;">
                ×
            </button>
        `;

        fileList.appendChild(li);
        dataTransfer.items.add(file);
    });

    // Оновлюємо файли в ОРИГІНАЛЬНОМУ інпуті, який бачить Flask
    fileInput.files = dataTransfer.files;

    // Додаємо обробники для кнопок видалення
    document.querySelectorAll('.remove-btn').forEach(btn => {
        btn.onclick = function() {
            const idx = parseInt(this.getAttribute('data-index'));
            filesBuffer.splice(idx, 1);
            updateFileList();
        };
    });
}