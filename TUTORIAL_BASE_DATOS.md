# Tutorial — Base de Datos PostgreSQL (Auditor CC/CCE)

Este documento explica la **capa de persistencia** que se integró al sistema: qué se agregó, cómo se desarrolló, cómo ejecutarla y cómo verificar los datos.

---

## 1. Qué se agregó y por qué PostgreSQL

Se incorporó una base de datos para persistir cada auditoría en tres tablas relacionadas. Se eligió **PostgreSQL** porque es un motor relacional real (a diferencia de SQLite, que es un archivo local) y porque tu sistema ya usa Docker Compose: Postgres entra como un servicio más del mismo `docker-compose up`, sin instalar nada a mano.

El acceso a datos usa **SQLAlchemy** (ORM). El motor es intercambiable: cambiando la variable `DATABASE_URL` el mismo código corre sobre PostgreSQL, SQLite o MySQL sin reescribir la lógica.

**El núcleo de análisis no se modificó.** La persistencia se engancha después de que `auditar()` calcula la complejidad.

---

## 2. Modelo relacional (3 tablas)

```
proyecto (1) ──< archivo (N) ──< detalle (N)
```

| Tabla    | Campos                                                                                             | Relación                         |
|----------|----------------------------------------------------------------------------------------------------|----------------------------------|
| proyecto | id_proyecto (PK), nombre, descripcion, path, fecha_analisis                                         | 1 proyecto → N archivos          |
| archivo  | id_archivo (PK), id_proyecto (FK), nombre, path, lenguaje                                           | 1 archivo → N detalles           |
| detalle  | id_detalle (PK), id_archivo (FK), nombre_metodo, linea_inicio, cc, cce, p_anidamiento, p_longitud, p_parametros, p_recursividad, nivel_cc, nivel_cce | 1 fila por método/función |

- **proyecto → archivo:** uno a muchos.
- **archivo → detalle:** uno a muchos (un archivo tiene muchos métodos, cada método es un registro de complejidad).

Integridad protegida con `ON DELETE CASCADE`: al borrar un proyecto se borran sus archivos y con ellos sus detalles, sin registros huérfanos.

> Nota de tipos: `cc` es entero, pero `cce` y las penalizaciones (`p_anidamiento`, `p_longitud`, `p_parametros`, `p_recursividad`) son **decimales (FLOAT)**, porque así los produce `cce_calculator.py` (p. ej. 0.5, 34.5).

---

## 3. Archivos nuevos y modificados

**Nuevos:**
- `backend/db/database.py` — conexión y sesión SQLAlchemy.
- `backend/db/models.py` — las 3 tablas y sus relaciones.
- `backend/db/repository.py` — guardar, consultar y eliminar auditorías.
- `backend/routers/consultas.py` — endpoints de historial.
- `frontend/historial.html` + `frontend/js/historial.js` — página de historial de análisis.
- `frontend/detalle.html` + `frontend/js/detalle.js` — página de detalle de un análisis.

**Modificados:**
- `backend/main.py` — crea las tablas al arrancar e incluye el router de consultas.
- `backend/routers/analisis.py` — tras analizar, persiste el resultado (en ambos endpoints, ZIP y archivos).
- `backend/requirements.txt` — se agregaron `sqlalchemy` y `psycopg2-binary`.
- `docker-compose.yml` — se agregó el servicio `db` (PostgreSQL) con healthcheck.
- `frontend/index.html` — se agregó la barra de navegación hacia el historial.
- `frontend/css/style.css` — estilos de navegación, tabla de historial y metadatos.

---

## 3.1. Interfaz de historial

El sistema incorpora dos páginas adicionales que permiten al usuario visualizar lo almacenado en la base de datos sin necesidad de consultar la API o psql directamente:

**`historial.html`** — Lista todos los proyectos analizados en una tabla con su ID, nombre, fecha de análisis y cantidad de archivos. Cada fila ofrece dos acciones: "Ver detalle" (abre la página de detalle) y "Eliminar" (borra el análisis previa confirmación del usuario).

**`detalle.html`** — Recibe el ID del proyecto por querystring (`detalle.html?id=1`) y muestra los metadatos del análisis junto con el desglose completo de métricas por método, incluyendo la descomposición de la CCE en sus cuatro componentes de penalización.

