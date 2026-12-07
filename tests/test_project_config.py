import unittest

from scripts.validate_project import validate_project_config

VALID_CONFIG = {
    "schema_version": 1,
    "project": {"name": "Example Client", "slug": "example-client"},
    "deployment": {"mode": "independent", "environment": "development"},
    "access": {"client_users": True, "agency_support_access": False},
    "security": {
        "authentication_required": True,
        "development_bypass": False,
        "organization_isolation": True,
    },
    "modules": ["web_applications", "api_integrations"],
    "ai": {"enabled": False, "provider": None, "model": None},
    "integrations": [],
}


class ProjectConfigTests(unittest.TestCase):
    def test_accepts_valid_independent_project(self):
        self.assertEqual(validate_project_config(VALID_CONFIG), [])

    def test_rejects_shared_client_deployment(self):
        config = {**VALID_CONFIG, "deployment": {"mode": "shared", "environment": "production"}}
        self.assertTrue(any("must be 'independent'" in error for error in validate_project_config(config)))

    def test_rejects_development_bypass(self):
        config = {
            **VALID_CONFIG,
            "security": {**VALID_CONFIG["security"], "development_bypass": True},
        }
        self.assertTrue(any("development_bypass must be false" in error for error in validate_project_config(config)))

    def test_rejects_unknown_module(self):
        config = {**VALID_CONFIG, "modules": ["magic_platform"]}
        self.assertTrue(any("Unsupported modules" in error for error in validate_project_config(config)))

    def test_rejects_secret_fields(self):
        config = {**VALID_CONFIG, "integrations": [{"api_key": "do-not-store-here"}]}
        self.assertTrue(any("Do not store credentials" in error for error in validate_project_config(config)))


if __name__ == "__main__":
    unittest.main()
