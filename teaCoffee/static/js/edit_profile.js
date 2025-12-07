document.addEventListener('DOMContentLoaded', function() {
    // получаем поле номера генерируемого вью
    const phoneInput = document.getElementById('phone-input')
    
    if (!phoneInput) return

    // удаление всех символов не являющихся цифрами
    function getDigits(value) {
        return value ? value.replace(/\D/g, '') : ''
    }

    // Рисование маски для номера
    function formatPhone(digits) {
        if (!digits || digits === '') return '' // обработка пустого случая
        
        if (!digits.startsWith('7')) {
            digits = '7' + digits
        }
        
        digits = digits.substring(0, 11) // ограничение на 11 символов
        
        let result = '+7'
        if (digits.length > 1) result += ' (' + digits.substring(1, 4)
        if (digits.length > 4) result += ') ' + digits.substring(4, 7)
        if (digits.length > 7) result += '-' + digits.substring(7, 9)
        if (digits.length > 9) result += '-' + digits.substring(9, 11)
        
        return result
    }

    // обработка выделенного текста и удаление при вводе
    function handleSelection(value, cursorPosition, selectionEnd) {
        if (!value || cursorPosition === undefined || selectionEnd === undefined) {
            return getDigits(value || '')
        }
        
        let digits = getDigits(value)
        if (selectionEnd > cursorPosition) {
            const selectedText = value.substring(cursorPosition, selectionEnd) //выделенный текст
            const selectedDigits = getDigits(selectedText) // выделенные цифры
            const selectedDigitIndex = getDigits(value.substring(0, cursorPosition)).length //стартовая позиция выделения
            digits = digits.substring(0, selectedDigitIndex) + digits.substring(selectedDigitIndex + selectedDigits.length) //удаление цифр из массива
        }
        return digits
    }
    // движение курсора (digits нужен хотя говорит что нет)
    function calculateNewPosition(cursorPosition, valueBefore, result, digits) {
        if (cursorPosition === undefined || !valueBefore || !result) {
            return 0
        }
        
        let newPosition = cursorPosition // позиция курсора

        if (result.length > valueBefore.length) {
            newPosition += result.length - valueBefore.length
        }
        else if (result.length < valueBefore.length) {
            newPosition = cursorPosition
        }
        
        return Math.min(newPosition, result.length)
    }

    // контроль курсора
    phoneInput.addEventListener('input', function(e) {
        const cursorPosition = e.target.selectionStart || 0 // текущая позиция курсора
        const selectionEnd = e.target.selectionEnd || 0 //выделен ли текст
        const valueBefore = e.target.value || '' //предыдуще значение в инпуте
        
        let digits = handleSelection(valueBefore, cursorPosition, selectionEnd)
        
        // чистка поля если цифры нет
        if (digits === '') {
            this.value = ''
            return
        }
        
        // инициализации с цифры 7
        if (digits === '7' && valueBefore === '') {
            this.value = '+7 ('
            this.setSelectionRange(5, 5)
            return
        }
        
        const result = formatPhone(digits)
        
        if (result === valueBefore) return
        
        this.value = result
        
        try {
            const newPosition = calculateNewPosition(cursorPosition, valueBefore, result, digits)
            this.setSelectionRange(newPosition, newPosition)
        } catch (error) {
            this.setSelectionRange(result.length, result.length)
        }
    })

    // обработка клавиш управления
    phoneInput.addEventListener('keydown', function(e) {
        if (!e.key) return
        
        const cursorPosition = this.selectionStart || 0
        const selectionEnd = this.selectionEnd || 0
        const value = this.value || ''

        if (e.ctrlKey || e.metaKey) {
            return
    }
        
        if (selectionEnd > cursorPosition) return

        
    // Backspace/delete перемещение с учётом специальных символов
    if (e.key === 'Backspace' && cursorPosition > 0) {
        const prevChar = value[cursorPosition - 1]
        if ([' ', '(', ')', '-'].includes(prevChar)) {
            e.preventDefault()
            
            // поиск цифры 
            const digitsBeforeCursor = getDigits(value.substring(0, cursorPosition - 1))
            // последняя цифра в массиве
            const digitToRemoveIndex = digitsBeforeCursor.length - 1
            
            // прямое удаление цифры игнорируя символы
            let currentDigits = getDigits(value)
            currentDigits = currentDigits.substring(0, digitToRemoveIndex) + currentDigits.substring(digitToRemoveIndex + 1)
            
            // новое назначение значений
            const newValue = formatPhone(currentDigits)
            this.value = newValue
            
            // Поиск позиции курсора в новом значении до удалённой цифры
            const digitsBeforeRemoved = currentDigits.substring(0, digitToRemoveIndex)
            const formattedBeforeRemoved = formatPhone(digitsBeforeRemoved)
            
            // Назначение курсора
            const newCursorPosition = formattedBeforeRemoved.length
            
            this.setSelectionRange(newCursorPosition, newCursorPosition)
            return
        }
    }
    // аналогичное для делете
    if (e.key === 'Delete' && cursorPosition < value.length) {
        const nextChar = value[cursorPosition]
        if ([' ', '(', ')', '-'].includes(nextChar)) {
            e.preventDefault()
            
            const digitsBeforeCursor = getDigits(value.substring(0, cursorPosition))
            const digitToRemoveIndex = digitsBeforeCursor.length
            
            let currentDigits = getDigits(value)
            currentDigits = currentDigits.substring(0, digitToRemoveIndex) + currentDigits.substring(digitToRemoveIndex + 1)
            
            const newValue = formatPhone(currentDigits)
            this.value = newValue
            
            // делете остаётся на той же позиции а не смещается
            
            const digitsBeforeCursorNew = getDigits(newValue.substring(0, cursorPosition))
            const formattedBeforeCursor = formatPhone(digitsBeforeCursorNew)
            const newCursorPosition = formattedBeforeCursor.length
            
            this.setSelectionRange(newCursorPosition, newCursorPosition)
            return
        }
    }
        // разрешённые клавиши в инпуте
        const controlKeys = ['Backspace', 'Delete', 'ArrowLeft', 'ArrowRight', 
                           'ArrowUp', 'ArrowDown', 'Tab', 'Home', 'End', 'Enter', 'Escape']
        if (controlKeys.includes(e.key)) return
        
        // если клавиша не является навигационной игнорируем её ввод
        if (e.key && e.key.length === 1 && /[a-zA-Zа-яА-Я]/.test(e.key)) {
            e.preventDefault()
            return
        }
        // блокировка ввода если длина номера достигла максимума
        const digits = getDigits(this.value)
        if (digits.length >= 11 && /\d/.test(e.key)) {
            e.preventDefault()
        }
    })

    // инициализация существующего номера номера
    if (phoneInput.value) {
        const digits = getDigits(phoneInput.value)
        if (digits.startsWith('7') && digits.length === 11) {
            phoneInput.value = formatPhone(digits)
        }
    }

    // обработка вставки через подсказки
    phoneInput.addEventListener('paste', function(e) {
        e.preventDefault()
        const pastedText = e.clipboardData.getData('text')
        const digits = getDigits(pastedText).substring(0, 11)
        
        if (digits) {
            const formatted = formatPhone(digits)
            this.value = formatted
            this.setSelectionRange(formatted.length, formatted.length)
        }
    })
})