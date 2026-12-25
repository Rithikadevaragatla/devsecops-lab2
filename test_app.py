import os
import unittest
from unittest.mock import patch

from app import health, read_demo_password


class TestApp(unittest.TestCase):
    def test_health(self):
        self.assertEqual(health(), "ok")

    def test_read_demo_password_missing(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(RuntimeError):
                read_demo_password()

    def test_read_demo_password_from_env(self):
        with patch.dict(os.environ, {"DEMO_PASSWORD": "synthetic-test-value"}, clear=True):
            self.assertEqual(read_demo_password(), "synthetic-test-value")