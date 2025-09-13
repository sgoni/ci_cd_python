import os

def main():
    print("🚀 Bienvenido a tu primer script CI/CD en Python!")
    # Simulamos leer una variable de entorno
    entorno = os.getenv("ENTORNO", "desarrollo")
    print(f"Ejecutando en entorno: {entorno}")

if __name__ == "__main__":
    main()
