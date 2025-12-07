from django.core.cache import cache
from datetime import datetime, date
import aiohttp
import asyncio
from geopy.geocoders import Nominatim
from diplomaTimoshkin.settings import WEATHER_API
import time
import pytz
from datetime import timedelta

class WeatherService:
    def __init__(self):
        self.apiKey = WEATHER_API
        self.defaultCity = "Москва"
        self.cacheTimeout = 3600

    async def getWeather(self, city=None):
        city = city or self.defaultCity
        city = city.strip().title()

        cacheKey = f"weather_{city}"
        cacheTimestampKey = f"weather_{city}_timestamp"
        cacheDateKey = f"weather_{city}_date"

        cacheTime = cache.get(cacheTimestampKey)
        cachedDate = cache.get(cacheDateKey)
        
        if cacheTime and cachedDate:
            try:
                cacheTime = float(cacheTime)
                cachedData = cache.get(cacheKey)
                if cachedData:
                    tz_name = cachedData.get('timezone', 'UTC')
                    try:
                        tz = pytz.timezone(tz_name)
                    except:
                        tz = pytz.UTC
                    
                    now_in_city = datetime.now(tz)
                    current_city_date = now_in_city.strftime('%Y-%m-%d')
                    
                    if time.time() - cacheTime < self.cacheTimeout and cachedDate == current_city_date:
                        return cachedData
                    
                    cache.delete_many([cacheKey, cacheTimestampKey, cacheDateKey])
            except:
                cache.delete_many([cacheKey, cacheTimestampKey, cacheDateKey])
        
        try:
            loc = Nominatim(user_agent="MyDiplomaProject")
            getLoc = await asyncio.to_thread(loc.geocode, city)

            if not getLoc:
                return None

            latitude = getLoc.latitude
            longitude = getLoc.longitude

            today = date.today()
            start_date = (today - timedelta(days=1)).isoformat()
            end_date = (today + timedelta(days=1)).isoformat()
            
            url = (
                f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/"
                f"{latitude},{longitude}/{start_date}/{end_date}?unitGroup=metric&include=hours&key={self.apiKey}&contentType=json"
            )

            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data:
                            tz_name = data.get('timezone', 'UTC')
                            try:
                                tz = pytz.timezone(tz_name)
                            except:
                                tz = pytz.UTC
                            
                            now_in_city = datetime.now(tz)
                            city_date = now_in_city.strftime('%Y-%m-%d')
                            
                            current_time = time.time()
                            ttl = self.cacheTimeout + 300
                            cache.set(cacheKey, data, ttl)
                            cache.set(cacheTimestampKey, current_time, ttl)
                            cache.set(cacheDateKey, city_date, ttl)
                            return data
                        return None
                    return None

        except Exception:
            return None

    def getCurrentWeather(self, weatherData):
        if not weatherData:
            return None

        try:
            tz_name = weatherData.get('timezone', 'UTC')
            try:
                tz = pytz.timezone(tz_name)
            except (pytz.UnknownTimeZoneError, AttributeError):
                tz = pytz.UTC

            now_in_city = datetime.now(tz)
            current_date = now_in_city.strftime('%Y-%m-%d')
            current_hour = now_in_city.hour

            for day in weatherData.get('days', []):
                if day.get('datetime') == current_date:
                    for hour in day.get('hours', []):
                        hour_str = hour.get('datetime', '')
                        if hour_str:
                            hour_in_data = int(hour_str.split(':')[0])
                            if hour_in_data == current_hour:
                                return self._extract_hour_data(hour)
                    
                    for hour in reversed(day.get('hours', [])):
                        hour_str = hour.get('datetime', '')
                        if hour_str:
                            hour_in_data = int(hour_str.split(':')[0])
                            if hour_in_data <= current_hour:
                                return self._extract_hour_data(hour)
                    
                    if day.get('hours'):
                        return self._extract_hour_data(day['hours'][0])
            
            return None

        except Exception:
            return None

    def _extract_hour_data(self, hour_data):
        return {
            'temp': hour_data.get('temp'),
            'feelslike': hour_data.get('feelslike'),
            'humidity': hour_data.get('humidity'),
            'windspeed': hour_data.get('windspeed'),
            'cloudcover': hour_data.get('cloudcover'),
            'conditions': hour_data.get('conditions', ''),
        }

weatherService = WeatherService()