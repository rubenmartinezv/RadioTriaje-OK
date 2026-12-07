# Guía de despliegue · RadioTriaje-AI

## Opción A · Local con un comando (la usada en la demo)
```bash
./run.sh
```
Crea `.venv`, instala `environment/requirements-dev.txt`, copia `.env.example` a `.env` y arranca Uvicorn en el puerto 8000.

## Opción B · Docker
```bash
docker compose up --build -d
docker compose logs -f
```
- La imagen usa `python:3.12-slim` y PyTorch para CPU (no necesita GPU).
- Los datos (BD, imágenes y logs) se guardan en el volumen `radiotriaje_datos`.
- Lleva *healthcheck* contra `/api/health`.

## Opción C · Servidor o nube (no realizado, solo documentado)
La imagen Docker se puede desplegar sin cambios en cualquier máquina virtual con Docker (p. ej. una instancia de 2 vCPU y 4 GB de RAM).

| Proveedor | Servicio | Coste orientativo |
|---|---|---|
| Hetzner | CX22 (2 vCPU, 4 GB) | ≈ 4–5 €/mes |
| AWS | EC2 t3.medium | ≈ 30 €/mes |
| Google Cloud | Cloud Run (2 GB RAM) | Pago por uso; bajo con poco tráfico |

**Por qué no se ha desplegado públicamente:**
1. **Datos sanitarios**: un despliegue real exige un entorno hospitalario controlado (RGPD, ENS, red interna) y no una URL pública.
2. **Recursos**: PyTorch y el modelo necesitan unos 1,5 GB de RAM, más de lo que dan los planes gratuitos (Render, Railway…).
3. **Alcance académico**: la entrega pide un producto reproducible en local, y con Docker ya es portable a cualquier servidor.

Pasos previos para producción: HTTPS con un proxy inverso (Nginx o Caddy), autenticación de usuarios, copias de seguridad de la BD y validación clínica del modelo.
