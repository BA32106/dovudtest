document.addEventListener('DOMContentLoaded', function() {
    // Кнопка нового партнера
    const newPartnerBtn = document.querySelector('.btn-new-partner');
    if (newPartnerBtn) {
        newPartnerBtn.addEventListener('click', function() {
            // Переход на страницу добавления партнера
            window.location.href = '/add_partner';
        });
    }

    // Кнопка "Редактирование"
    document.querySelectorAll('.btn-edit').forEach(btn => {
        btn.addEventListener('click', function() {
            const partnerId = this.getAttribute('data-partner-id');
            // Переход на страницу редактирования
            window.location.href = `/edit_partner/${partnerId}`;
        });
    });

    // Кнопка "Добавление продажи"
    document.querySelectorAll('.btn-add').forEach(btn => {
        btn.addEventListener('click', function() {
            const partnerId = this.getAttribute('data-partner-id');
            // Переход на страницу добавления продажи
            window.location.href = `/add_sale/${partnerId}`;
        });
    });

    // Кнопка "История реализации"
    document.querySelectorAll('.btn-history').forEach(btn => {
        btn.addEventListener('click', function() {
            const partnerId = this.getAttribute('data-partner-id');
            // Переход на страницу истории реализации
            window.location.href = `/sales_history/${partnerId}`;
        });
    });
});