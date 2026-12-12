"""Optional ZeroGPU photo-detail preview. The ONNX prediction stays independent."""
from io import BytesIO

import spaces
import torch
from torch.nn import functional as F
import numpy as np
from PIL import Image, ImageOps
import gradio as gr


@spaces.GPU(duration=10)
def edge_strength(gray):
    pixels = torch.as_tensor(gray, device="cuda", dtype=torch.float32)[None, None]
    kernels = torch.tensor(
        [[[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]],
         [[-1, -2, -1], [0, 0, 0], [1, 2, 1]]],
        device="cuda", dtype=torch.float32,
    )[:, None]
    gradients = F.conv2d(F.pad(pixels, (1, 1, 1, 1), mode="replicate"), kernels)
    magnitude = torch.linalg.vector_norm(gradients, dim=1)[0]
    return magnitude.clamp(0, 255).byte().cpu().numpy()


def detail_map(photo):
    if not photo:
        raise gr.Error("Pilih foto terlebih dahulu.")
    try:
        with Image.open(BytesIO(photo), formats=["JPEG", "PNG", "WEBP"]) as image:
            if max(image.size) > 6000 or image.width * image.height > 16_000_000:
                raise gr.Error("Ukuran foto melebihi batas.")
            image = ImageOps.exif_transpose(image).convert("L")
            image.thumbnail((1600, 1600))
            gray = np.array(image)
    except (Image.DecompressionBombError, OSError, ValueError):
        raise gr.Error("Gunakan foto JPG, PNG, atau WebP yang valid.")
    return Image.fromarray(edge_strength(gray))


def add_detail_preview(photo):
    with gr.Accordion("Lihat detail foto dengan GPU (opsional)", open=False):
        gr.Markdown(
            "Garis terang menandai tepi dengan kontras tinggi. Gunakan untuk melihat "
            "apakah bentuk biji terlihat jelas. Peta ini bukan penjelasan prediksi. "
            "Tombol ini menggunakan kuota ZeroGPU."
        )
        show = gr.Button("Tampilkan peta tepi")
        edges = gr.Image(label="Tepi pada foto", interactive=False, format="png")
        show.click(detail_map, photo, edges, api_name="peta_tepi", concurrency_limit=1)
        photo.change(lambda: None, outputs=edges, queue=False, api_visibility="private")
