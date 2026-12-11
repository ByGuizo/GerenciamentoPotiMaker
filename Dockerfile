FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DJANGO_SETTINGS_MODULE=sistemapotimaker.settings.prod

# O mysqlclient é compilado com a biblioteca do MySQL/MariaDB.
RUN apt-get update \
 && apt-get install -y --no-install-recommends build-essential default-libmysqlclient-dev pkg-config \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Chave usada só no collectstatic (não acessa o banco). A chave real vem das variáveis do app.
RUN DJANGO_SECRET_KEY=somente-build python manage.py collectstatic --no-input

EXPOSE 80
CMD ["sh", "deploy/iniciar.sh"]
