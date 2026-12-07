# New Client Project Playbook — Clone, Customize & Launch SOP

> **Golden Rule:** Never build client features inside `ai-agency-starter`. Always clone it into a fresh project folder first, disconnect its Git history, and customize only the 20% domain layer.

---

## Phase 1: Clone & Initialize a Fresh Project (5 Minutes)

### Step 1: Clone the Master Template
Open Windows Command Prompt (`cmd`) inside `C:\Users\rajee\base_structure`:

**Option A — Clone from your Private GitHub Repo (Recommended):**

    cd C:\Users\rajee\base_structure
    git clone https://github.com/<your-github-username>/ai-agency-starter.git client-project-name
    cd client-project-name
    rmdir /S /Q .git
    git init

**Option B — Fast Local Copy (Offline):**

    cd C:\Users\rajee\base_structure
    xcopy ai-agency-starter client-project-name /E /I /H
    cd client-project-name
    rmdir /S /Q .git
    rmdir /S /Q apps\api\.venv 2>nul
    rmdir /S /Q apps\web\node_modules 2>nul
    git init

### Step 2: Set Up Backend & Frontend Environments
**Terminal 1 (Backend — `apps/api`):**

    cd apps\api
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env

**Terminal 2 (Frontend — `apps/web`):**

    cd apps\web
    npm install
    copy .env.example .env.local

### Step 3: Configure Keys & Base Database
1. Create a new Supabase project (or workspace `org_id`) for the client.
2. Fill in `apps/api/.env` (`SUPABASE_URL`, `SUPABASE_JWT_SECRET`, `DATABASE_URL`, `GEMINI_API_KEY`) and `apps/web/.env.local` (`NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY`).
3. Open Supabase **SQL Editor** and run:
   - `supabase/migrations/001_multi_tenant_schema.sql`
   - `supabase/migrations/002_persistent_checkpoint.sql`

---

## Phase 2: Understand What to Keep vs. What to Change

Your Starter Kit already handles 80% of the engineering. Only touch the files listed on the right:

| Layer | KEEP UNTOUCHED (Core Plumbing) | CHANGE / ADD FOR NEW PROJECT (20% Domain Logic) |
| :--- | :--- | :--- |
| **Database** | `001_multi_tenant_schema.sql`<br>`002_persistent_checkpoint.sql` | **`supabase/migrations/003_domain_schema.sql`**<br>Add client-specific tables (e.g., `rooms`, `bookings`, `invoices`) with `org_id` + RLS. |
| **Backend Tools** | `apps/api/app/core/security.py`<br>`apps/api/app/api/v1/stream.py` | **`apps/api/app/tools/<domain>_tools.py`**<br>Write Python functions to query/update the client's database, CRM, or APIs. |
| **AI Brain** | `apps/api/app/agents/checkpointer.py` | **`apps/api/app/agents/state.py` & `custom_graph.py`**<br>Change system prompts, bind domain tools, and set `interrupt_before` approval gates. |
| **Frontend UI** | `apps/web/src/hooks/useAgentStream.ts`<br>`apps/web/src/lib/api.ts` | **`apps/web/src/components/hitl-card.tsx` & `chat/page.tsx`**<br>Customize workspace title, theme, and human-friendly fields inside the approval card. |

---

## Phase 3: Step-by-Step Code Customization Process

### Step 1: Create Domain Database Tables (`supabase/migrations/003_domain_schema.sql`)
- Define the client's business tables.
- **Mandatory Rule:** Every table must include `org_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE` and Row-Level Security (RLS) policies so Tenant A never sees Tenant B's records.
- Run `003_domain_schema.sql` in the client's Supabase SQL Editor.

### Step 2: Build Domain Python Tools (`apps/api/app/tools/<domain>_tools.py`)
- Create typed Python functions for the client's operations (e.g., `check_availability()`, `fetch_customer_record()`, `create_draft_order()`).
- Always pass `org_id: str` as an explicit parameter into every tool so database queries filter strictly by `WHERE org_id = :org_id`.
- Split tools into two categories:
  - **Read Tools:** Safe to run automatically (searching records, checking inventory/rooms, calculating totals).
  - **Write / Mutating Tools:** Never execute directly without passing through the Human-in-the-Loop approval gate first.

