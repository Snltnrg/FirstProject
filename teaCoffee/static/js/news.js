document.addEventListener('DOMContentLoaded', function() {
    fetch('/news/')
        .then(response => response.json())
        .then(data => {
            const newsContainer = document.getElementById('news-content')
            // отображание новостей если получены
            if (data.success) {
                let html = ''
                data.news_articles.forEach(article => {
                    const imageHtml = article.urlToImage 
                        ? `<img src="${article.urlToImage}" alt="${article.title}" class="news-image">`
                        : ''
                    // получаем картинки с помощью таргет бланк и ноопенер
                    html += `
                    <div class="news-item">
                        ${imageHtml}
                        <strong>${article.title}</strong>
                        <small>${article.description || ''}</small>
                        <a href="${article.url}" target="_blank" rel="noopener">Читать далее</a>
                    </div>
                    `
                })
                newsContainer.innerHTML = html
                // если новостей нет показываем яростного Франсуа
            } else {
                newsContainer.innerHTML = `
                    <p class="not-news">Франсуа тоже расстроен что новостная лента не загрузилась, а пока он ищет виноватых, вы можете поискать что-нибудь вкусное в нашем каталоге</p>
                    <img src="/static/image/ourFrancois/Francois-is-looking-for-the-guilty.png" alt="Франсуа негодует" class="Francoic-news img-fluid rounded">
                `
            }
        })
        .catch(error => {
            console.error('Error loading news:', error);
            document.getElementById('news-content').innerHTML = `
                <p class="not-news">Франсуа тоже расстроен что новостная лента не загрузилась, а пока он ищет виноватых, вы можете поискать что-нибудь вкусное в нашем каталоге</p>
                <img src="/static/image/ourFrancois/Francois-is-looking-for-the-guilty.png" alt="Франсуа негодует" class="Francoic-news img-fluid rounded">
            `
        })
})