class WeatherWidget {
    constructor(containerId) {
        this.container = document.getElementById(containerId)
        this.lastCity = this.getSavedCity() || 'Москва'
        this.isLoading = false
        this.init()
    }
    
    async init() {
        this.initCityInput()
        await this.loadWeather()
        this.bindEvents()
        setInterval(() => this.loadWeather(), 30 * 60 * 1000)
    }
    
    initCityInput() {
        const input = this.container.querySelector('.city-input')
        input.value = this.lastCity
    }
    
    bindEvents() {
        const input = this.container.querySelector('.city-input')
        const refreshBtn = this.container.querySelector('.refresh-btn')
        
        let debounceTimer
        
        const handleCityChange = () => {
            const currentCity = input.value.trim()
            if (currentCity && currentCity !== this.lastCity) {
                this.lastCity = currentCity
                this.saveAndLoadWeather(currentCity)
            }
        }
        
        input.addEventListener('input', () => {
            clearTimeout(debounceTimer)
            debounceTimer = setTimeout(handleCityChange, 1000)
        })
        
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                clearTimeout(debounceTimer)
                handleCityChange()
            }
        })
        
        input.addEventListener('blur', () => {
            clearTimeout(debounceTimer)
            handleCityChange()
        })
        
        refreshBtn.addEventListener('click', () => this.loadWeather())
    }
    
    async saveAndLoadWeather(cityName) {
        if (this.isLoading) return
        
        this.isLoading = true
        this.saveCity(cityName)
        await this.loadWeather()
        this.isLoading = false
    }
    
    getSavedCity() {
        return localStorage.getItem('weatherCity')
    }
    
    saveCity(city) {
        localStorage.setItem('weatherCity', city)
    }
    
    async loadWeather() {
        if (!this.lastCity) return
        
        try {
            const response = await fetch(`/weather/data/?city=${encodeURIComponent(this.lastCity)}`)
            const data = await response.json()
            
            if (data.success) {
                this.updateWidget(data.data)
            } else {
                this.showError('Город не найден')
            }
        } catch (error) {
            this.showError('Ошибка загрузки')
        }
    }
    
    updateWidget(weatherData) {
        const elements = {
            '.temp-value': Math.round(weatherData.temp),
            '.feelslike': Math.round(weatherData.feelslike),
            '.humidity': weatherData.humidity,
            '.windspeed': weatherData.windspeed,
            '.cloudcover': weatherData.cloudcover
        }
        
        Object.entries(elements).forEach(([selector, value]) => {
            const element = this.container.querySelector(selector)
            if (element) element.textContent = value
        })
        
        const timeEl = this.container.querySelector('.weather-time')
        if (timeEl) {
            timeEl.textContent = new Date().toLocaleTimeString('ru-RU')
        }
    }
    
    showError(message) {
        console.error(message)
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new WeatherWidget('weatherWidget')
})