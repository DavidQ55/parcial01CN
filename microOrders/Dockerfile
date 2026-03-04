FROM python:3.10-slim
WORKDIR /app

# Instalar dependencias del sistema para mysqlclient
RUN apt-get update && apt-get install -y \
    default-libmysqlclient-dev \
    build-essential \
    pkg-config \
 && rm -rf /var/lib/apt/lists/*

# Copiar requirements e instalar
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar todo el código
COPY . .

# Puerto que expone Flask
EXPOSE 5004

# Comando para iniciar Flask directamente
CMD ["flask", "run", "--host=0.0.0.0", "--port=5004"]
