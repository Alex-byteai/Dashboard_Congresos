# Portal de Integridad Científica

Aplicación web institucional del Instituto de Investigación Científica (IDIC) de la Universidad de Lima para apoyar la selección y evaluación de congresos científicos y revistas académicas.

El proyecto reúne dos consultas principales:

- Congresos científicos: eventos académicos, fechas límite, modalidad, país, clasificación por líneas de investigación y criterios de integridad.
- Revistas científicas: catálogo evaluado, política de cargos por publicación, cuartiles Scopus, disciplinas, líneas ULima e indicios de prácticas editoriales no idóneas.

La información se presenta con carácter orientador y no reemplaza la evaluación académica ni la responsabilidad del equipo investigador.

## Contenido

- [Arquitectura](#arquitectura)
- [Tecnologías](#tecnologías)
- [Requisitos](#requisitos)
- [Inicio local](#inicio-local)
- [Configuración de datos](#configuración-de-datos)
- [Actualización de datos](#actualización-de-datos)
- [Automatización de alertas](#automatización-de-alertas)
- [Variables de entorno](#variables-de-entorno)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Taxonomía de investigación](#taxonomía-de-investigación)
- [Compilación y despliegue](#compilación-y-despliegue)
- [Solución de problemas](#solución-de-problemas)
- [Seguridad y mantenimiento](#seguridad-y-mantenimiento)

## Arquitectura

El sistema utiliza una arquitectura sencilla basada en una aplicación React estática y scripts Python de procesamiento.

```text
Google Sheets
     |
     | gspread / cuenta de servicio
     v
Scripts Python
     |
     | clasificación y normalización
     v
frontend/public/*.json
     |
     | fetch desde el navegador
     v
Aplicación React + Vite
     |
     v
Render u otro hosting estático
```

No existe una API o servidor backend activo en la aplicación web. El frontend consume archivos JSON publicados dentro de `frontend/public/`, mientras que los scripts Python se ejecutan de forma periódica o manual para generar esas fuentes.

### Flujo de datos

1. `process_congresos.py` lee la hoja de congresos desde Google Sheets.
2. `clasificador_congresos.py` relaciona las temáticas de cada evento con la taxonomía ULima.
3. `process_revistas.py` lee la hoja de revistas y consulta o normaliza la información asociada a Scopus.
4. Los scripts generan `congresses.json`, `revistas.json` y `revistas_observadas.json`.
5. `core/services/data.js` carga los archivos mediante `fetch` y mantiene una caché en memoria.
6. Los módulos React muestran, filtran y combinan esa información con la fecha actual del navegador.

Las fechas de vencimiento, estados de convocatoria y urgencias se calculan en el frontend. Por esta razón, no es necesario regenerar los datos para actualizar estados diarios mientras el JSON conserve las fechas fuente.

## Tecnologías

Frontend:

- React 18
- Vite 5
- JavaScript ES modules
- Phosphor Icons
- CSS institucional personalizado
- Google Analytics mediante `gtag`

Procesamiento de datos:

- Python 3
- pandas
- openpyxl
- gspread
- requests
- python-dateutil
- python-dotenv

Infraestructura y operación:

- Google Sheets como fuente editable
- Google Cloud mediante una cuenta de servicio
- Archivos JSON como capa de publicación
- Render o cualquier hosting compatible con sitios estáticos
- Gmail SMTP opcional para notificaciones de vencimiento

## Requisitos

Para ejecutar el frontend:

- Node.js 18 o superior
- npm

Para regenerar los datos:

- Python 3.10 o superior
- Acceso a Internet
- Credencial de cuenta de servicio de Google en `backend/key/google_key.json`
- Permisos de la cuenta de servicio sobre las hojas configuradas en los scripts

El proyecto puede ejecutarse en Windows, Linux o macOS.

## Inicio local

### 1. Clonar el repositorio

```bash
git clone https://github.com/Alex-byteai/Dashboard_Congresos.git
cd Dashboard_Congresos
```

### 2. Instalar dependencias del frontend

Desde PowerShell:

```powershell
cd frontend
npm install
npm run dev
```

La aplicación estará disponible en `http://localhost:3000`. El puerto está definido en `frontend/vite.config.js`.

Comandos adicionales:

```powershell
npm run build
npm run preview
```

`npm run build` genera la versión de producción en `frontend/dist/`. `npm run preview` sirve esa compilación de manera local.

### 3. Ejecutar sin regenerar datos

Los archivos JSON versionados en `frontend/public/` permiten iniciar el dashboard inmediatamente. La instalación de Python solo es necesaria para actualizar las fuentes o ejecutar las automatizaciones.

## Configuración de datos

Las fuentes públicas consumidas por el navegador son:

| Archivo | Contenido | Generador |
|---|---|---|
| `frontend/public/congresses.json` | Congreso, fechas, ubicación, modalidad y evaluación de integridad | `backend/scripts/process_congresos.py` |
| `frontend/public/revistas.json` | Revistas vigentes y evaluadas, cuartiles, APC y clasificación ULima | `backend/scripts/process_revistas.py` |
| `frontend/public/revistas_observadas.json` | Revistas con indicios de malas prácticas | `backend/scripts/process_revistas.py` |

La estructura JSON debe conservar las claves que esperan los componentes. Los campos principales son los siguientes:

`congresses.json` contiene metadata, taxonomía y un arreglo `congresses`. Cada registro incluye nombre, disciplina, líneas, sublíneas, fechas, país, modalidad, enlace y objeto `integridad`.

`revistas.json` contiene metadata, taxonomía, un arreglo `revistas` y facetas de publicación, tipos, disciplinas y líneas.

`revistas_observadas.json` contiene un arreglo `revistas_observadas` con nombre, ISSN, E-ISSN, enlace del informe y conclusión.

### Credencial de Google

Coloque la clave de cuenta de servicio en:

```text
backend/key/google_key.json
```

La carpeta `backend/key/` está excluida por `.gitignore` y no debe versionarse. También debe compartir acceso con la cuenta de servicio a las hojas de cálculo configuradas en los scripts.

Instale las dependencias de Python:

```powershell
py -m pip install -r backend/requirements.txt
```

En entornos sin el comando `py`, utilice `python`.

## Actualización de datos

Ejecute cada proceso desde la raíz del repositorio:

```powershell
py backend/scripts/process_congresos.py
py backend/scripts/process_revistas.py
```

Los scripts escriben directamente en `frontend/public/`.

En Linux o macOS puede utilizar:

```bash
./update_data.sh
```

Este archivo verifica si pandas está instalado, instala las dependencias si fuera necesario y ejecuta ambos procesadores.

En Windows puede ejecutar:

```text
backend\automation\run_automation.bat
```

La automatización procesa congresos y revistas y, después, ejecuta la revisión de vencimientos.

## Automatización de alertas

`backend/automation/alert_vencimientos.py` calcula el vencimiento de cada informe sumando tres meses a su fecha de emisión. Envía una alerta cuando faltan 30 días o menos, incluido el estado vencido.

La automatización requiere credenciales SMTP:

```text
backend/config/.env
```

Use `backend/config/.env.example` como plantilla:

```text
ALERT_EMAIL=correo_remitente@gmail.com
ALERT_PASSWORD=contraseña_de_aplicación
ALERT_RECEIVERS=destinatario1@ejemplo.com,destinatario2@ejemplo.com
```

El script utiliza Gmail mediante SMTP SSL en el puerto 465. Para cuentas de Gmail debe emplearse una contraseña de aplicación habilitada por el proveedor, no necesariamente la contraseña principal.

Ejecute la revisión individualmente:

```powershell
py backend/automation/alert_vencimientos.py
```

## Variables de entorno

Variables usadas por el proyecto:

| Variable | Ubicación | Uso |
|---|---|---|
| `ALERT_EMAIL` | `backend/config/.env` | Cuenta remitente de alertas |
| `ALERT_PASSWORD` | `backend/config/.env` | Contraseña o credencial de aplicación SMTP |
| `ALERT_RECEIVERS` | `backend/config/.env` | Destinatarios separados por comas |
| `VITE_ANALYTICS_URL` | Entorno de compilación del frontend | URL opcional del receptor de eventos |

Si `VITE_ANALYTICS_URL` no está definida, no se envían eventos al servicio externo. El analizador propio usa `POST` a `<VITE_ANALYTICS_URL>/collect` cuando está configurado.

Las credenciales de Google, las variables de correo y los archivos `.env` deben mantenerse fuera del control de versiones.

## Estructura del proyecto

```text
Dashboard_Congresos/
├── frontend/
│   ├── public/
│   │   ├── congresses.json
│   │   ├── revistas.json
│   │   └── revistas_observadas.json
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   ├── core/
│   │   │   ├── components/
│   │   │   └── services/
│   │   ├── modules/
│   │   │   ├── congresos/
│   │   │   └── revistas/
│   │   └── shared/
│   │       ├── components/
│   │       ├── hooks/
│   │       ├── constants.js
│   │       ├── taxonomy.js
│   │       └── lineas_investigacion.json
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── backend/
│   ├── automation/
│   ├── config/
│   ├── key/
│   ├── scripts/
│   └── requirements.txt
├── crear_presentacion_dashboard.py
├── presentacion_dashboard_congresos.pptx
├── update_data.sh
└── README.md
```

### Responsabilidades principales

`App.jsx` administra el selector de módulos y la navegación interna. `ModuleSelector.jsx` presenta el inicio, los indicadores y las herramientas institucionales.

Los módulos de congresos y revistas contienen sus filtros, listados, modales, utilidades de fecha y componentes específicos.

`core/services/data.js` carga los JSON públicos y reutiliza solicitudes en caché. `core/services/analytics.js` encapsula el envío opcional de eventos.

`shared/` contiene componentes, constantes y taxonomías compartidas por ambos módulos. `useCatalogFilters` concentra el estado reutilizable de filtros.

## Taxonomía de investigación

La taxonomía institucional está centralizada en:

- `frontend/src/shared/lineas_investigacion.json`
- `backend/scripts/taxonomia_ulima.py`
- `frontend/src/shared/taxonomy.js`

Incluye nueve líneas prioritarias ULima y sus sublíneas. La clasificación usa códigos con el formato `línea.sublínea`, por ejemplo `3.3`.

### Congresos

`clasificador_congresos.py` examina el campo de temáticas y busca descriptores asociados a cada sublínea.

Una temática puede relacionarse con varias sublíneas. Una línea se conserva si alcanza al menos el 8 % de las temáticas reconocidas en el evento. Los scripts muestran al finalizar:

- congresos sin línea;
- temáticas que no pudieron clasificarse;
- distribución de países y modalidades.

Si una temática válida no se reconoce, agregue su descriptor a `DESCRIPTORES` en `clasificador_congresos.py`.

### Revistas

`process_revistas.py` utiliza las subáreas ASJC de Scopus para asignar códigos ULima.

- `AREA_TO_SUBLINEAS` define el mapeo general por categoría.
- `SCOPUS_TO_SUBLINEAS` reemplaza o amplía el mapeo para subáreas específicas.
- `CLASIFICACION_MANUAL` permite asignar manualmente una revista sin equivalente Scopus.
- Las subáreas sin correspondencia pueden dejar vacía la clasificación de una revista.

### Carreras

La asociación entre carreras y líneas prioritarias se mantiene en `CAREERS`, dentro de `frontend/src/shared/taxonomy.js`.

Después de cambiar la taxonomía, vuelva a ejecutar ambos procesadores para actualizar los JSON publicados.

## Compilación y despliegue

### Compilación local

```powershell
cd frontend
npm install
npm run build
```

La salida queda en `frontend/dist/` y puede alojarse en cualquier servicio de archivos estáticos.

### Render

Configure el servicio web estático con:

| Campo | Valor |
|---|---|
| Root Directory | `frontend` |
| Build Command | `npm install && npm run build` |
| Publish Directory | `dist` |
| Node.js | Versión 18 o superior |

Los archivos JSON publicados forman parte del repositorio y deben estar actualizados antes de desplegar.

Si se usa una variable `VITE_ANALYTICS_URL`, agréguela a las variables de entorno del proveedor de despliegue antes de generar la compilación.

## Solución de problemas

### El frontend no inicia

- Confirme que Node.js sea la versión 18 o superior.
- Elimine una instalación incompleta y vuelva a ejecutar `npm install`.
- Revise que el comando se ejecute dentro de `frontend/`.

### Los JSON no aparecen

- Compruebe que los tres archivos estén dentro de `frontend/public/`.
- Abra las herramientas de desarrollador y revise respuestas HTTP de `/congresses.json`, `/revistas.json` y `/revistas_observadas.json`.
- `core/services/data.js` elimina solicitudes fallidas de su caché para permitir un reintento posterior.

### El procesador de Google Sheets falla

- Verifique que `backend/key/google_key.json` exista.
- Compruebe que la cuenta de servicio tenga acceso a las hojas.
- Confirme que los nombres de las hojas coincidan con los usados por los scripts.
- Revise que las cabeceras de las columnas no hayan cambiado.

### No llegan correos de vencimiento

- Compruebe que exista `backend/config/.env`.
- Verifique `ALERT_EMAIL`, `ALERT_PASSWORD` y `ALERT_RECEIVERS`.
- Utilice una contraseña de aplicación de Gmail.
- Confirme que `revistas.json` contenga fechas válidas.
- Revise que el destinatario aparezca como una lista separada por comas.

### Los nombres o líneas no coinciden

- Compruebe el archivo `lineas_investigacion.json`.
- Valide los códigos usados en `taxonomy.js`, `taxonomia_ulima.py`, los descriptores y los mapeos Scopus.
- Los scripts pueden mostrar advertencias si encuentran códigos inexistentes.

## Seguridad y mantenimiento

Antes de cualquier sincronización con Git, confirme que no están incluidos:

- `backend/key/google_key.json`
- `backend/config/.env`
- carpetas `node_modules/` y `frontend/dist/`

Estas rutas están excluidas mediante `.gitignore`, pero las credenciales nunca deben pegarse en el código fuente ni compartirse mediante mensajes o capturas.

Para mantener el sistema:

1. Actualice los descriptores y mapeos cuando cambie la taxonomía.
2. Regenere los JSON después de corregir las fuentes.
3. Pruebe el dashboard con `npm run dev`.
4. Construya la versión final con `npm run build`.
5. Verifique los tres endpoints JSON en el entorno desplegado.
