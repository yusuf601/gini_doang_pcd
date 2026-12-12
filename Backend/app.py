"""Run the Gradio panel and existing Tilik Mete API in a single process."""
import os
from io import BytesIO

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")

import gradio as gr
from fastapi import HTTPException
from fastapi.responses import RedirectResponse

from main import LIMIT, app, classify


async def inspect_photo(photo: bytes | None) -> dict[str, float]:
    if not photo:
        raise gr.Error("Pilih satu foto terlebih dahulu.")
    try:
        with BytesIO(photo) as stream:
            prediction = await classify(stream, len(photo))
    except HTTPException as exc:
        raise gr.Error(exc.detail) from exc
    return prediction["scores"]


if os.getenv("TILIK_DETAIL_MAP") == "1":
    from detail_map import add_detail_preview

with gr.Blocks(title="Tilik Mete", delete_cache=(60, 600)) as panel:
    gr.Markdown("# Tilik Mete\nPeriksa satu biji atau potongan mete dengan latar polos.")
    with gr.Row():
        with gr.Column():
            photo = gr.File(
                label="Foto mete · JPG, PNG, atau WebP · Maksimal 10 MB dan 16 MP",
                file_types=[".jpg", ".jpeg", ".png", ".webp"],
                type="binary",
            )
            submit = gr.Button("Periksa foto", variant="primary")
        with gr.Column():
            result = gr.Label(label="Perkiraan kondisi", num_top_classes=4)
            gr.Markdown(
                "Periksa kembali hasil secara visual. Model tidak menilai keamanan pangan. "
                "Gradio menyimpan foto sementara di server selama sekitar 10 menit."
            )
    photo.change(lambda: None, outputs=result, queue=False, api_visibility="private")
    submit.click(inspect_photo, photo, result, api_name="periksa", concurrency_limit=1)
    if os.getenv("TILIK_DETAIL_MAP") == "1":
        add_detail_preview(photo)


@app.get("/", include_in_schema=False)
async def home():
    return RedirectResponse("/gradio/")


app = gr.mount_gradio_app(
    app, panel, path="/gradio", max_file_size=LIMIT,
    ssr_mode=False, show_error=False, run_history=False,
)

if __name__ == "__main__":
    import uvicorn

    host = "0.0.0.0" if os.getenv("SPACE_ID") else "127.0.0.1"
    uvicorn.run(app, host=os.getenv("HOST", host), port=int(os.getenv("PORT", "7860")))
