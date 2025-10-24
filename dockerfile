FROM python:3.9-slim

WORKDIR /app

# Copiar requirements primero para cache
COPY requirements.txt .

# Instalar dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código
COPY src/ ./src/
COPY resources/ ./resources/

# Crear directorio para uploads
RUN mkdir -p uploads/payments

# Variables de entorno
ENV PYTHONPATH=/app/src
ENV FLASK_APP=src/app.py
ENV FLASK_ENV=production

EXPOSE 5000

CMD ["python", "src/app.py"]