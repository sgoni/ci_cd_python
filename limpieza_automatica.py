from math import trunc

import docker

client = docker.from_env()

# Levantar un contenedor de nginx que se elimina al detenerlo automáticamente
container = client.containers.run(
    "nginx:latest",
    detach=True,
    ports={"80/tcp": 8080},
    name="nginx_autoremove",
    remove=True  # ✅ se elimina automáticamente al detenerlo
)

print(f"Contenedor {container.name} iniciado. Se eliminará al detenerlo.")
input("Presiona Enter para detenerlo...")

container.stop()
print("Contenedor detenido y eliminado automáticamente.")
