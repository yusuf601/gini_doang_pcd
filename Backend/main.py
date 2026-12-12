import asyncio
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from PIL import Image
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile

if os.getenv("TILIK_RUNTIME") == "zerogpu":
    from zerogpu import runtime as engine
else:
    import engine

LIMIT = 10 * 1024 * 1024


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model = engine.load()
    app.state.lock = asyncio.Lock()
    yield
    del app.state.model


app = FastAPI(title="Tilik Mete", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[s.strip() for s in os.getenv(
        "FRONTEND_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")],
    allow_methods=["POST", "GET"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "model_version": engine.VERSION}


@app.post("/api/predict", openapi_extra={"requestBody": {"required": True, "content": {
    "multipart/form-data": {"schema": {"type": "object", "required": ["image"],
        "properties": {"image": {"type": "string", "format": "binary"}}}}
}}})
async def predict(request: Request):
    length = request.headers.get("content-length", "")
    if not length.isdecimal():
        raise HTTPException(411, "Ukuran permintaan tidak tersedia.")
    if int(length) > LIMIT + 65536:
        raise HTTPException(413, "Ukuran foto melebihi 10 MB.")
    async with request.form(max_files=1, max_fields=0) as form:
        image = form.get("image")
        if not isinstance(image, UploadFile):
            raise HTTPException(422, "Pilih satu berkas foto.")
        result = await classify(image.file, image.size)
    return JSONResponse(result, headers={"Cache-Control": "no-store"})


async def classify(stream, size: int | None):
    """Both entry points use the same ONNX session and concurrency limit."""
    if not size or size > LIMIT:
        raise HTTPException(413, "Foto kosong atau melebihi 10 MB.")
    if app.state.lock.locked():
        raise HTTPException(503, "Server sedang memeriksa foto lain. Coba lagi sebentar.")
    async with app.state.lock:
        try:
            result = await run_in_threadpool(engine.predict, app.state.model, stream)
        except (Image.DecompressionBombError, OSError, SyntaxError, OverflowError):
            raise HTTPException(422, "Gunakan foto JPG, PNG, atau WebP yang valid.")
        except ValueError as exc:
            raise HTTPException(422, str(exc))
    return result
