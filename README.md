# validate-micro

HTTP API: по URL страницы загружает HTML, извлекает микроразметку (JSON-LD, Microdata, RDFa, Open Graph) и возвращает отчёт с замечаниями уровней **extract** (парсинг), **schema** (Schema.org по правилам в `app/rules/schema/`) и **google** (эвристики под Rich Results в `app/rules/google/`).

**Ограничение:** разметка, вставляемая только на клиенте (JavaScript), в статическом HTML не видна.

## Репозиторий

```bash
git remote add origin https://github.com/maksim994/validate-micro.git
git branch -M main
git push -u origin main
```

Репозиторий на GitHub: [maksim994/validate-micro](https://github.com/maksim994/validate-micro).

## Coolify

1. Создайте **New Resource → Application** (или Docker Compose, если нужен compose-файл).
2. Укажите репозиторий `maksim994/validate-micro`, ветку `main`, **Build Pack: Dockerfile** (корень репозитория).
3. **Порт контейнера:** совпадает с переменной `PORT` (по умолчанию **8000**). В Coolify задайте публичный порт или прокси на этот порт.
4. **Health check:** путь `/health`, ожидаемый код `200` (GET).
5. Переменные окружения при необходимости см. ниже; `PORT` часто подставляет сама платформа — оставьте или согласуйте с маппингом портов.

Файл [`docker-compose.yml`](docker-compose.yml) — пример для локального запуска; Coolify чаще собирает образ из [`Dockerfile`](Dockerfile).

## `/.well-known`

Статические файлы лежат в [`static/well_known/`](static/well_known/) и отдаются по префиксу `/.well-known/` (например [`static/well_known/security.txt`](static/well_known/security.txt) → `/.well-known/security.txt` по [RFC 9116](https://www.rfc-editor.org/rfc/rfc9116.html)). Перед продакшеном обновите контакты в `security.txt`. Для проверки домена или ACME добавьте нужные файлы в этот каталог и пересоберите образ.

## Запуск

```bash
pip install -e ".[dev]"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Docker:

```bash
docker build -t validate-micro .
docker run --rm -p 8000:8000 -e PORT=8000 validate-micro
```

Или: `docker compose up --build`.

Правила для Schema.org и Google лежат в [`app/rules/`](app/rules/) (JSON), их можно менять без правок кода.

## Примеры

```bash
curl -s "http://127.0.0.1:8000/v1/validate?url=https://example.com&profile=full" | jq .
```

```bash
curl -s -X POST "http://127.0.0.1:8000/v1/validate?profile=schema" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}' | jq .
```

Параметр `profile`: `full` (по умолчанию), `extract`, `schema`, `google`.

## Переменные окружения

Префикс `VALIDATE_`:

| Переменная | Описание |
|------------|----------|
| `VALIDATE_REQUEST_TIMEOUT_S` | Таймаут HTTP (сек), по умолчанию 15 |
| `VALIDATE_MAX_BODY_BYTES` | Макс. размер тела ответа, по умолчанию 5 МБ |
| `VALIDATE_MAX_REDIRECTS` | Макс. редиректов, по умолчанию 5 |
| `VALIDATE_USER_AGENT` | User-Agent |
| `VALIDATE_ALLOW_PRIVATE_HOSTS` | `true` для разрешения приватных IP (только доверенные среды) |
| `PORT` | Порт HTTP внутри контейнера (Docker/Coolify), по умолчанию `8000` |

Шаблон переменных: [`.env.example`](.env.example).

## OpenAPI

Документация интерактивно: `http://127.0.0.1:8000/docs`.

## Тесты

```bash
pytest
```
