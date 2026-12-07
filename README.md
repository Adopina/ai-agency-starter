# AI Agency Starter

An internal operating and reusable development foundation for an AI and software agency.

It supports both:
- **Agency operations:** client, project, requirement, task and delivery management.
- **Client solution development:** web, mobile, AI, agent, automation, data and API applications.

This is not an AI-agent-only framework and does not deploy all clients into one shared SaaS environment.

## Architecture decisions

- Client applications are independently deployed.
- Each client has separate environments, credentials and a database project by default.
- The agency's internal operations application is separate from client-facing applications.
- AI capabilities are optional; conventional applications do not need LangGraph.
- Agency support access to client environments must be explicitly approved and audited.

See [ARCHITECTURE.md](ARCHITECTURE.md) and [docs/IMPLEMENTATION_ROADMAP.md](docs/IMPLEMENTATION_ROADMAP.md).

## Current repository

- `apps/api`: FastAPI and LangGraph backend.
- `apps/web`: Next.js frontend.
- `supabase/migrations`: database schema and checkpoint migrations.
- `project/project.example.yaml`: example client project manifest.
- `scripts/validate_project.py`: manifest validation.
- `tests/test_project_config.py`: initial configuration tests.

Agency operations modules, reusable solution templates and automated client project generation are planned work, not yet implemented.

## Validate project configuration

Install the API dependencies, copy the example manifest, and validate:

```bash
cp project/project.example.yaml project/project.yaml
python -m pip install -e apps/api
python scripts/validate_project.py
python -m unittest tests.test_project_config -v
```

On Windows Command Prompt, use:

```bat
copy project\project.example.yaml project\project.yaml
```

Never put API keys, database URLs, passwords or tokens in the YAML manifest or commit secrets to Git.

## Development status

The repository is being improved incrementally on feature branches. Do not treat the starter as production-ready until the security, persistence, approval, streaming and independent-deployment release gates pass.
