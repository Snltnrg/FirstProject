# news.py
from django.core.cache import cache
import requests
from django.conf import settings
import time
from datetime import datetime, timedelta

class NewsService:
    def __init__(self):
        self.api_key = settings.NEWS_API
        self.cache_timeout = 3600
    
    def get_news(self):
        cache_key = "tea_coffee_news"
        cache_timestamp_key = "tea_coffee_news_timestamp"
        
        # Получаем кеш и время его создания
        cached_news = cache.get(cache_key)
        cache_time = cache.get(cache_timestamp_key)
        
        # Проверяем не устарел ли кеш
        if cached_news and cache_time:
            time_passed = time.time() - cache_time
            if time_passed < self.cache_timeout:
                return cached_news
            else:
                # Кеш устарел - очищаем его
                cache.delete(cache_key)
                cache.delete(cache_timestamp_key)
        
        # Если нет кэша или он устарел направляем новый запрос
        articles = self._fetch_news_from_api()
        
        # сохраняем его в новый кэш
        if articles:
            cache.set(cache_key, articles, self.cache_timeout + 300)
            cache.set(cache_timestamp_key, time.time(), self.cache_timeout + 300)
        
        return articles
    
    # запрос к API
    def _fetch_news_from_api(self):
        url = "https://newsapi.org/v2/everything"

        week_actyality = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')

        # параметры для поиска
        params_tea = {
            'q': 'чай',
            'from': week_actyality,
            'sortBy': 'popularity',
            'apiKey': self.api_key,
            'language': 'ru'
        }
        params_coffee = {
            'q': 'кофе',
            'from': week_actyality,
            'sortBy': 'popularity', 
            'apiKey': self.api_key,
            'language': 'ru'
        }
        
        all_articles = []
        # проверка статуса
        try:
            response_tea = requests.get(url, params=params_tea, timeout=10)
            if response_tea.status_code == 200:
                data_tea = response_tea.json()
                if data_tea['status'] == 'ok':
                    all_articles.extend(data_tea.get('articles', []))

            response_coffee = requests.get(url, params=params_coffee, timeout=10)
            if response_coffee.status_code == 200:
                data_coffee = response_coffee.json()
                if data_coffee['status'] == 'ok':
                    all_articles.extend(data_coffee.get('articles', []))
            
            # если данные есть делаем обработку
            if all_articles:
                unique_articles = self._remove_duplicates(all_articles)
                filtered_articles = self._filter_articles(unique_articles)
                sorted_articles = sorted(filtered_articles, key=lambda x: x.get('publishedAt', ''), reverse=True)
                return sorted_articles
                
        except Exception:
            pass
        
        return []
    # фильтрация статей
    def _filter_articles(self, articles):
        relevant_articles = []
        # желаемые тематики
        tea_coffee_phrases = [
            'чай', 'чаем', 'зеленый чай', 'черный чай', 'травяной чай', 'белый чай', 
            'красный чай', 'улун', 'пуэр', 'матча', 'чайный лист', 'чайная церемония',
            'заваривать чай', 'чайник', 'заварочный', 'чайные традиции',
            'эрл грей', 'дарджилинг', 'ассам', 'чай с бергамотом', 'чайная плантация',
            'выращивание чая', 'сбор чая', 'ферментация чая', 'сухой чай', 'чайный куст',
            'чайный мастер', 'гоунфу ча', 'китайский чай', 'японский чай', 'индийский чай',
            'цейлонский чай', 'чайный напиток', 'ароматный чай', 'свежезаваренный чай',
            'кофе', 'зерна кофе', 'кофе в зернах', 'молотый кофе', 'растворимый кофе',
            'арабика', 'робуста', 'эспрессо', 'латте', 'капучино', 'американо',
            'кофейня', 'бариста', 'турка', 'френч-пресс', 'кофемашина',
            'обжарка кофе', 'сорт кофе', 'кофейные зерна',
            'кафе', 'напиток', 'горячий напиток', 'бодрящий напиток'
        ]
        
        # Домены которые с огромной вероятностью не дадут тематические новости
        banned_domains = ['vedomosti.ru','rbc.ru', 'kommersant.ru', 'tass.ru'
        ]

        # не подходящие тематики
        critical_exclude = [
            'футбол', 'война', 'политик', 'крипто', 'блокчейн', 
            'всу', 'сво', 'солдат', 'вс рф', 'армия', 'нато', 'спецоперация',
            'украин', 'зсу', 'минобороны', 'окоп', 'фронт', 'боев',
            'мобилизация', 'беженцы', 'донбасс', 'крым', 'санкции'
        ]
        
        for article in articles:
            title = article.get('title', '').lower()
            description = article.get('description', '').lower()
            content = article.get('content', '').lower()
            url = article.get('url', '').lower()
            
            if not title:
                continue
            
            # исключаем домены
            if any(domain in url for domain in banned_domains):
                continue
            
            # исключаем по содержанию
            text = f"{title} {description} {content}"
            has_critical_exclude = any(exclude in text for exclude in critical_exclude)
            if has_critical_exclude:
                continue
            
            # перепроверка подходящих тем
            has_theme = any(phrase in text for phrase in tea_coffee_phrases)
            
            if has_theme:
                relevant_articles.append(article)
        
        return relevant_articles
    
    # уборка дубликатов статей через множество для скорости
    def _remove_duplicates(self, articles):
        seen_titles = set()
        unique_articles = []
        
        for article in articles:
            title = article.get('title', '').strip().lower()
            if title and title not in seen_titles:
                seen_titles.add(title)
                unique_articles.append(article)
        
        return unique_articles

newsService = NewsService()