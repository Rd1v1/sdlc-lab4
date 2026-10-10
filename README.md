# LAB 4 — самостоятельный репозиторий

## Стек

Python 3.13+, только стандартная библиотека: urllib + CookieJar для клиента,
http.server для своего сервера, sqlite3 для пользователей/лимитов/объектов,
scrypt для хэша пароля, secrets/hmac для токенов. Уязвимая цель — официальный
DVWA (PHP/Apache) + MariaDB в Docker Compose. Их образы закреплены digest.
Учётная запись admin/password — синтетические данные локального упражнения.

## Запуск

Все команды из корня этого репозитория. Python3.13+, Docker Desktop/Linux engine там, где вызывается Docker. Проектные зависимости не устанавливаются глобально.

```powershell
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1
.venv/Scripts/python.exe scripts/test.py
powershell -ExecutionPolicy Bypass -File scripts/run-labs.ps1 start
.venv/Scripts/python.exe -m lab4.demo
powershell -ExecutionPolicy Bypass -File scripts/run-labs.ps1 stop
```

Включены Docker-конфигурации lab8 для защищённого обработчика LAB4.

## Объяснение кода

`client.local_url` разрешает числовой loopback и HTTP; LocalRedirect запрещает
другой origin. Client держит cookies, входит в DVWA и ставит security=low.
Перед каждой попыткой он получает форму и свежий user_token, затем посылает
GET username/password/user_token/Login. Максимум 20 кандидатов; остановка при
success marker либо 429. Это собственный онлайн-клиент, не запуск hashcat.

`protected.Store` хранит scrypt hash+salt в users, счётчики в attempts и данные
в objects. `nonce()` выпускает токен сеанса на 300 секунд. `login()` потребляет
его один раз, проверяет лимит аккаунта и IP, увеличивает счётчики в транзакции
BEGIN IMMEDIATE, сравнивает хэш. Mutex и транзакция предотвращают гонку.
Лимит аккаунта не сбрасывается сменой cookie/IP; IP-счётчик ограничивает spraying.

`Handler.do_GET` разбирает параметры, отвергает дубликаты/чрезмерный запрос,
обрабатывает auth, lookup, health. Пароли из GET не пишутся в access log.
Ответы имеют no-store/no-referrer и CSP; SQLite-соединения явно закрываются.
`demo.py` использует ровно те же Store/Handler, что контейнерный сайт.

## Материалы и ограничения

- [lab4-report.md](docs/lab4-report.md)

Исходный README лабораторной: [lab4/README.md](lab4/README.md). Он сохранён как историческая документация монорепозитория; актуальные самостоятельные команды приведены выше. Evidence относится к исходному аудиту 10.10.2026 и не выдаётся за новый запуск этого репозитория. Свежая проверка разделения — VALIDATION.md.

Уязвимые упражнения/сканеры используются только в собственном loopback-стенде. Не запускать несколько копий Docker-стенда одновременно: порты и имена сервисов фиксированы.
