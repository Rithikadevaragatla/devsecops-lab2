import unittest

from app import health


class TestApp(unittest.TestCase):
    def test_health(self):
        self.assertEqual(health(), "ok")
