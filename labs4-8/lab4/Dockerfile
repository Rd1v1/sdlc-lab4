FROM python:3.13.18-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7 AS base
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY lab4/main.py .
RUN mkdir -m 0700 /app/.state && chown 10001:10001 /app/.state
USER 10001:10001

FROM base AS test
COPY lab4/test_main.py .
CMD ["python", "-m", "unittest", "-v"]

FROM base AS runtime
EXPOSE 8044
CMD ["python", "main.py", "--container"]
