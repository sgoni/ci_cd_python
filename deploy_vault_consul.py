import docker
import logging
import time
from docker.errors import APIError, NotFound

# Configurar logs
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

client = docker.from_env()

# Definir servicios a levantar
SERVICIOS = {
    "consul": {
        "image": "consul:1.15.4",
        "ports": {"8500/tcp": 8500},   # UI y API en http://localhost:8500
        "command": "agent -dev -client=0.0.0.0"  # modo desarrollo
    },
    "vault": {
        "image": "vault:1.13.3",
        "ports": {"8200/tcp": 8200},   # UI y API en http://localhost:8200
        "cap_add": ["IPC_LOCK"],       # requerido por Vault
        "environment": {"VAULT_DEV_ROOT_TOKEN_ID": "root"},
        "command": "server -dev -dev-listen-address=0.0.0.0:8200"
    }
}


def levantar_contenedor(name, cfg):
    """Levantar un contenedor con manejo de errores"""
    try:
        logging.info(f"🚀 Levantando {name} ({cfg['image']})...")
        container = client.containers.run(
            cfg["image"],
            name=name,
            detach=True,
            ports=cfg.get("ports"),
            command=cfg.get("command"),
            cap_add=cfg.get("cap_add"),
            environment=cfg.get("environment"),
            remove=True   # limpieza automática al parar
        )
        logging.info(f"✅ {name} iniciado con ID {container.short_id}")
        return container
    except APIError as e:
        if "Conflict" in str(e.explanation):
            logging.warning(f"⚠️ {name} ya existe. Reutilizando...")
            try:
                container = client.containers.get(name)
                if container.status != "running":
                    container.start()
                    logging.info(f"♻️ {name} iniciado nuevamente.")
                return container
            except NotFound:
                logging.error(f"❌ {name} no se encuentra, aunque Docker reporta conflicto.")
        else:
            raise


def detener_contenedor(container):
    """Detener un contenedor"""
    logging.info(f"🛑 Deteniendo {container.name}...")
    container.stop()
    logging.info(f"✅ {container.name} detenido.")


def main():
    contenedores = []

    # Paso 1: levantar consul y luego vault
    for name, cfg in SERVICIOS.items():
        cont = levantar_contenedor(name, cfg)
        if cont:
            contenedores.append(cont)

    # Paso 2: esperar un rato para interactuar
    try:
        logging.info("⏳ Servicios listos: prueba en http://localhost:8500 (Consul) y http://localhost:8200 (Vault)")
        time.sleep(60)  # 1 minuto para que hagas pruebas
    finally:
        # Paso 3: detenerlos
        for cont in contenedores:
            detener_contenedor(cont)


if __name__ == "__main__":
    main()