### Step 3: Wire the Multi-Agent Workflow (`apps/api/app/agents/custom_graph.py`)
1. Update `AgentState` in `state.py` with any domain fields the UI needs to display (e.g., `booking_draft`, `invoice_summary`, `risk_score`).
2. Update the system prompt in `custom_graph.py` so the AI behaves like the client's domain specialist.
3. Route any mutating action to the `approval_gate` node and keep `interrupt_before=["approval_gate"]` enabled when compiling the graph.
4. Inside the post-approval execution node, read `state["decision"]` and `state["overrides"]` (any edits the human made on screen) before committing the final write action.

### Step 4: Customize the Approval Card & Workspace UI (`apps/web/src/components/hitl-card.tsx`)
- Replace the generic raw JSON editor in `hitl-card.tsx` with clean, labeled form inputs tailored to the client's workflow (e.g., Guest Name, Room Number, Check-in Date, Total Amount) so non-technical staff can review and edit values effortlessly before clicking **Approve & Run**.
- Update the workspace header and placeholder prompts inside `apps/web/src/app/(dashboard)/[orgSlug]/chat/page.tsx` and `stream-view.tsx`.

---

## Phase 4: Automate Step 1–4 With Antigravity IDE

Instead of writing all boilerplate manually, open the cloned `client-project-name` folder in **Antigravity IDE**, switch the right-hand panel to **Agent / Edit** mode, and paste this prompt:

    Read @ARCHITECTURE.md and @NEW_PROJECT_PLAYBOOK.md carefully.

    I have cloned this starter kit to build a new client application:
    - Project Name: [e.g., Hotel Concierge & Front-Desk System]
    - Target Users: [e.g., Receptionists, Front-Desk Managers]
    - Core Workflows:
      1. [e.g., Check room availability and rates by date]
      2. [e.g., Draft room reservations and checkout extensions]
      3. [e.g., Log housekeeping tasks]
    - Human-in-the-Loop (HITL) Approval Rules (MUST pause before executing):
      - [e.g., Confirming a reservation, applying discounts, or cancelling bookings]

    Do NOT modify core plumbing (security.py, stream.py, useAgentStream.ts, api.ts, 001_*, 002_*).
    Implement only the domain layer across:
    1. supabase/migrations/003_domain_schema.sql (with org_id + RLS)
    2. apps/api/app/tools/domain_tools.py
    3. apps/api/app/agents/state.py and custom_graph.py (with interrupt_before=["approval_gate"])
    4. apps/web/src/components/hitl-card.tsx and apps/web/src/app/(dashboard)/[orgSlug]/chat/page.tsx

---

## Phase 5: End-to-End Verification, Version Lock & Launch

1. **Run Both Servers Locally:**
   - Backend: `apps\api\.venv\Scripts\uvicorn app.main:app --reload --port 8000`
   - Frontend: `cd apps\web && npm run dev`
2. **Verify the 4-Point Checklist:**
   - [ ] User logs in via Supabase Auth (disable `NEXT_PUBLIC_DEV_BYPASS` before production).
   - [ ] AI streams responses live and calls domain read tools accurately.
   - [ ] Risky write actions pause and render the custom `hitl-card.tsx` approval UI.
   - [ ] Editing a field and clicking **Approve & Run** resumes execution and updates the database.
3. **Freeze Versions & Push to Client's Private Repo:**

    apps\api\.venv\Scripts\pip freeze > apps\api\requirements.txt
    git add .
    git commit -m "feat: complete client domain workflow and HITL UI"
    git remote add origin https://github.com/<your-github-username>/client-project-name.git
    git push -u origin main

4. **Deploy to Production:**
   - Deploy `apps/web` to **Vercel** (set Root Directory to `apps/web`).
   - Deploy `apps/api` to **Railway / Render / Cloud** using `apps/api/Dockerfile`.