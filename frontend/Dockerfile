# ══════════════════════════════════════════════════════════════
# frontend/Dockerfile
# Sirve los archivos estáticos del frontend con nginx.
# ══════════════════════════════════════════════════════════════

FROM nginx:alpine

# Copiar los archivos estáticos al directorio que nginx sirve
COPY . /usr/share/nginx/html

EXPOSE 80
