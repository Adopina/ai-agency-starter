# AI Agency Starter Kit — Master System Architecture

## 1. Purpose & Reuse Model
This repository (`ai-agency-starter`) is a multi-tenant foundation for custom B2B AI agents and SaaS applications.

- **80% Reusable Plumbing (KEEP UNTOUCHED):**
  - `apps/api/app/core/` (Auth, JWT validation, environment settings)
  - `apps/api/app/api/v1/stream.py` (SSE real-time streaming & HITL resume endpoints)
  - `apps/web/src/hooks/useAgentStream.ts` (Frontend SSE stream & interrupt state hook)
  - `apps/web/src/lib/` (Supabase client & authenticated API headers)
  - `supabase/migrations/001_multi_tenant_schema.sql` & `002_persistent_checkpoint.sql`
- **20% Domain Logic (CUSTOMIZE PER PROJECT):**
  1. New PostgreSQL tables in `supabase/migrations/003_<domain>.sql` (always include `org_id` + RLS).
  2. Domain tools in `apps/api/app/tools/<domain>_tools.py`.
  3. Multi-agent workflow & Human-in-the-Loop (HITL) gates in `apps/api/app/agents/custom_graph.py`.
  4. Domain approval UI & workspace views in `apps/web/src/components/hitl-card.tsx` and `apps/web/src/app/(dashboard)/[orgSlug]/`.

---

## 2. Exact Repository Directory Tree

    ai-agency-starter/
    ├── apps/
    │   ├── api/                                  # Python 3.12 + FastAPI + LangGraph Backend
    │   │   ├── app/
    │   │   │   ├── agents/
    │   │   │   │   ├── checkpointer.py           # AsyncPostgresSaver / MemorySaver lifecycle
    │   │   │   │   ├── custom_graph.py           # [CUSTOMIZE] Multi-agent nodes & interrupt_before gate
    │   │   │   │   └── state.py                  # TypedDict AgentState (messages, org_id, proposed_action)
    │   │   │   ├── api/
    │   │   │   │   └── v1/
    │   │   │   │       └── stream.py             # POST /stream (SSE) & POST /resume endpoints
    │   │   │   ├── core/
    │   │   │   │   ├── config.py                 # Pydantic BaseSettings environment loader
    │   │   │   │   └── security.py               # Supabase JWT verification + X-Org-Id guard
    │   │   │   ├── tools/                        # [CUSTOMIZE] Domain Python / FastMCP tool functions
    │   │   │   │   └── __init__.py
    │   │   │   └── main.py                       # FastAPI entrypoint, CORS, /health
    │   │   ├── .env                              # Local backend secrets (gitignored)
    │   │   ├── Dockerfile
    │   │   ├── pyproject.toml                    # Pinned core Python dependencies
    │   │   └── requirements.txt                  # Frozen lockfile (pip freeze)
    │   └── web/                                  # Next.js 16 + React 19 + Tailwind CSS v4 Frontend
    │       ├── src/
    │       │   ├── app/
    │       │   │   ├── (auth)/
    │       │   │   │   └── login/
    │       │   │   │       └── page.tsx          # Supabase Auth sign-in screen
    │       │   │   ├── (dashboard)/
    │       │   │   │   └── [orgSlug]/
    │       │   │   │       ├── approvals/        # Pending HITL approval queue
    │       │   │   │       └── chat/
    │       │   │   │           └── page.tsx      # Multi-Agent Command Center
    │       │   │   ├── globals.css
    │       │   │   ├── layout.tsx
    │       │   │   └── page.tsx
    │       │   ├── components/
    │       │   │   ├── hitl-card.tsx             # [CUSTOMIZE] Human Approve/Edit/Reject card
    │       │   │   └── stream-view.tsx           # Prompt input & live SSE output UI
    │       │   ├── hooks/
    │       │   │   └── useAgentStream.ts         # SSE ReadableStream parser & interrupt state
    │       │   └── lib/
    │       │       ├── api.ts                    # Authenticated fetch wrapper (Bearer JWT + X-Org-Id)
    │       │       └── supabase.ts               # Browser Supabase SSR client
    │       ├── .env.local                        # Local frontend secrets (gitignored)
    │       ├── AGENTS.md
    │       ├── Dockerfile
    │       ├── next-env.d.ts
    │       ├── package.json
    │       ├── package-lock.json
    │       ├── postcss.config.mjs
    │       └── tsconfig.json
    ├── supabase/
    │   └── migrations/
    │       ├── 001_multi_tenant_schema.sql       # Organizations, members & Row-Level Security (RLS)
    │       └── 002_persistent_checkpoint.sql     # LangGraph thread checkpoints & audit tables
    ├── ARCHITECTURE.md
    ├── SIMPLE_GUIDE.md
    ├── docker-compose.yml
    └── starter_kit_commands_setup_reference.md

---

## 3. End-to-End Request & HITL Data Flow

1. **Frontend Request (`apps/web/src/lib/api.ts` & `useAgentStream.ts`):**
   - Attaches `Authorization: Bearer <token>` and `X-Org-Id: <orgSlug>`.
   - Opens a `POST /api/v1/stream` connection via `fetch` `ReadableStream`.
2. **Backend Security Gate (`apps/api/app/core/security.py`):**
   - Validates the JWT signature against `SUPABASE_JWT_SECRET` and extracts `user_id` and `org_id`.
3. **LangGraph Execution & Checkpoint (`apps/api/app/agents/custom_graph.py`):**
   - Runs domain reasoning and read-only tools scoped by `org_id`.
   - Saves execution state to PostgreSQL (`thread_id` + `org_id`).
   - Pauses before mutating actions via `interrupt_before=["approval_gate"]` and emits an SSE `interrupt` payload.
4. **Human-in-the-Loop Approval (`apps/web/src/components/hitl-card.tsx`):**
   - Renders the drafted action payload for human inspection or inline editing.
   - Clicking **Approve & Run** sends `POST /api/v1/resume` with `decision="approve"` and any edited `overrides`.
   - LangGraph resumes from the saved checkpoint and executes the final write action.

---

## 4. Coding & Architecture Rules for IDE Agents

- **Frontend (`apps/web`):**
  - Always include `"use client";` at the top of components using React hooks or DOM events.
  - Use `SyntheticEvent<HTMLFormElement>` instead of deprecated `React.FormEvent`.
  - Use Tailwind CSS v4 utilities (`@import "tailwindcss";` in `globals.css`).
  - Route all backend requests through `src/lib/api.ts`.
- **Backend (`apps/api`):**
  - Protect every route with `Depends(get_current_user)` and pass `org_id` into all database queries and tools.
  - Route all side-effect actions (bookings, emails, payments, database mutations) through `interrupt_before=["approval_gate"]`.
- **Database (`supabase`):**
  - Every new table in `003_*.sql` must include `org_id UUID NOT NULL REFERENCES organizations(id)` and Row-Level Security policies matching `001_multi_tenant_schema.sql`.
- **Hardware & Dependency Discipline (8 GB RAM):**
  - Keep dependencies minimal; never install heavy local ML models.
  - Pin every added Python package in `apps/api/requirements.txt` (`pip freeze > requirements.txt`) and every frontend package in `apps/web/package.json`