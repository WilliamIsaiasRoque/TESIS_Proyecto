# ══════════════════════════════════════════════════════════════
# backend/Dockerfile
# Imagen del backend FastAPI del CC Auditor.
# ══════════════════════════════════════════════════════════════

FROM python:3.11-slim

WORKDIR /app

# Copiar e instalar dependencias primero (aprovecha caché de Docker)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código del backend
COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
