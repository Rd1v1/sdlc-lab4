# Лабораторная № 4 — защита входа

Учебный сервис проверяет пароль с помощью scrypt и ограничивает число неверных попыток. Одноразовый токен и общий счётчик в SQLite проверяются тестами.

[Отчёт и код-ревью](labs4-8/lab4/README.md) · [Запуск в Docker и проверка](labs4-8/lab4/instructions.md)

## Подготовка и тесты

Выполните команды PowerShell из корня репозитория.

```powershell
python -m venv labs4-8/.venv
labs4-8/.venv/Scripts/python.exe -m pip install -r labs4-8/requirements.txt
labs4-8/.venv/Scripts/python.exe -m unittest discover -s labs4-8/lab4 -v
```

## Запуск локального сервиса

```powershell
labs4-8/.venv/Scripts/python.exe labs4-8/lab4/main.py
```
