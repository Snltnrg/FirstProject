function loadCartStateForPage() {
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
            data.cartItems.forEach(item => {
                cartManagementControl({
                    nowCountItemsInCart: data.totalItems,
                    currentQuantity: item.quantity
                }, item.variantId)
            })
        }
    })
    .catch(error => {
        console.error('Ошибка загрузки состояния корзины:', error)
    })
}

function cartManagementControl(data, variantId) {

    const cartControls = document.querySelector(`.cart-controls[data-variant-id="${variantId}"]`)
    if (!cartControls) return

    const quantityDisplay = cartControls.querySelector('.quantity-display')
    const startBtn = cartControls.querySelector('#add-to-cart-start')
    const quantityControls = cartControls.querySelector('.quantity-controls')

    if (data.currentQuantity > 0) {
        if (startBtn) startBtn.style.display = 'none'
        if (quantityControls) quantityControls.style.display = 'block'
        if (quantityDisplay) quantityDisplay.textContent = data.currentQuantity
    } else {
        if (startBtn) startBtn.style.display = 'inline'
        if (quantityControls) quantityControls.style.display = 'none'
        if (quantityDisplay) quantityDisplay.textContent = '0'
    }
}

function showMessage(message, type = 'success') {
    const messagesContainer = document.querySelector('.messages')
    if (!messagesContainer) return

    messagesContainer.innerHTML = ''

    const alertClass = type === 'error' ? 'alert-danger' : `alert-${type}`
    const messageInfo =  document.createElement('div')
    messageInfo.className = `alert ${alertClass} alert-dismissible fade show`
    messageInfo.innerHTML = `${message} <button type="button" class="btn-close" data-bs-dismiss="alert"></button>`
    messagesContainer.appendChild(messageInfo)

    setTimeout(() => {
        if (messageInfo.parentNode) {
            messageInfo.remove()
        }
    }, 5000)
}

function sendCartRequest(url, variantId) {
    fetch(url, {
        method: 'POST',
        headers: {
            'X-Requested-With': 'XMLHttpRequest',
            'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            cartManagementControl(data, variantId)
            loadCartState()
            showMessage(data.message, 'success')
        } else {
            showMessage(data.message, 'error')
        }
    })
}

document.addEventListener('DOMContentLoaded', function() {
    loadCartStateForPage()
    document.querySelectorAll('.add-to-cart-btn').forEach(button => {
        button.addEventListener('click', function() {
            const variantId = this.getAttribute('data-variant-id')
            sendCartRequest(`/cart/add/${variantId}/`, variantId)
        })
    })

    document.querySelectorAll('.reduce-from-cart-btn').forEach(button => {
        button.addEventListener('click', function() {
            const variantId = this.getAttribute('data-variant-id')
            sendCartRequest(`/cart/reduce/${variantId}/`, variantId)
        })
    })
})
