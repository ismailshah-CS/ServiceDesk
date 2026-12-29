from django.test import TestCase
from django.urls import reverse


class CoreEndpointsTestCase(TestCase):
    def test_health_check_returns_ok_json(self):
        res = self.client.get(reverse("health_check"))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json(), {"status": "ok"})
