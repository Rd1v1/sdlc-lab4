# LAB 4 — онлайн-перебор и защита авторизации

## Стек

Python 3.13+, только стандартная библиотека: urllib + CookieJar для клиента,
http.server для своего сервера, sqlite3 для пользователей/лимитов/объектов,
scrypt для хэша пароля, secrets/hmac для токенов. Уязвимая цель — официальный
DVWA (PHP/Apache) + MariaDB в Docker Compose. Их образы закреплены digest.
Учётная запись admin/password — синтетические данные локального упражнения.

## Инструкция

Из корня проекта, с Docker Desktop Linux engine:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1
powershell -ExecutionPolicy Bypass -File scripts/run-labs.ps1 start
.venv/Scripts/python.exe -m lab4.demo
.venv/Scripts/python.exe scripts/test.py --lab 4
```

Первый start создаёт проектный `.state/labs.env`, запускает DVWA на
http://127.0.0.1:4280, инициализирует только его выделенную БД и запускает
защищённый сайт LAB8 на http://127.0.0.1:4281. Повторный start не сбрасывает БД.

`lab4.demo` проверяет успех на реальном DVWA и тот же клиент на свежей временной
БД собственного обработчика. Ожидается DVWA: успех на четвёртой попытке;
защищённый обработчик: 401,401,401,429. Ненулевой код demo означает провал
ожидаемого сравнения. Результаты записываются в artifacts/labs4-8/lab4-*.json.

Отдельные команды собственного клиента:

```powershell
.venv/Scripts/python.exe -m lab4.client --dvwa
.venv/Scripts/python.exe -m lab4.client --url http://127.0.0.1:4281
```

У постоянного сайта блокировка живёт 60 секунд и переживает restart. Его
повторная проверка может сразу вернуть 429. Demo с временной БД позволяет
показывать результат повторно, не меняя состояние сайта.

Без Docker можно запустить только свой сервер на отдельном порту:

```powershell
$env:LAB_ADMIN_PASSWORD = 'password'
.venv/Scripts/python.exe -m lab4.protected --port 4283 --database .state/manual.sqlite3
```

В другом терминале: `python -m lab4.client --url http://127.0.0.1:4283` через
интерпретатор .venv. Переменная пароля используется лишь при создании новой БД.

## Как устроен код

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

## Проверки, ревью и ограничения

Тесты охватывают одноразовость/TTL/привязку токена, Unicode, аккаунтный и IP
лимит, рестарт, параллельные попытки, настоящий HTTP и граничные параметры.
[Ревью DVWA с CWE](../docs/lab4-report.md), [свежий аудит](../docs/audit-2026-10-10.md).
GET задан условием: история браузера всё ещё может сохранять пароль. Для
production нужны POST/TLS, MFA и адаптивные лимиты. Верный первый кандидат может
успешно войти; блокировка не исключает медленный перебор и создаёт риск DoS.
За nginx локальный стенд видит IP прокси; это общий консервативный лимит.

Остановить учебные сервисы, сохранив БД:
`powershell -ExecutionPolicy Bypass -File scripts/run-labs.ps1 stop`.