La eliminación desde el historial demuestra en la práctica el funcionamiento del `ON DELETE CASCADE`: al borrar un proyecto, sus archivos y todos los registros de detalle asociados se eliminan automáticamente, sin dejar registros huérfanos.

---

## 4. Cómo se desarrolló (para la tesis)

1. **Conexión** (`database.py`): se crea el `engine` apuntando a `DATABASE_URL`; un `sessionmaker` abre sesiones por request; `get_db()` es una dependencia de FastAPI que entrega y cierra la sesión.
2. **Modelos** (`models.py`): cada tabla es una clase que hereda de `Base`; las relaciones se declaran con `relationship()` y las claves foráneas con `ForeignKey(..., ondelete="CASCADE")`.
3. **Persistencia** (`repository.py`): `guardar_desde_auditor()` recibe la salida de `auditar()` e inserta proyecto → archivos → detalles en una sola transacción, usando `flush()` para obtener los IDs y un único `commit()` final (atomicidad).
4. **Creación de tablas**: `Base.metadata.create_all(bind=engine)` en `main.py`; para tres tablas no se necesita Alembic.
5. **Enganche**: en `/analizar/zip` y `/analizar/archivos` se llama a la persistencia después del análisis. Si guardar fallara, no rompe la respuesta: el análisis se devuelve igual y el error se anexa en `errores`.

---

## 5. Cómo ejecutar

```bash
cd cc_auditor_web
docker-compose up --build
```

Levanta tres contenedores: `cc_auditor_db` (PostgreSQL), `cc_auditor_backend` y `cc_auditor_frontend`. El backend espera a que Postgres esté sano antes de arrancar.

- Frontend: `http://127.0.0.1:8081`
- API + Swagger: `http://127.0.0.1:8000/docs`

Sube un ZIP y analiza como siempre; cada análisis se guarda solo y la respuesta ahora incluye `id_proyecto`.

---

## 6. Cómo verificar que los datos se guardaron

**Desde la interfaz web (lo más directo):**
Abre `http://127.0.0.1:8081` y haz clic en **"Historial de análisis"** en la barra superior. Verás la tabla de auditorías guardadas, con opción de ver el detalle de cada una o eliminarla.

**Desde la API:**
- `http://127.0.0.1:8000/api/proyectos` → lista de análisis
- `http://127.0.0.1:8000/api/proyectos/1` → detalle con archivos y métodos
- `DELETE http://127.0.0.1:8000/api/proyectos/1` → elimina un análisis (cascada)

**Con psql:**
```bash
docker exec -it cc_auditor_db psql -U cc_user -d cc_auditor
\dt
SELECT * FROM proyecto;
SELECT nombre_metodo, cc, cce, nivel_cce FROM detalle;
\q
```

> En Git Bash (MINGW64) prefija el comando con `winpty`, o usa `-i` en lugar de `-it`.

**Con cliente gráfico (DBeaver/pgAdmin):** host `127.0.0.1`, puerto `5432`, base `cc_auditor`, usuario `cc_user`, clave `cc_pass`.

**Demostrar el borrado en cascada (útil en la sustentación):**
1. En psql, cuenta los registros: `SELECT COUNT(*) FROM archivo;` y `SELECT COUNT(*) FROM detalle;`
2. En la página de historial, elimina un proyecto y confirma.
3. Vuelve a contar: los archivos y detalles de ese proyecto desaparecieron automáticamente, sin haberlos borrado manualmente.

---

## 7. Redacción sugerida para la tesis

> Se incorporó una capa de persistencia sobre PostgreSQL 16, gestionada mediante el ORM SQLAlchemy y desplegada como servicio contenerizado dentro de la misma orquestación Docker Compose. El modelo relacional consta de tres entidades —proyecto, archivo y detalle— vinculadas por relaciones de uno a muchos, con integridad referencial garantizada mediante restricciones de clave foránea y borrado en cascada. Cada auditoría persiste el proyecto analizado, sus archivos y las métricas de complejidad (CC clásica y CCE con sus cuatro componentes) a nivel de método, habilitando la consulta histórica de los resultados obtenidos.
