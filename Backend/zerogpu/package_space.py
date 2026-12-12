"""Build an isolated Space upload directory without publishing it."""
import shutil
import sys
from pathlib import Path
from tempfile import mkdtemp

here = Path(__file__).resolve().parent
base = here.parent
checkpoint = Path(sys.argv[1]).resolve(strict=True)
output = Path(mkdtemp(prefix="tilik-zerogpu-"))
(output / "zerogpu").mkdir()
for name in ("app.py", "main.py", "pipeline.py", "pcd.py", "metadata.json"):
    shutil.copyfile(base / name, output / name)
for name in ("space.py", "requirements.txt", "README.md"):
    shutil.copyfile(here / name, output / name)
for name in ("runtime.py", "weights.py"):
    shutil.copyfile(here / name, output / "zerogpu" / name)
shutil.copyfile(checkpoint, output / "best_checkpoint.pt")
print(output)
