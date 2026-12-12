"""Verify local weights or replace a Git LFS pointer with verified weights."""
import hashlib
import json
import os
import shutil
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

BASE = Path(__file__).resolve().parent
META = json.loads((BASE / 'metadata.json').read_text())
MODEL = BASE / META["onnx_file"]
SHA256 = "5413c8561d68efa138b4a0df80e78d8d3670925cca093eb0b33864733d07276f"
VERSION = "20261212T083303_146842Z"


def verify(path):
    with path.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != SHA256:
            raise RuntimeError('Checksum model tidak sesuai metadata.')


DEFAULT_URL = (
    "https://media.githubusercontent.com/media/yusuf601/gini_doang_pcd_be/"
    "4b5db2b2f767f95527bc7529b40226317f438bfe/" + MODEL.name
)


def ensure_model():
    if MODEL.is_file():
        with MODEL.open("rb") as source:
            pointer = source.read(64).startswith(b"version https://git-lfs.github.com/spec/v1")
        if not pointer:
            verify(MODEL)
            return

    url = os.getenv("MODEL_URL") or DEFAULT_URL
    if not url.startswith("https://"):
        raise RuntimeError("MODEL_URL harus berupa URL HTTPS.")
    with NamedTemporaryFile(dir=MODEL.parent, delete=False) as temp:
        path = Path(temp.name)
    try:
        with urlopen(url, timeout=120) as source, path.open("wb") as output:
            shutil.copyfileobj(source, output)
        verify(path)
        path.replace(MODEL)
    finally:
        path.unlink(missing_ok=True)


if __name__ == "__main__":
    ensure_model()
