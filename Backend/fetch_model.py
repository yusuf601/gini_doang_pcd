"""Run at build time. The model source is supplied by the deployment owner."""
import os
import shutil
from tempfile import NamedTemporaryFile
from pathlib import Path
from urllib.request import urlopen

from engine import MODEL, verify

if __name__ == "__main__":
    if MODEL.is_file():
        verify(MODEL)
    else:
        url = os.environ.get("MODEL_URL", "")
        if not url.startswith("https://"):
            raise SystemExit("Set MODEL_URL to the HTTPS download URL of the ONNX file.")
        with NamedTemporaryFile(dir=MODEL.parent, delete=False) as temp:
            path = Path(temp.name)
            try:
                with urlopen(url, timeout=120) as source:
                    shutil.copyfileobj(source, temp)
                temp.close()
                verify(path)
                path.replace(MODEL)
            finally:
                path.unlink(missing_ok=True)
