import docker
import time

from docker.errors import NotFound, APIError


def levantar_contendor(client, image, name, ports=None):
    """Levanta un contenedor y lo devuelve."""
    try:
        print(f"🚀 Levantando contenedor {name} ({image})...")
        container = client.containers.run(
            image,
            detach=True,
            ports=ports,
            name=name,
        )
        print(f"✅ {name} levantado con ID: {container.short_id}")
        return container

    except APIError as e:
        if "conflict" in str(e.explanation):
            print(f"⚠️ El contenedor {name} ya existe. Intentando reutilizarlo...")
            try:
                container = client.containers.get(name)
                if container.status != "running":
                    container.start()
                    print(f"♻️ {name} iniciado nuevamente.")
                else:
                    print(f"👌 {name} ya estaba corriendo.")
                return container
            except NotFound:
                print(f"❌ Error: el contenedor {name} no se encuentra, aunque dice que existe.")
    else:
        raise


def detener_contenedor(container):
    """Detiene y elimina un contenedor."""
    print(f"🛑 Deteniendo {container.name}...")
    container.stop()
    container.remove()
    print(f"✅ {container.name} detenido y eliminado.")


def main():
    client = docker.from_env()

    # Diccionario con los servicios que queremos levantar
    servicios = {
        "nginx": {"image": "nginx:latest", "ports": {"80/tcp": 8080}},
        "redis": {"image": "redis:latest", "ports": {"6379/tcp": 6379}}
    }

    # Paso 1: levantar todos
    contenedores = []
    for name, cfg in servicios.items():
        cont = levantar_contendor(client, cfg["image"], name, cfg["ports"])
        contenedores.append(cont)

    # Paso 2: esperar un poco para que pruebes los servicios
    try:
        print("⏳ Esperando 30 segundos antes de detenerlos...")
        time.sleep(30)
    finally:
        # Paso 3: detener todos
        for cont in contenedores:
            detener_contenedor(cont)


if __name__ == "__main__":
    main()
