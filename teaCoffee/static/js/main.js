function loadCartState() {

    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]')
    if (!csrfToken) {
        return
    }

    fetch('/cart/state/', {
        method: 'GET',
        headers: {
            'X-Requested-With': 'XMLHttpRequest',
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            const cartBadge = document.querySelector('#cart-badge')
            if (cartBadge) {
                cartBadge.textContent = data.totalItems
                cartBadge.style.display = data.totalItems > 0 ? 'inline' : 'none'
            }
        }
    })
    .catch(error => {
        console.error('Ошибка загрузки корзины:', error)
    })
}
loadCartState()

document.addEventListener('DOMContentLoaded', function() {
    const greetingElement = document.getElementById('greetingElement')
    if (!greetingElement) {
        return
    }
    const hour = new Date().getHours()
    let timeOfDay

    if (hour >= 5 && hour < 12) {
        timeOfDay = 'Доброе утро'
    } else if (hour >= 12 && hour < 18) {
        timeOfDay = 'Добрый день'
    } else if (hour >= 18 && hour < 23) {
        timeOfDay = 'Добрый вечер'
    } else {
        timeOfDay = 'Доброй ночи'
    }

    const oldText = greetingElement.textContent
    const newText = oldText.replace('Привет,', timeOfDay + ',')
    greetingElement.textContent = newText
})