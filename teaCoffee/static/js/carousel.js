document.addEventListener('DOMContentLoaded', function() {
    const carousel = document.querySelector('.carousel-container')
    const prevBtn = document.querySelector('.prev-btn')
    const nextBtn = document.querySelector('.next-btn')
    
    if (!carousel) return
    
    const firstCard = carousel.querySelector('.product-card')
    if (!firstCard) return;
    
    const cardStyle = getComputedStyle(firstCard)
    const cardWidth = firstCard.offsetWidth
    const gap = parseInt(getComputedStyle(carousel).gap) || 20
    const scrollAmount = cardWidth + gap
    
    if (prevBtn) {
        prevBtn.addEventListener('click', () => {
            carousel.scrollBy({ left: -scrollAmount, behavior: 'smooth' })
        })
    }
    
    if (nextBtn) {
        nextBtn.addEventListener('click', () => {
            carousel.scrollBy({ left: scrollAmount, behavior: 'smooth' })
        })
    }
    
    function updateButtonStates() {
        if (prevBtn) {
            prevBtn.disabled = carousel.scrollLeft <= 10
        }
        if (nextBtn) {
            const maxScroll = carousel.scrollWidth - carousel.clientWidth
            nextBtn.disabled = carousel.scrollLeft >= maxScroll - 10
        }
    }
    
    if (carousel) {
        carousel.addEventListener('scroll', updateButtonStates)
        updateButtonStates()
    }
})