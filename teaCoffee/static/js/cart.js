// управление состоянием кнопки оформить заказ и вывода цены
function updateTotal() {
    const checkboxes = document.querySelectorAll('.item-checkbox:checked')
    let total = 0
    
    checkboxes.forEach(checkbox => {
        total += parseFloat(checkbox.getAttribute('data-price'))
    })
    
    document.getElementById('selected-count').textContent = checkboxes.length
    document.getElementById('total-amount').textContent = total.toFixed(2) + ' ₽'
    
    document.getElementById('checkout-btn').disabled = checkboxes.length === 0
}

// получение значений состояния чекбоксов выбраны все/ничего не выбрано/выбрано частично
function updateSelectAllState() {
    const selectAll = document.getElementById('selectAll')
    if (!selectAll) return
    
    const checkboxes = document.querySelectorAll('.item-checkbox')
    const checkedCheckboxes = document.querySelectorAll('.item-checkbox:checked')
    
    if (checkedCheckboxes.length === checkboxes.length) {
        selectAll.checked = true
        selectAll.indeterminate = false
    } 
    else if (checkedCheckboxes.length === 0) {
        selectAll.checked = false
        selectAll.indeterminate = false
    }
    else {
        selectAll.checked = false
        selectAll.indeterminate = true
    }
}

// удаление товара со страницы при выполнении удаления позиции и перезапуск при пустой корзине
function removeCartItem(variantId) {
    const cartItem = document.querySelector(`.cart-item[data-variant-id="${variantId}"]`)
    if (cartItem) {
        cartItem.remove()
        updateTotal()
        updateSelectAllState()
        

        if (document.querySelectorAll('.cart-item').length === 0) {
            location.reload()
        }
    }
}

// корректировка ценовых значений в чекбоксах при изменении количества товаров
function updateCheckboxPrices() {
    document.querySelectorAll('.cart-item').forEach(item => {
        const variantId = item.getAttribute('data-variant-id')
        const quantityDisplay = item.querySelector('.quantity-display')
        const checkbox = item.querySelector('.item-checkbox')

        if (quantityDisplay && checkbox) {
            const quantity = parseInt(quantityDisplay.textContent)
            const pricePerItem = parseFloat(checkbox.getAttribute('data-price-per-item'))
            const newTotalPrice = pricePerItem * quantity

            checkbox.setAttribute('data-price', newTotalPrice.toFixed(2))
        }
    })
    updateTotal()
}


// корректировка вывода общей суммы для позиции товара при изменении количества
function updatePriceSection(variantId, quantity) {
    const cartItem = document.querySelector(`.cart-item[data-variant-id="${variantId}"]`)
    if (!cartItem) return
    
    const finalPriceElement = cartItem.querySelector('.sub-total')
    const checkbox = cartItem.querySelector('.item-checkbox')
    
    if (finalPriceElement && checkbox) {
        const pricePerItem = parseFloat(checkbox.getAttribute('data-price-per-item'))
        const newTotalPrice = pricePerItem * quantity
        finalPriceElement.textContent = 'итого: ' + newTotalPrice.toFixed(2) + ' ₽'

        const originalPriceElement = cartItem.querySelector('.old-price-total')
        if (originalPriceElement) {
            const originalPricePerItem = parseFloat(checkbox.getAttribute('data-original-price-per-item'))
            const newOriginalTotal = originalPricePerItem * quantity
            originalPriceElement.textContent = newOriginalTotal.toFixed(2) + ' ₽'
        }
    }
}

// обновление количества в корзине
function updateCartItemQuantity(variantId, quantity) {
    const quantityDisplay = document.querySelector(`.cart-item[data-variant-id="${variantId}"] .quantity-display`)
    if (quantityDisplay) {
        quantityDisplay.textContent = quantity
    }
    
    updatePriceSection(variantId, quantity)
    updateCheckboxPrices()

    if (quantity === 0) {
        removeCartItem(variantId)
    }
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
            updateCartItemQuantity(variantId, data.currentQuantity)
            loadCartState()
            showMessage(data.message, 'success')
        } else {
            showMessage(data.message, 'error')
        }
    })
}

