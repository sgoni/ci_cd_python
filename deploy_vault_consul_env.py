# Ejemplo para lanzar en modo Dev:
# python deploy_vault_consul_env.py
# Ejemplo para lanzar en modo Stage:
# CONFIG_FILE=.env.stage python deploy_vault_consul_env.py
# Ejemplo para lanzar en modo prod:
# CONFIG_FILE=.env.prod python deploy_vault_consul_env.py

import os
import logging
import time
import docker
import requests
from dotenv import load_dotenv
from docker.errors import APIError, NotFound

# Seleccionar qué archivo .env cargar
# Por defecto usa .env.dev si no se especifica
env_file = os.getenv("CONFIG_FILE", ".env.dev")
load_dotenv(dotenv_path=env_file)

# Configuración de logs
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

client = docker.from_env()

# Variables de entorno para controlar el despliegue
ENV = os.getenv("ENVIRONMENT", "dev").lower()  # dev, stage, prod
VAULT_TOKEN = os.getenv("VAULT_DEV_TOKEN", "root")
VAULT_PORT = int(os.getenv("VAULT_PORT", 8200))
CONSUL_PORT = int(os.getenv("CONSUL_PORT", 8500))

# Configuración por entorno
if ENV == "dev":
    SERVICIOS = {
        "consul": {
            "image": "consul:1.15.4",
            "ports": {"8500/tcp": CONSUL_PORT},
            "command": "agent -dev -client=0.0.0.0"
        },
        "vault": {
            "image": "vault:1.13.3",
            "ports": {"8200/tcp": VAULT_PORT},
            "cap_add": ["IPC_LOCK"],
            "environment": {"VAULT_DEV_ROOT_TOKEN_ID": VAULT_TOKEN},
            "command": f"server -dev -dev-listen-address=0.0.0.0:{VAULT_PORT}"
        }
    }
else:
    # Stage/Prod → configuración distinta (ejemplo con volúmenes y sin -dev)
    SERVICIOS = {
        "consul": {
            "image": "consul:latest",
            "ports": {"8500/tcp": CONSUL_PORT},
            "command": "agent -server -bootstrap -ui -client=0.0.0.0",
            "volumes": {"/tmp/consul_data": {"bind": "/consul/data", "mode": "rw"}}
        },
        "vault": {
            "image": "vault:latest",
            "ports": {"8200/tcp": VAULT_PORT},
            "cap_add": ["IPC_LOCK"],
            "environment": {
                "VAULT_LOCAL_CONFIG": '{"backend": {"consul": {"address": "consul:8500", "path": "vault/"}},"listener": {"tcp":{"address":"0.0.0.0:8200","tls_disable":1}}}'},
            "volumes": {"/tmp/vault_data": {"bind": "/vault/file", "mode": "rw"}}
        }
    }


def levantar_contenedor(name, cfg):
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
            volumes=cfg.get("volumes"),
            remove=True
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


def validar_servicio(nombre, url, timeout=30):
    """Valida que un servicio responda en su API antes de continuar"""
    logging.info(f"🔎 Validando {nombre} en {url} ...")
    for i in range(timeout):
        try:
            r = requests.get(url, timeout=2)
            if r.status_code == 200:
                logging.info(f"✅ {nombre} está arriba y responde correctamente.")
                return True
        except Exception:
            pass
        time.sleep(1)
    logging.error(f"❌ {nombre} no respondió después de {timeout} segundos.")
    return False


def detener_contenedor(container):
    logging.info(f"🛑 Deteniendo {container.name}...")
    container.stop()
    logging.info(f"✅ {container.name} detenido.")


def main():
    contenedores = []

    for name, cfg in SERVICIOS.items():
        cont = levantar_contenedor(name, cfg)
        if cont:
            contenedores.append(cont)

    try:
        # Validar servicios según el entorno
        if "consul" in SERVICIOS:
            validar_servicio("Consul", f"http://localhost:{CONSUL_PORT}/v1/status/leader")

        if "vault" in SERVICIOS:
            validar_servicio("Vault", f"http://localhost:{VAULT_PORT}/v1/sys/health")

        logging.info("⏳ Servicios listos. Dejando correr por 60s...")
        time.sleep(60)

    finally:
        for cont in contenedores:
            detener_contenedor(cont)


if __name__ == "__main__":
    main()
