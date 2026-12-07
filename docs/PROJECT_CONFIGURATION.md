# Project Configuration

Each generated client application should have a project/project.yaml file copied from project/project.example.yaml.

## Rules

- deployment.mode must be independent.
- deployment.environment must be development, staging or production.
- AI is optional; conventional applications should not load the AI runtime unnecessarily.
- agency_support_access is disabled by default. Enable it only when the client has explicitly approved agency support access and the deployment has corresponding authorization and audit controls.
- Never store API keys, passwords, JWT secrets, database URLs or access tokens in this file.
- Put credentials in deployment environment variables or a secrets manager.

## Validate

Install the API dependencies, including PyYAML, then run from the repository root:

    python scripts/validate_project.py

The validator reads project/project.yaml. To validate another path:

    python scripts/validate_project.py --config path/to/project.yaml
