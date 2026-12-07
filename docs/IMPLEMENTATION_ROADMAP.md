# AI Agency Starter — Implementation Roadmap

## Product definition

AI Agency Starter supports two connected outcomes:

1. **Agency Operations Platform** — internal tools for managing clients, projects, approved requirements, tasks, delivery and deployment records.
2. **Reusable Development Foundation** — common infrastructure and optional solution modules used to create independent client applications.

It is not an AI-agent-only framework and it is not a shared SaaS deployment for all clients.

## Locked architecture decisions

- Client applications are deployed independently.
- Each client deployment has its own application environment, credentials and database project by default.
- Client-facing users access their own application.
- Agency staff use a separate internal operations application.
- Agency support access to a client environment is explicit, scoped and audited.
- AI capabilities are optional. A conventional web application must not need LangGraph.
- Existing FastAPI, Next.js, Supabase and LangGraph components are retained where they are sound.

## Target layers

1. **Agency Operations:** clients, projects, requirements, tasks, team assignments, delivery and deployment metadata.
2. **Shared Core:** configuration, authentication, authorization, API conventions, database utilities, logging and observability.
3. **AI Infrastructure:** model adapters, agent runtime, tool interfaces, RAG, workflow orchestration, streaming, checkpoints and human approvals.
4. **Solution Modules:** web, mobile, AI applications, agents, automation, data science, data engineering and integrations.
5. **Project Templates:** tested starting points that compose only the capabilities a project needs.
6. **Independent Client Deployments:** separately configured and operated applications.

## Implementation phases

### P0 — Stabilize existing core
- Review and correct JWT verification and development authentication behavior.
- Verify organization membership and authorization on every protected endpoint.
- Fix RLS policy recursion and test data isolation.
- Scope conversation and checkpoint access to authenticated ownership.
- Validate approval actions and prevent duplicate execution.
- Verify LangGraph checkpoint schema against the installed package.
- Improve SSE errors, cancellation and approval response handling.

### P0 — Define reusable project configuration
- Maintain a versioned project manifest.
- Require independent deployment mode.
- Make AI capabilities opt-in.
- Keep secrets out of YAML and source control.
- Validate manifests before project setup.

### P1 — Build agency operations
- Client records and project records.
- Requirement/PRD records and approval status.
- Tasks, milestones, owners and project status.
- Deployment inventory and environment references.
- Usage/cost reporting where providers expose reliable usage data.

### P1 — Modularize capabilities
- Shared contracts and provider interfaces.
- Optional AI runtime and integration adapters.
- Web, API, automation, data and mobile capability boundaries.
- Avoid forcing unused packages into every generated project.

### P2 — Templates and project initialization
- General web application.
- AI chatbot / RAG application.
- Agent workflow.
- Business automation.
- Machine learning service.
- API service.
- Project generator that creates a separate repository and environment configuration.

### P2 — Release readiness
- Unit, integration, security and end-to-end tests.
- CI checks and dependency management.
- Docker and deployment verification.
- Versioned starter releases and migration guidance.

## Release gates

Do not call the starter production-ready until:
- Invalid or expired tokens are rejected.
- Unauthorized organization and conversation access is rejected.
- RLS isolation tests pass.
- Approval actions are authorized and idempotent.
- Checkpoints survive API restarts when persistent storage is configured.
- SSE failures are surfaced without falsely completing an operation.
- A clean client project can be initialized and deployed independently.
- The agency operations application can track a client project through delivery.

## Repository change policy

- Work on feature branches; do not push experimental changes directly to main.
- Preserve working code and make small reviewable changes.
- Do not generate empty placeholder modules just to match the target tree.
- Update architecture documentation when implementation behavior changes.
- Require tests and review before merging core security changes.
