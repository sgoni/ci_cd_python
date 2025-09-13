import logging
import docker
import time

# Configuración básica de logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

client = docker.from_env()

logging.info("🚀 Levantando contenedor nginx...")
container = client.containers.run(
    "nginx:latest",
    detach=True,
    ports={"80/tcp": 8080},
    name="nginx_logging",
    remove=True
)

logging.info(f"Contenedor {container.name} iniciado con ID: {container.short_id}")
time.sleep(5)
container.stop()
logging.info(f"Contenedor {container.name} detenido y eliminado automáticamente.")
