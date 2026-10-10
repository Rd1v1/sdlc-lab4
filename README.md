# LAB 4 — запуск

Команды выполняются в PowerShell из корня репозитория. Требуется Python 3.13+.
Для контейнеров нужен запущенный Docker Desktop с Linux engine.

```powershell
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1
powershell -ExecutionPolicy Bypass -File scripts/run-labs.ps1 start
.venv/Scripts/python.exe -m lab4.demo
.venv/Scripts/python.exe scripts/test.py
```

DVWA: http://127.0.0.1:4280. Защищённый сайт: http://127.0.0.1:4281. Учебный вход: `admin` / `password`. Стенды LAB 4, 5 и 8 запускайте по одному: они используют одинаковые порты.

Остановка:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run-labs.ps1 stop
```
