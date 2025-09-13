import os
import docker
import logging

# Variables de entorno para flexibilidad
NGINX_PORT = int(os.getenv("NGINX_PORT", 8080))
NGINX_NAME = os.getenv("NGINX_NAME", "nginx_env")

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
client = docker.from_env()

logging.info(f"🚀 Levantando {NGINX_NAME} en el puerto {NGINX_PORT}...")
container = client.containers.run(
    "nginx:latest",
    detach=True,
    ports={"80/tcp": NGINX_PORT},
    name=NGINX_NAME,
    remove=True
)

logging.info(f"Contenedor {NGINX_NAME} iniciado. Presiona Enter para detenerlo.")
input()
container.stop()
logging.info(f"Contenedor {NGINX_NAME} detenido y eliminado automáticamente.")
