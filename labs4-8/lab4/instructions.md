# Запуск и проверка лабораторной № 4

Выполняйте команды PowerShell из корня репозитория. Для запуска контейнеров нужен включённый Docker Desktop.

## Сервер DVWA

Если контейнер `dvwa` уже работает, откройте [страницу входа](http://127.0.0.1:19004/login.php). Если он остановлен, запустите его командой `docker start dvwa`.

Если контейнера ещё нет, создайте его из образа, использованного в лабораторной.

```powershell
docker run --detach --name dvwa --publish 127.0.0.1:19004:80 vulnerables/web-dvwa@sha256:dae203fe11646a86937bf04db0079adef295f426da68a92b40e3b181f337daa7
```

При первом запуске нового контейнера откройте [страницу настройки базы](http://127.0.0.1:19004/setup.php) и нажмите **Create / Reset Database**. Затем войдите в DVWA с учебной учётной записью `admin` и паролем `password`. [Документация образа](https://hub.docker.com/r/vulnerables/web-dvwa)

## Переборщик для DVWA

[brute_force.py](brute_force.py) перебирает пароли формы Bruteforce на локальном DVWA. На уровне High скрипт получает одноразовый `user_token` перед каждой попыткой. Словарь `rockyou.txt` кладётся рядом со скриптом и не коммитится. Реальный `PHPSESSID` задаётся переменной окружения `DVWA_PHPSESSID`; в файле остаётся заглушка.

```powershell
cd labs4-8/lab4
..\.venv\Scripts\python.exe -m pip install -r ../requirements.txt
$env:DVWA_PHPSESSID = 'значение_из_DevTools'
..\.venv\Scripts\python.exe brute_force.py
```

Проверку защиты тем же переборщиком можно выполнить против сервиса из задачи 3 после его запуска:

```powershell
..\.venv\Scripts\python.exe brute_force.py --url http://127.0.0.1:8044/vulnerabilities/brute/ --username student --no-cookies --max-attempts 6
```

После пяти неверных попыток сервис вернёт `429`, и скрипт напечатает «Пароль не найден». Подробности и таблица CWE — в [отчёте лабораторной](README.md#задача-3-защищённая-система-авторизации).

## Запуск защищённого сервиса

```powershell
docker build --target runtime -t sdlc-lab4-login:local -f labs4-8/lab4/Dockerfile labs4-8
docker run --rm -it --pull never --publish 127.0.0.1:8044:8044 --read-only --tmpfs /app/.state:uid=10001,gid=10001,mode=0700 --cap-drop ALL --security-opt no-new-privileges sdlc-lab4-login:local
```

При запуске введите имя `student` и демонстрационный пароль `lab4-demo-2026`, чтобы повторить пример. Сервис принимает имя длиной до 64 символов из латинских букв, цифр, `_`, `-` и `.`. Длина пароля должна составлять от 12 до 256 символов.

## Вход через GET

Сервис реализован на Flask в [main.py](main.py). Запрос без параметров к `/vulnerabilities/brute/` выдаёт `user_token`. Для входа тот же маршрут принимает четыре параметра из задания — `username`, `password`, `user_token` и `Login` со значением `Login`.

Выполните пример в другом окне PowerShell, пока защищённый сервис запущен.

```powershell
$loginUrl = 'http://127.0.0.1:8044/vulnerabilities/brute/'
$token = (Invoke-RestMethod -Uri $loginUrl).user_token
curl.exe --get $loginUrl `
  --data-urlencode 'username=student' `
  --data-urlencode 'password=lab4-demo-2026' `
  --data-urlencode "user_token=$token" `
  --data-urlencode 'Login=Login'
```

При корректных данных сервис отвечает HTTP `200` с JSON `{"authenticated":true}`. Пример использует демонстрационный пароль, поскольку требуемый заданием метод GET помещает пароль в URL.

## Как проверяется защита

Пароль сверяется с хешем scrypt. Токен действует 60 секунд и погашается при попытке входа. SQLite хранит общий счётчик ошибок и сериализует изменения, поэтому параллельные запросы учитываются в одном лимите.

| Проверка | Ожидаемый результат |
| --- | --- |
| Верные данные и новый токен | HTTP `200` |
| Просроченный или уже использованный токен | HTTP `403` |
| Неверные данные с действительным токеном | HTTP `401`, пока доступен лимит |
| Следующая попытка после пяти ошибок в пределах окна | HTTP `429` и заголовок `Retry-After`, даже если данные верны |
| Верные данные с новым токеном после истечения окна | HTTP `200` |

Запустите [пять тестов защиты](test_main.py) в отдельном контейнере с отключённой сетью. Тесты используют тестовый клиент Flask, временную базу и управляемое время. Они проверяют ответы сервиса с заранее заданными данными.

```powershell
docker build --target test -t sdlc-lab4-test:local -f labs4-8/lab4/Dockerfile labs4-8
docker run --rm --pull never --network none --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges sdlc-lab4-test:local
```

Детали код-ревью и статус остальных требований приведены в [отчёте лабораторной](README.md).
