# AI Agency Starter — Architecture

## 1. Product purpose

AI Agency Starter is the internal operating and software-development foundation for an AI and software agency.

It supports two connected capabilities:

1. **Agency Operations Platform:** the agency's internal application for client records, projects, requirements, tasks, team assignments, delivery tracking and deployment inventory.
2. **Reusable Development Foundation:** shared infrastructure and optional solution modules used by developers to build web, mobile, AI, automation, data and API solutions for clients.

This is not an AI-agent-only product and is not a shared SaaS deployment for all clients.

## 2. Locked architecture decisions

- Every client application is independently deployed by default.
- Each client deployment has its own application environment, credentials and database project.
- Client users access their own client application.
- Agency staff use a separate internal operations application.
- Agency support access to client environments must be explicitly granted, scoped and audited.
- AI capabilities are optional. A conventional web application must not require LangGraph.
- Existing FastAPI, Next.js, Supabase and LangGraph code is retained where it is sound; migration is incremental.
- The starter repository is the source of reusable code. Client applications are created in separate repositories and do not automatically inherit future starter changes.

## 3. Target architecture layers

### Layer 1 — Agency Operations

Internal-only capabilities:
- Client profiles and contacts.
- Project records, proposals and scope.
- Requirements, PRDs and approval status.
- Tasks, milestones, owners and deadlines.
- Team assignments and project activity.
- Deployment inventory, environments and maintenance records.
- Usage and cost reporting where reliable provider data is available.

This application is separate from the client-facing applications. Do not expose internal agency records to client users by default.

### Layer 2 — Shared Core

Reusable infrastructure:
- Configuration and environment management.
- Authentication and authorization interfaces.
- API conventions and request/response contracts.
- Database access utilities and migrations.
- Logging, audit events and error handling.
- Health checks, observability and deployment utilities.

### Layer 3 — AI Infrastructure

Optional shared AI capabilities:
- Model-provider adapters.
- Agent runtime and tool interfaces.
- Retrieval-augmented generation (RAG).
- Workflow orchestration.
- Human-in-the-loop approvals.
- Streaming and checkpoint persistence.
- AI usage and cost instrumentation.

### Layer 4 — Solution Modules

Optional capabilities selected per project:
- Web applications.
- Mobile applications.
- AI-powered applications.
- AI agents and multi-agent workflows.
- Business process automation.
- Data science and machine learning.
- Data engineering.
- APIs and third-party integrations.

A project should include only the modules it needs.

### Layer 5 — Project Templates

Tested starting points assembled from the shared core and selected modules:
- General web application.
- AI chatbot / RAG application.
- Agent workflow.
- Business automation.
- Machine-learning service.
- API service.

### Layer 6 — Independent Client Deployments

Each client project receives its own:
- Source repository.
- Frontend and backend deployment.
- Database project and migrations.
- Environment variables and secrets.
- Authentication configuration.
- Monitoring and release lifecycle.

## 4. Current repository mapping

The repository currently contains:

- `apps/api`: FastAPI backend, authentication, LangGraph runtime and streaming endpoints.
- `apps/web`: Next.js frontend, chat, streaming and approval UI.
- `supabase/migrations`: organization membership and checkpoint-related SQL.
- `ARCHITECTURE.md` and `NEW_PROJECT_PLAYBOOK.md`: existing implementation documentation.
- `project/project.example.yaml`: new example manifest for independent client projects.
- `scripts/validate_project.py`: new project manifest validator.
- `tests/test_project_config.py`: initial manifest validation tests.
- `docs/IMPLEMENTATION_ROADMAP.md`: phased delivery plan.

The Agency Operations application, modular solution packages and project generator are target capabilities; they are not yet implemented. Do not treat planned directories as existing functionality.

## 5. Project manifest contract

Each generated client application should copy `project/project.example.yaml` to `project/project.yaml`.

The manifest describes:
- Project identity.
- Independent deployment mode and environment.
- Client-user and explicitly approved agency-support access.
- Security requirements.
- Enabled solution modules.
- Optional AI provider configuration.
- Integration identifiers.

Never put secrets, tokens, passwords or database URLs in YAML. Use environment variables or a secrets manager.

Validate the manifest before project initialization:

```bash
python scripts/validate_project.py
python -m unittest tests.test_project_config -v
```

## 6. Security and tenant boundaries

Independent client deployments are the primary isolation boundary. Organization/workspace isolation may still be used inside a single deployment when a client has multiple departments or workspaces.

Every protected API request must:
1. Authenticate the caller.
2. Resolve the requested organization/workspace.
3. Verify membership and role.
4. Authorize the requested operation.
5. Scope database queries and agent execution to the verified identity and organization.

A client-supplied organization header is a selector, not proof of membership. Conversation IDs and LangGraph thread IDs are not authorization credentials. Verify ownership before reading, streaming, listing or resuming checkpoints.

All mutating agent actions require server-side authorization, validated approval data and duplicate-execution protection. RLS policies must be tested for both allowed and denied access. Agency support access must not become an implicit global bypass.

## 7. Implementation order

1. Stabilize authentication, authorization, RLS and conversation ownership.
2. Verify LangGraph tool execution, checkpoint persistence and approval lifecycle.
3. Improve SSE handling and frontend approval synchronization.
4. Establish shared contracts, project configuration and integration interfaces.
5. Build the Agency Operations application.
6. Add optional solution modules and project templates.
7. Implement project generation, CI/CD and independent client deployment workflows.

## 8. Repository change policy

- Work on feature branches; do not experiment directly on `main`.
- Preserve existing functionality and make small reviewable changes.
- Do not create empty placeholder packages just to match a proposed folder tree.
- Update documentation whenever actual behavior changes.
- Run relevant tests and security checks before merging.
- Do not claim production readiness until the release gates in `docs/IMPLEMENTATION_ROADMAP.md` pass.
