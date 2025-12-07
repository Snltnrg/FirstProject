document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('checkout-form')
    
    form.addEventListener('submit', function(e) {
        const shippingSelected = document.querySelector('input[name="shipping_method"]:checked')
        const paymentSelected = document.querySelector('input[name="payment_method"]:checked')
        const addressField = document.getElementById('delivery_address')
        
        if (!shippingSelected || !paymentSelected || !addressField.value.trim()) {
            e.preventDefault()
        }
    })
})

