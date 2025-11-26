# Items Statistics Service

Мини-сервис на Django для импорта и выдачи товарной статистики.

## Стек

- Django 4.2 + DRF
- PostgreSQL 15
- Redis 7
- Celery + Celery Beat
- Pandas
- Docker Compose

## Быстрый старт

### Запуск

```bash
docker-compose up --build
```

После запуска API доступен на http://localhost:8000

### Импорт данных

```bash
# Импорт из локального файла
docker-compose exec web python manage.py import_items

# Импорт из внешнего источника (CSV или JSON)
docker-compose exec web python manage.py import_items --source https://example.com/data.csv
```

## API Endpoints

### GET /api/items/

Список товаров с фильтрацией и пагинацией.

**Параметры:**
- `category` - фильтр по категории
- `price_min` - минимальная цена
- `price_max` - максимальная цена
- `page` - номер страницы

**Примеры:**

```bash
# Все товары
curl http://localhost:8000/api/items/

# Фильтр по категории
curl "http://localhost:8000/api/items/?category=Electronics"

# Фильтр по цене
curl "http://localhost:8000/api/items/?price_min=100&price_max=500"

# Комбинированный фильтр
curl "http://localhost:8000/api/items/?category=Books&price_min=30"
```

### GET /api/stats/avg-price-by-category/

Средняя цена по категориям (кэшируется в Redis).

```bash
curl http://localhost:8000/api/stats/avg-price-by-category/
```

**Ответ:**
```json
{
  "cached": false,
  "data": [
    {
      "category": "Electronics",
      "avg_price": "354.89",
      "count": 5
    },
    {
      "category": "Books",
      "avg_price": "39.15",
      "count": 3
    }
  ]
}
```

## Периодический импорт

Celery Beat автоматически запускает импорт каждые 10 минут (настраивается в `.env` через `IMPORT_SCHEDULE_MINUTES`).

Просмотр логов:
```bash
docker-compose logs -f celery_worker
docker-compose logs -f celery_beat
```

## Тесты

```bash
docker-compose exec web pytest -v
```

Реализовано 8 тестов:
- Парсинг и нормализация входных данных (4 теста)
- Корректный расчёт средней цены (3 теста)
- Фильтрация в эндпоинте (несколько тестов API)

## Структура проекта

```
items-statistic/
├── config/              # Настройки Django
│   ├── settings.py
│   ├── celery.py       # Конфигурация Celery
│   └── urls.py
├── items/              # Основное приложение
│   ├── models.py       # Модель Item
│   ├── views.py        # API endpoints
│   ├── filters.py      # Фильтры DRF
│   ├── services.py     # Логика импорта (Pandas)
│   ├── management/
│   │   └── commands/
│   │       └── import_items.py
│   └── tests/
│       ├── test_import.py
│       └── test_api.py
├── data/
│   ├── sample_items.csv
│   └── sample_items.json
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## Принятые решения

### Импорт данных
- **Pandas** для чтения CSV/JSON и нормализации данных
- **Идемпотентность** через `update_or_create` по ключу (name + category)
- Автоматическое распознавание альтернативных названий колонок
- Логирование всех операций

### API
- **REST** вместо GraphQL (проще для данной задачи)
- **django-filter** для декларативной фильтрации
- Пагинация по умолчанию (20 элементов)

### Кэширование
- **Redis** через django-redis
- TTL 5 минут
- Автоматическая инвалидация после импорта

### Фоновые задачи
- **Celery** для асинхронной обработки
- **Celery Beat** для планирования по расписанию
- Redis как брокер сообщений

### База данных
- PostgreSQL с индексами на часто используемые поля
- Django миграции для версионирования схемы

## Конфигурация

Настройки в `.env`:

```env
DEBUG=True
SECRET_KEY=your-secret-key
DATABASE_HOST=db
DATABASE_NAME=items_db
DATABASE_USER=postgres
DATABASE_PASSWORD=postgres
REDIS_URL=redis://redis:6379/0
DATA_SOURCE_URL=https://example.com/items.csv
IMPORT_SCHEDULE_MINUTES=10
```

## Источник данных

По умолчанию используются локальные файлы в `data/`:
- `sample_items.csv` - CSV формат
- `sample_items.json` - JSON формат

Для использования внешнего источника укажите URL в `.env` или передайте в команду:

```bash
docker-compose exec web python manage.py import_items --source https://example.com/data.csv
```

## Остановка

```bash
docker-compose down

# С удалением данных
docker-compose down -v
```
