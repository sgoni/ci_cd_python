# Imagen base oficial de Python
FROM python:3.13-slim

# Crear directorio de trabajo
WORKDIR /app

# Copiar dependencias primero (para aprovechar cache de Docker)
COPY requirements.txt .

# Instalar dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código
COPY . .

# Variable de entorno por defecto
ENV CONFIG_FILE=.env.dev

# Comando por defecto al ejecutar el contenedor
CMD ["python", "deploy_vault_consul_env.py"]
