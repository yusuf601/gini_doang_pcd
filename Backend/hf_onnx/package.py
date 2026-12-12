"""Prepare only public runtime files. No datasets, credentials or model copies."""
from pathlib import Path
from shutil import copyfile
from tempfile import mkdtemp

here = Path(__file__).resolve().parent
root = here.parent
out = Path(mkdtemp(prefix="tilik-hf-onnx-"))
for name in ("app.py", "main.py", "engine.py", "pcd.py", "pipeline.py",
             "metadata.json", "fetch_model.py", "requirements.txt"):
    copyfile(root / name, out / name)
copyfile(here / "README.md", out / "README.md")
for name in ("detail_map.py", "space.py"):
    copyfile(here / name, out / name)
print(out)
