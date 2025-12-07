from waitress import serve
from diplomaTimoshkin.wsgi import application

print("Запуск production-сервера...")
serve(application, host='0.0.0.0', port=80, threads=4)