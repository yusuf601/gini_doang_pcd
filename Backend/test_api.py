import unittest
from io import BytesIO

from fastapi.testclient import TestClient
from PIL import Image
from main import app, LIMIT


class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app).__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def send(self, data):
        return self.client.post("/api/predict", files={"image": ("test.jpg", data, "image/jpeg")})

    def test_valid(self):
        self.assertEqual(self.client.get('/health').status_code, 200)
        for fmt in ['JPEG', 'PNG', 'WEBP']:
            buf = BytesIO()
            Image.new("RGB", (300, 300), "white").save(buf, format=fmt)
            response = self.send(buf.getvalue())
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.headers['Cache-Control'], 'no-store')
            scores = response.json()["scores"]
            self.assertEqual(set(scores), {'belah', 'pecah', 'rusak', 'utuh'})
            self.assertAlmostEqual(sum(scores.values()), 1, places=5)
            self.assertEqual(response.json()["label"], max(scores, key=scores.get))

    def test_invalid(self):
        self.assertEqual(self.send(b'not a photo').status_code, 422)
        self.assertEqual(self.send(bytes(LIMIT + 1)).status_code, 413)
        buf = BytesIO()
        Image.new('RGB', (6001, 100)).save(buf, format='PNG')
        self.assertEqual(self.send(buf.getvalue()).status_code, 422)
