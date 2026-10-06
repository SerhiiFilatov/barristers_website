// Крапки-індикатор для мобільної каруселі новин.
// Сам свайп працює повністю на CSS (scroll-snap) — цей скрипт лише
// підсвічує активну крапку відповідно до того, яка картка зараз
// у фокусі. Якщо крапки не потрібні — просто не підключайте цей файл
// і не додавайте .news-carousel-dots у HTML, усе інше працюватиме.
document.addEventListener('DOMContentLoaded', function () {
    const track = document.getElementById('news_block');
    if (!track) return;

    const cells = track.querySelectorAll('.news_cell');
    if (cells.length < 2) return; // немає сенсу в індикаторі для 0-1 картки

    // Створюємо контейнер крапок одразу після каруселі
    const dotsWrap = document.createElement('div');
    dotsWrap.className = 'news-carousel-dots';
    cells.forEach(function (_, i) {
        const dot = document.createElement('span');
        if (i === 0) dot.classList.add('active');
        dotsWrap.appendChild(dot);
    });
    track.insertAdjacentElement('afterend', dotsWrap);

    const dots = dotsWrap.querySelectorAll('span');

    const observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
            if (entry.isIntersecting) {
                const index = Array.from(cells).indexOf(entry.target);
                dots.forEach(function (d) { d.classList.remove('active'); });
                if (dots[index]) dots[index].classList.add('active');
            }
        });
    }, { root: track, threshold: 0.6 });

    cells.forEach(function (cell) { observer.observe(cell); });
});
