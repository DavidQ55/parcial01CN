# Dockerfile
FROM python:3.10-slim

# Crear directorio de trabajo
WORKDIR /app

# Copiar requirements y código
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Exponer puerto que usa el servicio
EXPOSE 5001

# Comando para correr el servicio
CMD ["flask", "run", "--host=0.0.0.0", "--port=5001"]
