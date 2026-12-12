import hashlib
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np
from fastapi.testclient import TestClient
from PIL import Image

from app import app
import fetch_model


class IntegrationTest(TestCase):
    @patch("engine.ort.InferenceSession")
    @patch("engine.ensure_model")
    def test_both_interfaces(self, ensure, session):
        session.return_value.run.return_value = [np.array([[0.13, 0.05, 0.02, 0.80]])]
        buf = BytesIO()
        Image.new("RGB", (128, 128), "ivory").save(buf, format="PNG")
        file = ("mete.png", buf.getvalue(), "image/png")
        with TestClient(app) as client:
            self.assertEqual(client.get("/").status_code, 200)
            self.assertEqual(client.get("/health").json()["status"], "ok")
            response = client.post("/api/predict", files={"image": file},
                                   headers={"Origin": "http://localhost:5173"})
            self.assertEqual(response.headers["access-control-allow-origin"], "http://localhost:5173")
            self.assertEqual(response.json()["label"], "utuh")
            api = "/gradio/gradio_api"
            upload = client.post(api + "/upload", files={"files": file})
            self.assertEqual(upload.status_code, 200, upload.text[:300])
            data = {"path": upload.json()[0], "meta": {"_type": "gradio.FileData"}}
            result = client.post(api + "/run/periksa", json={"data": [data]})
            self.assertEqual(result.status_code, 200, result.text[:300])
            label = result.json()["data"][0]
            self.assertEqual(label["label"], "utuh")
            scores = {r["label"]: r["confidence"] for r in label["confidences"]}
            self.assertEqual(scores, response.json()["scores"])
            invalid = client.post("/api/predict", files={"image": ("bad.jpg", b"bad", "image/jpeg")})
            self.assertEqual(invalid.status_code, 422)
            with patch.object(app.state.lock, "locked", return_value=True):
                busy = client.post("/api/predict", files={"image": file})
                self.assertEqual(busy.status_code, 503)
            session.assert_called_once()
            ensure.assert_called_once()
            self.assertEqual(session.return_value.run.call_count, 2)


class WeightsTest(TestCase):
    def test_pointer_fallback(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "model.onnx"
            pointer = b"version https://git-lfs.github.com/spec/v1\n"
            path.write_bytes(pointer)
            with patch.object(fetch_model, "MODEL", path), patch.object(
                fetch_model, "SHA256", hashlib.sha256(b"ok").hexdigest()
            ), patch.object(fetch_model, "urlopen", side_effect=[BytesIO(b"bad"), BytesIO(b"ok")]) as get:
                with self.assertRaises(RuntimeError):
                    fetch_model.ensure_model()
                self.assertEqual(path.read_bytes(), pointer)
                fetch_model.ensure_model()
                self.assertEqual(path.read_bytes(), b"ok")
                fetch_model.ensure_model()
                self.assertEqual(get.call_count, 2)