// вывод сообщений при изменениях в корзине
function showMessage(message, type = 'success') {
    const messagesContainer = document.querySelector('.messages')
    if (!messagesContainer) return

    const existingMessages = messagesContainer.querySelectorAll('.alert')
    if (existingMessages.length >= 2) {
        existingMessages[0].remove()
    }

    const alertClass = type === 'error' ? 'alert-danger' : `alert-${type}`
    const messageInfo = document.createElement('div')
    messageInfo.className = `alert ${alertClass} alert-dismissible fade show`
    messageInfo.innerHTML = `${message} <button type="button" class="btn-close" data-bs-dismiss="alert"></button>`
    
    messagesContainer.appendChild(messageInfo)

    setTimeout(() => {
        if (messageInfo.parentNode) {
            messageInfo.remove()
        }
    }, 5000)
}

// прогрузка изначального сценария

document.addEventListener('DOMContentLoaded', function() {
    const selectAllCheckbox = document.getElementById('selectAll')
    if (selectAllCheckbox) {
        selectAllCheckbox.addEventListener('change', function() {
            const checkboxes = document.querySelectorAll('.item-checkbox')
            checkboxes.forEach(checkbox => {
                checkbox.checked = this.checked
            })
            updateTotal()
            this.indeterminate = false
        })
    }

    // Обработчики для чекбоксов товаров
    document.querySelectorAll('.item-checkbox').forEach(checkbox => {
        checkbox.addEventListener('change', function() {
            updateTotal()
            updateSelectAllState()
        })
    })

    // Обработчики для кнопок добавления/уменьшения/удаления
    document.querySelectorAll('.add-to-cart-more-btn').forEach(button => {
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
    
    document.querySelectorAll('.remove-from-cart-btn').forEach(button => {
        button.addEventListener('click', function() {
            const variantId = this.getAttribute('data-variant-id')
            sendCartRequest(`/cart/remove/${variantId}/`, variantId, true)
        })
    })

    const checkoutBtn = document.getElementById('checkout-btn')
    if (checkoutBtn) {
        checkoutBtn.addEventListener('click', function() {
            const selectedCheckboxes = document.querySelectorAll('.item-checkbox:checked')
            if (selectedCheckboxes.length === 0) return
            
            const selectedIds = Array.from(selectedCheckboxes).map(checkbox => 
                checkbox.value
            ).join(',')
            
            window.location.href = `/cart/prepare-order/?items=${selectedIds}`
        })
    }

    if (document.querySelectorAll('.cart-item').length > 0) {
        updateTotal()
        updateSelectAllState()
        initScrollingOrderCard()
    }
})

function initScrollingOrderCard() {
    const orderCard = document.querySelector('.order-container')
    const cartSection = document.querySelector('.cart-items-section')
    if (!orderCard || !cartSection) return

    let startOffset = 48
    let currentOffset = startOffset
    let targetOffset = startOffset

    function updatePosition() {
        const cartRect = cartSection.getBoundingClientRect()
        const orderHeight = orderCard.offsetHeight

        if (cartRect.top < 20) {
            targetOffset = Math.min(
                startOffset + (20 - cartRect.top),
                cartSection.offsetHeight - orderHeight - 20
            )
        } else {
            targetOffset = startOffset
        }

        if (Math.abs(targetOffset - currentOffset) > 0.5) {
            currentOffset += (targetOffset - currentOffset) * 0.3
            orderCard.style.top = currentOffset + 'px'
        }

        requestAnimationFrame(updatePosition)
    }

    window.addEventListener('scroll', updatePosition)
    window.addEventListener('resize', updatePosition)
    
    updatePosition()
}