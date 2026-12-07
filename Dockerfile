FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

# PyTorch versión CPU (imagen más ligera)
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu
COPY environment/requirements.txt environment/requirements.txt
RUN pip install --no-cache-dir -r environment/requirements.txt

COPY src/ src/
COPY models/ models/

# Usuario sin privilegios
RUN useradd -m app && mkdir -p /app/storage && chown -R app /app/storage
USER app

EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')" || exit 1
CMD ["uvicorn", "src.backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
