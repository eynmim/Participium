FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /usr/src/app

COPY src/backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY src/backend/ ./

EXPOSE 5050

CMD ["sh", "-c", "flask --app wsgi:app run --host=${HOST:-0.0.0.0} --port=${PORT:-5050} --without-threads"]
