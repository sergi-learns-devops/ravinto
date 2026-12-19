# 🌿 Ravinto

**Nutrición consciente** — App web de seguimiento calórico que transmite bienestar y cuidado personal.

![Stack](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![Stack](https://img.shields.io/badge/Next.js-000?style=flat&logo=next.js&logoColor=white)
![Stack](https://img.shields.io/badge/Tailwind-06B6D4?style=flat&logo=tailwindcss&logoColor=white)
![Stack](https://img.shields.io/badge/SQLite-003B57?style=flat&logo=sqlite&logoColor=white)

---

## ✨ Características

- 🔍 **Búsqueda inteligente** de alimentos (Open Food Facts — 3M+ productos)
- 📊 **Dashboard** con anillo de progreso calórico y macros
- 📱 **Responsive** — mobile-first con bottom nav, sidebar en desktop
- 🔐 **Autenticación JWT** con refresh token rotation
- 📈 **Historial** semanal/mensual con gráficos
- 🔥 **Racha** de días consecutivos registrando comidas
- ✏️ **Alimentos personalizados** — crea tus propias recetas
- 🌓 **Dark mode** preparado
- 🐳 **Docker** ready

---

## 🚀 Quick Start

### Requisitos
- Python 3.11+ 
- Node.js 18+

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Crear .env y generar un secreto real
cp ../.env.example .env
python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_urlsafe(64))"
# Sustituye la línea SECRET_KEY=CAMBIAME del .env por la salida anterior

# Aplicar migraciones (una sola vez)
alembic upgrade head

# Arrancar
uvicorn app.main:app --reload --port 8000
```

La API estará en http://localhost:8000. Swagger/OpenAPI está desactivado por defecto;
actívalo solo en desarrollo con `ENABLE_DOCS=true`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

La app estará en http://localhost:3000

### Docker (todo junto)

```bash
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(64))')"
docker-compose up --build
```

---

## 📁 Estructura

```
ravinto/
├── backend/              # FastAPI + SQLAlchemy
│   ├── app/
│   │   ├── auth/         # Register, login, JWT
│   │   ├── foods/        # CRUD + Open Food Facts
│   │   ├── meals/        # CRUD comidas diarias
│   │   ├── analytics/    # Estadísticas y rachas
│   │   └── common/       # Security, exceptions
│   ├── alembic/          # Migraciones DB
│   └── Dockerfile
├── frontend/             # Next.js 14 + Tailwind
│   └── src/
│       ├── app/          # Pages (App Router)
│       ├── components/   # UI design system
│       ├── hooks/        # useAuth, useMeals, useFoodSearch
│       ├── services/     # API client
│       └── stores/       # Zustand auth store
├── docker-compose.yml
└── DESIGN.md             # Documento de diseño completo
```

---

## 🔗 API Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/api/auth/register` | Crear cuenta |
| POST | `/api/auth/login` | Iniciar sesión |
| POST | `/api/auth/refresh` | Renovar token |
| GET | `/api/auth/me` | Perfil del usuario |
| GET | `/api/foods/search?q=` | Buscar alimentos |
| GET | `/api/foods/barcode/{code}` | Buscar por código de barras |
| POST | `/api/foods/` | Crear alimento custom |
| POST | `/api/meals/` | Registrar comida |
| GET | `/api/meals/daily?date=` | Resumen del día |
| GET | `/api/analytics/weekly` | Resumen semanal |
| GET | `/api/analytics/streak` | Racha actual |

---

## 🎨 Design System

- **Paleta:** Verde salvia (#5BB88A) + Melocotón (#FFA44A) + Lavanda (#A78BFA)
- **Tipografías:** Plus Jakarta Sans (headings) + Inter (body) + DM Mono (números)
- **Filosofía:** Bienestar, no restricción. Mensajes positivos.

---

## 🗺️ Roadmap

### Fase 1 — MVP Pulido (actual → semana 2)

- [x] **PWA completa** — manifest.json + Service Worker para instalación en móvil y uso offline
- [x] **Escáner de código de barras** — Cámara del móvil con `html5-qrcode`
- [x] **Toggle dark/light mode** — Botón en perfil
- [ ] **Deploy** — Railway o Fly.io + dominio `ravinto.app`

### Fase 2 — Escala y Calidad (semana 3+)

- [ ] **Migración a PostgreSQL** — Para producción con datos de salud
- [ ] **Tests E2E** — Playwright (Chromium, Firefox, WebKit)
- [x] **CI** — GitHub Actions (lint → test → build)
- [x] **Multi-idioma** — i18n propio (CA/ES/EN)
- [ ] **Notificaciones push** — Recordatorios "¿Ya has registrado tu comida?"
- [x] **Rate limiting** — Limitador en memoria por IP real del cliente (login, registro, refresh, export)
- [ ] **Audit log** — Registro de accesos para cumplimiento GDPR

---

## 🏠 Despliegue en Homelab

Despliegue auto-alojado con Docker Compose.

### Requisitos
- Docker 20+ y Docker Compose v2
- Mínimo 1GB RAM disponible
- Puerto 3000 y 8000 libres

### Antes de desplegar (una sola vez, en GitHub)

1. Definí la variable de repositorio `NEXT_PUBLIC_API_URL` con la URL que usan los
   navegadores para llegar a la API: `http://TU_IP:8000`
   (Settings → Secrets and variables → Actions → Variables). Se incrusta en la imagen
   del frontend cuando CI la construye.
2. Si los paquetes de GHCR están privados (nacen así), creá un token de GitHub con
   permiso `read:packages`, o pasalos a públicos en GitHub → Packages.

### Despliegue paso a paso

```bash
# 1. Clonar el repositorio
git clone https://github.com/sergi-learns-devops/ravinto.git
cd ravinto

# 2. Crear el .env en la raíz (está en .gitignore: no se versiona)
cat > .env <<EOF
SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_urlsafe(64))')
HOMELAB_IP=192.168.1.50   # IP de tu servidor en la LAN
EOF

# 3. Iniciar sesión en GHCR (solo si los paquetes son privados)
echo "<TU_TOKEN_GHCR>" | docker login ghcr.io -u sergi-learns-devops --password-stdin

# 4. Traer las imágenes que construyó CI y arrancar
docker compose -f docker-compose.homelab.yml pull
docker compose -f docker-compose.homelab.yml up -d

# 5. Verificar
curl -fsS http://localhost:8000/api/health   # {"status":"healthy","app":"Ravinto",...}
# Abrir http://TU_IP:3000 desde la compu o el móvil
```

> Alternativa sin GHCR: compilar en el propio servidor con
> `docker compose -f docker-compose.homelab.yml up -d --build`
> (el frontend toma `HOMELAB_IP` del `.env` en el build).

### Acceso

| Servicio | URL |
|----------|-----|
| App (frontend) | `http://TU_IP:3000` |
| API docs (Swagger) | Solo si activas `ENABLE_DOCS=true` |
| Health check | `http://TU_IP:8000/api/health` |

### Imágenes publicadas por CI

En cada push a `main`, después de pasar tests, lint, typecheck y build, GitHub Actions
construye y publica las imágenes en GitHub Container Registry:

| Imagen | Contenido |
|--------|-----------|
| `ghcr.io/sergi-learns-devops/ravinto/backend:latest` | API FastAPI |
| `ghcr.io/sergi-learns-devops/ravinto/frontend:latest` | Frontend Next.js |

Ambas llevan además el tag `sha-<commit>`. En pull requests las imágenes se
construyen pero no se publican (solo validan que los Dockerfile sigan funcionando).

La URL de la API del frontend se incrusta en tiempo de build del frontend. Si usás
las imágenes publicadas, definí la variable de repositorio `NEXT_PUBLIC_API_URL`
(Settings → Secrets and variables → Actions → Variables) con `http://TU_IP:8000`.
Sin esa variable la imagen se construye apuntando a `http://localhost:8000`, que
solo sirve si el navegador corre en la misma máquina que la API.

> Los paquetes de GHCR nacen privados. En el servidor hacé `docker login ghcr.io`
> (usuario de GitHub + token con `read:packages`) o poné los paquetes en público
> desde GitHub → Packages, si no `docker compose pull` falla con error de auth.

### Actualizar y volver atrás

```bash
# Actualizar a la última imagen publicada (sin perder datos)
git pull
docker compose -f docker-compose.homelab.yml pull
docker compose -f docker-compose.homelab.yml up -d

# Rollback a un commit concreto: editá docker-compose.homelab.yml y cambiá
# :latest por :sha-<commit> en las dos imágenes, después:
docker compose -f docker-compose.homelab.yml pull
docker compose -f docker-compose.homelab.yml up -d
```

### Gestión

```bash
# Ver logs
docker compose -f docker-compose.homelab.yml logs -f

# Reiniciar
docker compose -f docker-compose.homelab.yml restart

# Parar
docker compose -f docker-compose.homelab.yml down

# Backup de la base de datos
docker cp ravinto-api:/app/data/ravinto.db ./backup_$(date +%Y%m%d).db
```

### Funciones incluidas

| Feature | Estado |
|---------|--------|
| Registro de comidas ilimitado | ✅ |
| Búsqueda Open Food Facts (3M+ productos) | ✅ |
| Escáner de código de barras (cámara) | ✅ |
| Dashboard con anillo calórico + macros | ✅ |
| Historial ilimitado (semanal/mensual) | ✅ |
| Objetivos por macros personalizados | ✅ |
| Cálculo BMR/TDEE automático | ✅ |
| Racha de días consecutivos | ✅ |
| Jardín semanal (gamificación) | ✅ |
| Exportar datos (CSV) | ✅ |
| Multi-idioma (CA/ES/EN) | ✅ |
| Dark mode | ✅ |
| PWA (instalar en móvil) | ✅ |
| Eliminar cuenta (GDPR) | ✅ |

### Configuración

Variables de entorno opcionales en `docker-compose.homelab.yml`:

| Variable | Default | Descripción |
|----------|---------|-------------|
| `HOMELAB_IP` | `localhost` | IP del servidor para acceso en red local |
| `CORS_ORIGINS` | `http://localhost:3000` | Orígenes permitidos, separados por coma; `*` no está permitido |
| `SECRET_KEY` | **Obligatoria** (sin default inseguro) | Clave para firmar JWT tokens |
| `ENABLE_DOCS` | `false` | Activa Swagger/OpenAPI |
| `REFRESH_COOKIE_SECURE` | `false` | Ponlo a `true` cuando uses HTTPS |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `15` | Duración del token de acceso |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Duración del refresh token |
| `TRUSTED_PROXIES` | `127.0.0.1,::1` | IPs de reverse proxy para confiar en `X-Forwarded-For` al rate-limitear |

### Notas

- Los datos se almacenan en un volumen Docker (`ravinto_data`). No se pierden al actualizar.
- El backend usa SQLite con WAL mode para lecturas concurrentes.
- Para exponer la app fuera de la red local, pon un reverse proxy con HTTPS y activa
  `REFRESH_COOKIE_SECURE=true` y `REFRESH_COOKIE_SAMESITE=none`.
- CORS usa una lista explícita de orígenes (`CORS_ORIGINS`); el backend rechaza `*`.
  En `docker-compose.homelab.yml` se configura como `http://${HOMELAB_IP:-localhost}:3000`.
  Si accedés por otro host o puerto (por ejemplo el dominio del reverse proxy), agregalo
  separado por comas: `CORS_ORIGINS=https://mi-dominio,http://192.168.1.50:3000`.
- La PWA funciona desde el navegador del móvil: accede a `http://TU_IP:3000` y "Añadir a pantalla de inicio".

---

## 🧪 Tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

---

## 📄 Licencia

Este proyecto está bajo la licencia [MIT](LICENSE).

Las imágenes de marca en `images/` (logos y capturas de diseño) no están cubiertas por la licencia MIT.
