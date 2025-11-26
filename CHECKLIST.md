# Checklist тестового задания

## ✅ Реализованная функциональность

### Импорт данных
- [x] Поддержка CSV по HTTP/HTTPS
- [x] Поддержка JSON API
- [x] Обработка через Pandas
- [x] Поля: name, category, price, updated_at
- [x] Приведение данных к требуемой структуре

### База данных
- [x] PostgreSQL
- [x] Миграции обязательны

### API (REST)
- [x] GET /api/items/ 
  - [x] Фильтр по category
  - [x] Фильтр по price_min - price_max
  - [x] Пагинация
- [x] GET /api/stats/avg-price-by-category/
  - [x] Агрегат средней цены
  - [x] Кэширование (Redis)

### Плановый импорт
- [x] Celery + Redis
- [x] Запуск по расписанию (каждые N минут)
- [x] Идемпотентность импорта

### Инфраструктура
- [x] Docker Compose с 5 сервисами:
  - [x] web
  - [x] db (PostgreSQL)
  - [x] redis
  - [x] celery worker
  - [x] celery beat
- [x] Запуск одной командой: `docker-compose up`

### Ограничения
- [x] Без фронтенда - только API
- [x] Без админок и форм
- [x] Минимум 3 автотеста (реализовано 8)

### Документация
- [x] README (1-2 страницы)
- [x] Инструкция по запуску
- [x] Как инициировать импорт
- [x] Примеры curl запросов
- [x] Описание принятых решений

### Примеры данных
- [x] 10 строк в data/sample_items.csv
- [x] 10 строк в data/sample_items.json
- [x] На случай недоступности внешнего источника

## Команды для проверки

```bash
# Запуск
docker-compose up --build

# Импорт данных
docker-compose exec web python manage.py import_items

# Тесты
docker-compose exec web pytest -v

# Проверка API
curl http://localhost:8000/api/items/
curl http://localhost:8000/api/items/?category=Electronics
curl http://localhost:8000/api/items/?price_min=100&price_max=500
curl http://localhost:8000/api/stats/avg-price-by-category/
```

