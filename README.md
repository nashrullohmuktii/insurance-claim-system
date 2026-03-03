# 🛡️ ClaimGuard — Insurance Claim Approval System

A full-stack insurance claim management system with a role-based approval workflow.

## Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | FastAPI, Beanie (ODM), Motor, MongoDB |
| **Auth** | JWT (python-jose) + bcrypt (passlib) |
| **Frontend** | NuxtJS 3, Pinia, TailwindCSS, Vuetify 3 |
| **Container** | Docker, docker-compose |
| **Testing** | pytest, pytest-asyncio |

---

## 👥 User Roles

| Role | Capabilities |
|---|---|
| **User** | Create claims, view own claims, submit draft claims |
| **Verifier** | View submitted claims, mark as reviewed |
| **Approver** | View reviewed claims, approve or reject |

## 📋 Claim Lifecycle

```
draft → submitted → reviewed → approved
                              ↘ rejected
```

---

## 🚀 Quick Start (Docker)

```bash
# 1. Clone the project
cd insurance-claim-system

# 2. (Optional) Set a strong JWT secret
export JWT_SECRET_KEY="your-super-secret-key-here"

# 3. Build and start all services
docker-compose up --build

# 4. Access the application
#    Frontend:     http://localhost:3000
#    Backend API:  http://localhost:8000
#    Swagger Docs: http://localhost:8000/docs
```

---

## 🛠️ Local Development

### Backend

```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -e ".[dev]"

# Copy environment config
cp .env.example .env
# Edit .env to point MONGODB_URL to your local MongoDB

# Run development server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Copy environment config
cp .env.example .env
# Set NUXT_PUBLIC_API_BASE=http://localhost:8000

# Run development server
npm run dev
```

---

## 🧪 Running Tests

```bash
cd backend

# Install dev dependencies
pip install -e ".[dev]"

# Run all tests
pytest tests/ -v --asyncio-mode=auto

# Run only unit tests
pytest tests/unit/ -v

# Run only integration tests
pytest tests/integration/ -v
```

---

## 📁 Project Structure

```
insurance-claim-system/
├── backend/
│   ├── app/
│   │   ├── core/          # Config, DB, Security, Dependencies
│   │   ├── models/        # Beanie documents + Pydantic schemas
│   │   ├── repositories/  # Data access layer (+ optimistic locking)
│   │   ├── services/      # Business logic
│   │   └── routers/       # FastAPI route handlers
│   └── tests/
│       ├── unit/          # Service-level unit tests
│       └── integration/   # API-level integration tests
├── frontend/
│   ├── assets/css/        # Global styles (dark theme, Vuetify overrides)
│   ├── components/        # Reusable Vue components
│   ├── composables/       # useApi (Axios + JWT interceptor)
│   ├── layouts/           # Default (with Navbar) + Auth
│   ├── middleware/        # auth.ts + role.ts guards
│   ├── pages/             # Login, Register, Dashboards, Claim Detail
│   ├── plugins/           # Vuetify initialization
│   ├── stores/            # Pinia: authStore + claimStore
│   └── types/             # TypeScript interfaces
└── docker-compose.yml
```

---

## ⚡ Technical Highlights

### Race Condition Prevention (Backend)
Status transitions use **optimistic locking** — MongoDB `findOneAndUpdate` with a filter on both `status` and `version` fields. If a concurrent request already changed the document, the filter matches nothing and an HTTP `409 Conflict` is returned.

### Duplicate Submit Prevention (Frontend)
Each claim action is keyed by `${action}-${claimId}` in Pinia's `submittingActions` map. If a request is already in-flight for that key, subsequent clicks are silently ignored and the button is disabled.

### Activity Logging
Every status transition automatically creates an `ActivityLog` document with: actor info, before/after status, timestamp, and optional notes. The claim detail page shows these as a visual timeline.
