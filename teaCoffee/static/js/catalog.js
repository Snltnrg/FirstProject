class PaginationKeyboard {
    constructor(navElement) {
        this.nav = navElement
        this.bindEvents()
    }
    
    bindEvents() {
        document.addEventListener('keydown', this.handleKeyPress.bind(this))
    }
    
    handleKeyPress(event) {
        if (this.isTextInput(event.target)) return
        
        switch(event.key) {
            case 'ArrowLeft':
                this.navigateTo('previous')
                break
            case 'ArrowRight':
                this.navigateTo('next')
                break
        }
    }
    
    navigateTo(direction) {
        const currentParams = new URLSearchParams(window.location.search)
        let targetPage
        if (direction === 'previous') {
            targetPage = this.nav.dataset.previous
        } else {
            targetPage = this.nav.dataset.next
        }

        if (targetPage && targetPage !== "" && !isNaN(targetPage)) {
            currentParams.set('page', targetPage)
            window.location.href = `?${currentParams.toString()}`
        }
    }
    
    isTextInput(element) {
        return ['INPUT', 'TEXTAREA', 'SELECT'].includes(element.tagName) || element.isContentEditable}
}

document.addEventListener('DOMContentLoaded', () => {
    const paginationNav = document.querySelector('nav[aria-label="Page navigation"]')
    if (paginationNav) {
        new PaginationKeyboard(paginationNav)
    }
})