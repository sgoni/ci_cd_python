from operator import contains

import docker
import time


def levantar_contenedor():
    client = docker.from_env()

    print("🚀 Levantando contenedor nginx...")
    container = client.containers.run(
        "nginx:latest",
        detach=True,  # Corre en background
        ports={"80/tcp": 8080},  # Mapea puerto 80 → 8080
        name="mi_nginx", )

    print(f"Contenedor iniciado con ID: {container.short_id}")
    print("👉 Visita http://localhost:8080 para comprobarlo")
    return container


def detener_contendor(container):
    print("🛑 Deteniendo contenedor...")
    container.stop()
    container.remove()
    print("✅ Contenedor detenido y eliminado.")


def main():
    client = docker.from_env()

    # Paso 1: levantar contenedor
    container = levantar_contenedor()

    # Paso 2: esperar un poco para que puedas probar
    try:
        print("⏳ Esperando 20 segundos antes de detenerlo...")
        time.sleep(20)
    finally:
        # Paso 3: detener y limpiar
        detener_contendor(container)

if __name__ == "__main__":
    main()
