# Manual de Usuario — CC Auditor Web
## Sistema de Auditoría de Complejidad Ciclomática (CC + CCE)
### Universidad Nacional de San Agustín — UNSA

---

## 1. ¿Qué cambió respecto a la versión de escritorio?

| Antes (v2 — Tkinter) | Ahora (v3 — Web) |
|---|---|
| Ventana de escritorio local | Backend + Frontend separados |
| Solo funciona en tu PC | Accesible desde cualquier navegador en la red |
| `python main.py` | `docker-compose up` |
| Un solo archivo Python | Backend (FastAPI) + Frontend (HTML/JS) |

El núcleo de análisis (lexer, method_detector, cc_calculator, cce_calculator, sei_classifier) **es exactamente el mismo código validado en la versión de escritorio** — solo se le agregó una capa de comunicación HTTP.

---

## 2. Estructura del proyecto

```
cc_auditor_web/
│
├── backend/                    ← Servidor Python (FastAPI)
│   ├── main.py                 ← Arranca el servidor
│   ├── routers/
│   │   └── analisis.py         ← Endpoints /api/analizar/...
│   ├── core/                   ← Lexers + method_detector (núcleo)
│   ├── analyzer/               ← cc_calculator + cce_calculator + sei_classifier
│   ├── utils/                  ← file_walker + language_detector
│   ├── requirements.txt        ← Dependencias Python
│   └── Dockerfile              ← Imagen Docker del backend
│
├── frontend/                   ← Interfaz web (HTML + CSS + JS puro)
│   ├── index.html              ← Página principal
│   ├── css/style.css           ← Estilos
│   ├── js/app.js               ← Lógica de subida y resultados
│   └── Dockerfile              ← Imagen Docker del frontend (nginx)
│
├── tests/                      ← Casos de prueba ya validados
│   ├── casos_java/
│   └── casos_python/
│
├── docker-compose.yml          ← Levanta todo con un solo comando
└── MANUAL_USUARIO.md           ← Este archivo
```

---

## 3. Requisitos

### Opción A — Con Docker (recomendado)
- **Docker Desktop** instalado (Windows/Mac/Linux)
- Nada más — Docker se encarga de todo lo demás

### Opción B — Sin Docker (manual)
- **Python 3.11+** con `pip`
- Un servidor web simple para el frontend (o abrir el HTML directo)

---

## 4. Cómo ejecutar — Opción A: Docker (recomendado)

```bash
# 1. Entrar a la carpeta del proyecto
cd cc_auditor_web

# 2. Levantar todo con un solo comando
docker-compose up --build

# 3. Abrir el navegador en:
http://localhost:8080
```

Eso es todo. Docker construye las imágenes del backend y frontend, y las levanta conectadas entre sí.

**Para detener el sistema:**
```bash
docker-compose down
```

---

## 5. Cómo ejecutar — Opción B: Sin Docker

### Paso 1 — Levantar el backend

```bash
cd cc_auditor_web/backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

El backend queda corriendo en `http://localhost:8000`.

Puedes verificar que funciona visitando:
```
http://localhost:8000/docs
```
Esto abre la documentación interactiva de Swagger generada automáticamente por FastAPI.

### Paso 2 — Abrir el frontend

Simplemente abre el archivo `frontend/index.html` directamente en tu navegador (doble clic), o sírvelo con un servidor simple:

```bash
cd cc_auditor_web/frontend
python3 -m http.server 8080
```

Luego abre:
```
http://localhost:8080
```

---

## 6. Cómo usar la interfaz

### Paso 1 — Seleccionar archivos
- **Opción 1:** Clic en "Seleccionar ZIP" y elige un archivo `.zip` con tu proyecto
- **Opción 2:** Clic en "Seleccionar archivos" y elige uno o varios archivos de código

### Paso 2 — Procesar
Clic en **"▶ PROCESAR"**. La barra de progreso se anima mientras el backend analiza los archivos.

### Paso 3 — Leer resultados
Los resultados aparecen con:
- CC (Complejidad Ciclomática clásica — Gill-Kemerer)
- CCE (Complejidad Ciclomática Extendida — métrica propia)
- Desglose de penalizaciones CCE por método
- Resumen por archivo y conclusión global del sistema

---

## 7. Endpoints del backend (referencia técnica)

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Información general del servicio |
| GET | `/api/salud` | Verifica que el backend está activo |
| POST | `/api/analizar/zip` | Recibe un ZIP y devuelve el análisis completo |
| POST | `/api/analizar/archivos` | Recibe uno o varios archivos individuales |
| GET | `/docs` | Documentación interactiva Swagger |

---

## 8. Solución de problemas

**"Error al conectar con el backend"**
→ Verifica que el backend esté corriendo en `http://localhost:8000`. Si usas Docker, revisa con `docker-compose ps` que el contenedor `cc_auditor_backend` esté "Up".

**El frontend no carga estilos**
→ Asegúrate de abrir `index.html` desde un servidor (no con doble clic directo) si usas rutas relativas con problemas de CORS en algunos navegadores.

**Puerto 8000 u 8080 ya en uso**
→ Cambia los puertos en `docker-compose.yml` (por ejemplo `"8001:8000"`) y actualiza `API_URL` en `frontend/js/app.js` si cambiaste el puerto del backend.

---

## 9. Diferencias en el cálculo — CC vs CCE

| Métrica | Fórmula | Rango Baja | Rango Inmanejable |
|---|---|---|---|
| CC (Gill-Kemerer) | instrucciones de control + 1 | 1-10 | 41+ |
| CCE (Extendida) | CC + 5 penalizaciones adicionales | 1-15 | 51+ |

Las 5 penalizaciones de CCE están documentadas en el archivo `Propuesta_Metrica_CCE.docx` de la tesis, con su respaldo bibliográfico correspondiente.

---

*Sistema desarrollado para tesis de Ingeniería de Sistemas y Software — UNSA, Arequipa.*
