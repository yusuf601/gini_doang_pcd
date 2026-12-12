#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ${1:-} != --link && ${1:-} != --email ]] || [[ $1 == --email && $# -lt 2 ]]; then
  echo 'Pilih ./demo.sh --email teman@example.com atau ./demo.sh --link (siapa pun dengan tautan).'
  exit 2
fi
args=()
if [[ $1 == --email ]]; then
  shift
  for mail in "$@"; do
    [[ "$mail" == ?*@?* && "$mail" != *'*'* ]] || { echo 'Gunakan alamat email lengkap.'; exit 2; }
    args+=(--allowed-mail "$mail")
  done
fi
[[ -x Backend/.venv/bin/python && -s Backend/convnext_tiny_cashew_pcd_best.onnx ]] || { echo 'Siapkan .venv dan model di Backend dulu.'; exit 1; }
bin=$(command -v cloudflared || true)
if [[ -z "$bin" ]]; then
  bin="$PWD/Backend/.venv/bin/cloudflared"
  if [[ ! -x "$bin" ]]; then
    echo 'Mengunduh cloudflared dari rilis resmi Cloudflare untuk Linux x86_64…'
    curl -fSL --retry 2 https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -o "$bin.tmp"
    chmod +x "$bin.tmp"
    mv "$bin.tmp" "$bin"
  fi
fi
if [[ ${#args[@]} -gt 0 ]] && ! "$bin" tunnel --help 2>&1 | grep -F -- '--allowed-mail' >/dev/null; then
  echo 'Mode email memerlukan cloudflared 2026.9.2 atau lebih baru. Akses publik tidak dibuka.'
  exit 1
fi
(cd FrontEnd && VITE_API_URL='' npm run build)
cd Backend
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
exec .venv/bin/python - "$bin" "${args[@]}" <<'PY'
import asyncio
from contextlib import nullcontext
import socket
import sys
from pathlib import Path

import uvicorn
from fastapi.staticfiles import StaticFiles
from main import app

# Serve only the compiled site and inference route. Keep docs and source private.
app.router.routes[:] = [r for r in app.routes if r.path == '/api/predict']
app.mount("/", StaticFiles(directory=Path("../FrontEnd/dist"), html=True))

class DemoServer(uvicorn.Server):
    # Let asyncio cancel the parent so the tunnel closes before server shutdown.
    def capture_signals(self):
        return nullcontext()

async def run():
    server = DemoServer(uvicorn.Config(app, access_log=False))
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{sock.getsockname()[1]}"
        task = asyncio.create_task(server.serve(sockets=[sock]))
        tunnel = None
        try:
            while not server.started and not task.done():
                await asyncio.sleep(.1)
            if task.done():
                await task
                raise SystemExit("Server gagal dimulai.")
            print(f"Demo lokal {url} | Ctrl+C untuk berhenti", flush=True)
            tunnel = await asyncio.create_subprocess_exec(
                sys.argv[1], "tunnel", "--url", url, *sys.argv[2:],
                start_new_session=True)
            await asyncio.wait([task, asyncio.create_task(tunnel.wait())],
                               return_when=asyncio.FIRST_COMPLETED)
        finally:
            if tunnel and tunnel.returncode is None:
                tunnel.terminate()
                try:
                    await asyncio.wait_for(tunnel.wait(), 3)
                except TimeoutError:
                    tunnel.kill()
                    await tunnel.wait()
            server.should_exit = True
            await task

try:
    asyncio.run(run())
except KeyboardInterrupt:
    pass
PY
