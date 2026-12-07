# AI Agency Starter Kit — Master Commands & Runbook

A quick-reference cheat sheet for running, installing, and maintaining the **AI Agency Starter Kit** (`apps/api` + `apps/web`) on a lightweight local setup (8 GB RAM optimized, zero Docker required).

---

## 1. Daily Startup Commands (Run in 2 Separate Terminals)

### Terminal 1: Start Python Backend (`FastAPI` + `LangGraph`)
```cmd
cd C:\Users\rajee\base_structure\ai-agency-starter\apps\api
.venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```
* **API Health Check:** `http://127.0.0.1:8000/health`
* **Interactive API Docs (Swagger):** `http://127.0.0.1:8000/docs`

### Terminal 2: Start Next.js Frontend (`React` + `Tailwind`)
```cmd
cd C:\Users\rajee\base_structure\ai-agency-starter\apps\web
npm run dev
```
* **Live Workspace URL:** `http://localhost:3000/demo-org/chat`

---

## 2. One-Time Folder & Dependency Setup (For Cloning New Client Projects)

### Create Base Folder Structure
```cmd
mkdir ai-agency-starter && cd ai-agency-starter
mkdir apps\api\app\core apps\api\app\agents apps\api\app\api\v1 supabase\migrations
```

### Install Backend Dependencies (`apps/api`)
```cmd
cd apps\api
python -m venv .venv
.venv\Scripts\activate
pip install fastapi uvicorn[standard] langgraph langchain-core langchain-google-genai langgraph-checkpoint-postgres psycopg[binary,pool] pydantic-settings pyjwt
```

### Install Frontend Dependencies (`apps/web`)
```cmd
cd apps\web
npm install next@latest react@latest react-dom@latest @supabase/supabase-js @supabase/ssr lucide-react
npm install -D typescript @types/node @types/react @types/react-dom tailwindcss @tailwindcss/postcss postcss
```
*(Note: If `npm install` shows a React 19 peer dependency conflict, run `npm install --legacy-peer-deps`.)*

---

## 3. Environment File Templates

### Backend Environment (`apps/api/.env`)
```env
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_JWT_SECRET=your-supabase-jwt-secret
DATABASE_URL=postgresql://postgres:password@db.your-project-id.supabase.co:5432/postgres
GEMINI_API_KEY=your-gemini-api-key
OPENAI_API_KEY=
ALLOWED_ORIGINS=["http://localhost:3000"]
```

### Frontend Environment (`apps/web/.env.local`)
```env
NEXT_PUBLIC_SUPABASE_URL=https://your-project-id.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-supabase-anon-key
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

---

## 4. Useful Maintenance & Debugging Commands

| Task | Command | Run From |
| :--- | :--- | :--- |
| **Save Python dependencies** | `pip freeze > requirements.txt` | `apps\api` (with `.venv` active) |
| **Install from requirements** | `pip install -r requirements.txt` | `apps\api` (with `.venv` active) |
| **Check TypeScript errors** | `npx tsc --noEmit` | `apps\web` |
| **Build frontend for production** | `npm run build` | `apps\web` |
| **Stop running server** | Press `Ctrl + C` in terminal | Any active server terminal |

---

## 5. 8 GB RAM Laptop Performance Tips
* Keep **Docker Desktop closed** during local development; use **Supabase Cloud Free Tier** and **Gemini API Free Tier** instead of local containers.
* Never commit `.env`, `.env.local`, `.venv/`, or `node_modules/` to GitHub.