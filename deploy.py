import docker


def main():
    client = docker.from_env()

    print("🚀 Levantando contenedor nginx...")
    container = client.containers.run(
        "nginx:latest",
        detach=True,
        ports={"80/tcp": 8080},
        name="mi_nginx",
        remove=True  # se elimina cuando lo pares
    )

    print(f"Contenedor iniciado con ID: {container.short_id}")
    print("👉 Visita http://localhost:8080 para comprobarlo")


if __name__ == "__main__":
    main()
