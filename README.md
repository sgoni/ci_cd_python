# CI/CD Tool con Python + Docker

Esta herramienta en Python permite orquestar contenedores como **Vault** y **Consul** para distintos entornos (`dev`, `stage`, `prod`) usando archivos `.env`.  
Además, puede extenderse fácilmente para incluir servicios adicionales como **nginx**, **PostgreSQL**, **Redis**, etc.  

---

## 📦 Requisitos

- Docker instalado y corriendo  
- Python 3.13 (solo si lo usas fuera del contenedor)  
- Make (para usar los comandos simplificados)  

---

## 🛠️ Instalación y Construcción

Clona el repositorio y construye la imagen Docker:

```bash
  make build
```

## 🚀 Uso local

### Levantar entorno Dev
```bash
    make dev
```

### Levantar entorno Stage
```bash
    make stage
```
### Levantar entorno Prod
```bash
    make prod
```

### Los servicios quedarán expuestos en:

- Consul → http://localhost:8500
- Vault → http://localhost:8200
- (si agregas nginx) Nginx → http://localhost:8080

Cada archivo define variables de configuración como puertos y tokens de Vault.

Ejemplo .env.dev:

```dotenv
ENVIRONMENT=dev
CONSUL_PORT=8500
VAULT_PORT=8200
VAULT_DEV_TOKEN=root
```

## 🧑‍💻 Integración CI/CD

### GitLab CI/CD (.gitlab-ci.yml)

```yaml
stages:
  - deploy

deploy_dev:
  stage: deploy
  image: docker:latest
  services:
    - docker:dind
  script:
    - make build
    - make dev

deploy_stage:
  stage: deploy
  image: docker:latest
  services:
    - docker:dind
  script:
    - make build
    - make stage
  only:
    - stage

deploy_prod:
  stage: deploy
  image: docker:latest
  services:
    - docker:dind
  script:
    - make build
    - make prod
  only:
    - main
```

### GitHub Actions (.github/workflows/deploy.yml)

```yaml
name: Deploy Vault + Consul

on:
  push:
    branches:
      - dev
      - stage
      - main

jobs:
  deploy:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout código
        uses: actions/checkout@v3

      - name: Construir imagen
        run: make build

      - name: Ejecutar despliegue
        run: |
          if [[ "${GITHUB_REF##*/}" == "dev" ]]; then
            make dev
          elif [[ "${GITHUB_REF##*/}" == "stage" ]]; then
            make stage
          elif [[ "${GITHUB_REF##*/}" == "main" ]]; then
            make prod
          fi

```

## ➕ Extender con más servicios

Agregar nuevos servicios es tan simple como modificar el diccionario SERVICIOS en tu archivo deploy_vault_consul_env.py.

### Ejemplo: agregar nginx

```python
SERVICIOS = {
    "consul": {
        "image": "consul:latest",
        "ports": {"8500/tcp": int(os.getenv("CONSUL_PORT", 8500))},
        "command": "agent -dev -client=0.0.0.0"
    },
    "vault": {
        "image": "vault:latest",
        "ports": {"8200/tcp": int(os.getenv("VAULT_PORT", 8200))},
        "cap_add": ["IPC_LOCK"],
        "environment": {"VAULT_DEV_ROOT_TOKEN_ID": os.getenv("VAULT_DEV_TOKEN", "root")},
        "command": "server -dev -dev-listen-address=0.0.0.0:8200"
    },
    "nginx": {
        "image": "nginx:latest",
        "ports": {"8080/tcp": 8080},  # Acceso en http://localhost:8080
    }
}
```

Ahora, al ejecutar make dev, también se levantará un contenedor de nginx en http://localhost:8080.