document.addEventListener('DOMContentLoaded', function() {
    const accordionToggles = document.querySelectorAll('.accordion-toggle')
    
    accordionToggles.forEach(toggle => {
        toggle.addEventListener('click', function() {
            const content = this.nextElementSibling
            const isActive = this.classList.contains('active')
            
            document.querySelectorAll('.accordion-toggle').forEach(item => {
                item.classList.remove('active')
            })
            document.querySelectorAll('.accordion-content').forEach(item => {
                item.classList.remove('active')
            })
            
            if (!isActive) {
                this.classList.add('active')
                content.classList.add('active')
            }
        })
    })
    
    const urlParams = new URLSearchParams(window.location.search)
    const currentCategory = urlParams.get('category')
    
    if (currentCategory === '1') {
        const teaToggle = document.querySelector('.accordion-item:nth-child(3) .accordion-toggle')
        const teaContent = document.querySelector('.accordion-item:nth-child(3) .accordion-content')
        teaToggle.classList.add('active')
        teaContent.classList.add('active')
    } else if (currentCategory === '2') {
        const coffeeToggle = document.querySelector('.accordion-item:nth-child(4) .accordion-toggle')
        const coffeeContent = document.querySelector('.accordion-item:nth-child(4) .accordion-content')
        coffeeToggle.classList.add('active')
        coffeeContent.classList.add('active')
    }
})