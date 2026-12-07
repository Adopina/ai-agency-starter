# New Client Project Playbook

## Purpose

Use this playbook after the client discovery, requirements, scope, PRD and technical architecture have been approved.

The starter is a reusable foundation, not a finished client application. Client-specific business logic belongs in a separate client repository.

## 1. Create an independent client repository

1. Create a new repository for the client application.
2. Clone or generate the approved starter release into the new working directory.
3. Preserve the starter version/tag in the client repository documentation.
4. Keep the client source repository and deployment credentials separate from other clients.
5. Do not copy agency-internal client records, credentials or operational data into the client application.

## 2. Configure the project

Copy:

    project/project.example.yaml

to:

    project/project.yaml

Set the project name and slug, deployment environment, enabled modules and approved access settings.

Important defaults:
- deployment mode is independent.
- client users are enabled only when the application requires client login.
- agency support access is disabled unless explicitly approved.
- AI is optional.
- secrets belong in environment variables or a secrets manager, never in the project manifest.

Validate:

    python scripts/validate_project.py

## 3. Choose only the required capabilities

| Client requirement | Capability |
| --- | --- |
| Business website or portal | Web application |
| Mobile application | Mobile application |
| Chat over company documents | AI application + RAG |
| Autonomous or tool-using assistant | AI agents |
| Repetitive business process | Automation |
| Forecasting or prediction | Data science / ML |
| Data pipelines and reporting | Data engineering |
| External service connectivity | API integrations |

Do not install or initialize the AI runtime for a conventional application that does not need it.

## 4. Implement the domain layer

- Add client-specific database migrations.
- Add typed business services and API endpoints.
- Add domain-specific UI and workflows.
- Pass verified user and organization context into every protected operation.
- Keep database queries scoped to the authenticated deployment/workspace.
- Require server-side authorization and validated human approval before sensitive mutations.

Do not treat a frontend approval button or client-provided organization ID as a security boundary.

## 5. Configure independent environments

Each client project must have its own:
- Database project and migrations.
- Backend and frontend environment variables.
- Authentication configuration.
- API keys and integration credentials.
- Deployment targets.
- Monitoring and backup policy.

Use separate development, staging and production credentials.

## 6. Verify before delivery

- Authentication and role checks.
- Organization/workspace isolation where applicable.
- Unauthorized conversation and checkpoint access is denied.
- Sensitive actions require authorized approval.
- Duplicate action execution is prevented.
- API and frontend tests pass.
- Clean deployment succeeds using the client environment only.
- Client handover and operational documentation are complete.

## 7. Maintain the client project

Client applications do not automatically receive changes from the starter repository. Review starter releases and selectively port tested fixes, especially security updates, through a controlled pull request and regression test cycle.
