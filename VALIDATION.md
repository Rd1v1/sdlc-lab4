# Проверка самостоятельной копии — 10.10.2026

PASS: 8 unit tests на Windows. Исполнялись только исходники этой копии; общий проект не импортировался. Python-зависимости взяты из изолированной проверочной .venv; setup в этом репозитории создаёт собственную .venv. Журнал: artifacts/standalone-tests.log (не коммитится). Исторические предметные evidence сохранены в evidence/.

PASS: собственная .venv, первый DVWA setup, реальный positive/fixed auth comparison, 8 web tests и stop. Readiness retry предотвращает гонку Apache на первом старте.
