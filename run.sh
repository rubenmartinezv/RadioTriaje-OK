#!/usr/bin/env bash
# RadioTriaje-AI · arranque con un solo comando:  ./run.sh
#   ./run.sh          instala dependencias (la primera vez) y arranca la aplicación
#   ./run.sh test     ejecuta los tests
set -euo pipefail
cd "$(dirname "$0")"

# PyTorch necesita Python 3.10-3.13: buscamos una versión compatible
if [ -z "${PYTHON:-}" ]; then
  for candidato in python3.12 python3.11 python3.13 python3.10 python3; do
    if command -v "$candidato" >/dev/null 2>&1; then PYTHON="$candidato"; break; fi
  done
fi
VERSION=$("$PYTHON" -c 'import sys; print(f"{sys.version_info[0]}.{sys.version_info[1]}")')
case "$VERSION" in
  3.10|3.11|3.12|3.13) ;;
  *) echo "✖ Tienes Python $VERSION y PyTorch necesita Python 3.10-3.13."
     echo "  Instala Python 3.12 desde https://www.python.org/downloads/ y vuelve a ejecutar."
     exit 1 ;;
esac
if [ ! -d .venv ]; then
  echo "▶ Usando $PYTHON (Python $VERSION)"
  echo "▶ Creando entorno virtual (.venv)…"
  "$PYTHON" -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate

if [ ! -f .venv/.instalado ] || [ environment/requirements-dev.txt -nt .venv/.instalado ] || [ environment/requirements.txt -nt .venv/.instalado ]; then
  echo "▶ Instalando dependencias (la primera vez tarda unos minutos)…"
  pip install --upgrade pip -q
  pip install -r environment/requirements-dev.txt -q
  touch .venv/.instalado
fi

[ -f .env ] || cp .env.example .env
set -a; source .env; set +a

if [ "${1:-}" = "test" ]; then
  python -m pytest
  exit 0
fi

MODELO="${RT_MODEL_PATH:-models/radiotriaje_densenet121.pt}"
if [ ! -f "$MODELO" ]; then
  echo "⚠ No se encuentra el modelo en $MODELO."
  echo "  Descárgalo de https://github.com/rubenmartinezv/RadioTriaje-OK/releases y cópialo en models/"
  echo "  (o entrena con src/training/RadioTriaje_Entrenamiento_Colab.ipynb)."
  echo "  La web arrancará, pero no podrá analizar imágenes."
fi

PORT="${RT_PORT:-8000}"
echo "▶ RadioTriaje-AI en http://localhost:${PORT}  (Ctrl+C para parar)"
( sleep 3; command -v open >/dev/null && open "http://localhost:${PORT}" ) >/dev/null 2>&1 &
exec uvicorn src.backend.main:app --host 0.0.0.0 --port "$PORT"
