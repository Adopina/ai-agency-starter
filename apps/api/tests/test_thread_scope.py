import unittest
from uuid import UUID

from app.api.v1.stream import _scoped_thread_id
from app.core.security import AuthenticatedUser


class ThreadScopeTests(unittest.TestCase):
    def setUp(self):
        self.user = AuthenticatedUser(
            user_id="11111111-1111-4111-8111-111111111111",
            email="member@example.test",
            org_id="22222222-2222-4222-8222-222222222222",
        )
        self.client_thread = UUID("33333333-3333-4333-8333-333333333333")

    def test_thread_is_scoped_to_org_and_user(self):
        self.assertEqual(
            _scoped_thread_id(self.user, self.client_thread),
            "22222222-2222-4222-8222-222222222222:"
            "11111111-1111-4111-8111-111111111111:"
            "33333333-3333-4333-8333-333333333333",
        )

    def test_same_client_thread_has_different_user_scope(self):
        other = self.user.model_copy(update={"user_id": "44444444-4444-4444-8444-444444444444"})
        self.assertNotEqual(
            _scoped_thread_id(self.user, self.client_thread),
            _scoped_thread_id(other, self.client_thread),
        )

    def test_same_client_thread_has_different_org_scope(self):
        other = self.user.model_copy(update={"org_id": "55555555-5555-4555-8555-555555555555"})
        self.assertNotEqual(
            _scoped_thread_id(self.user, self.client_thread),
            _scoped_thread_id(other, self.client_thread),
        )


if __name__ == "__main__":
    unittest.main()
