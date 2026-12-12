import hashlib
import json
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps

from pcd import segment_cashew_cielab_morphology, extract_square_roi, enhance_and_composite_roi

BASE = Path(__file__).resolve().parent
META = json.loads((BASE / 'metadata.json').read_text())
MODEL = BASE / META["onnx_file"]
SHA256 = "5413c8561d68efa138b4a0df80e78d8d3670925cca093eb0b33864733d07276f"
VERSION = "20261212T083303_146842Z"


def verify(path):
    with path.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != SHA256:
            raise RuntimeError('Checksum model tidak sesuai metadata.')


def load():
    verify(MODEL)
    cv2.setNumThreads(1)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.enable_cpu_mem_arena = False
    return ort.InferenceSession(str(MODEL), options, providers=['CPUExecutionProvider'])


def preprocess(stream):
    cfg = META['pcd_config']
    with Image.open(stream, formats=['JPEG', 'PNG', 'WEBP']) as image:
        if max(image.size) > 6000 or image.width * image.height > 16_000_000:
            raise ValueError("Gunakan foto maksimal 16 MP dengan sisi terpanjang 6000 piksel.")
        if getattr(image, "is_animated", False):
            raise ValueError("Gunakan foto statis.")
        ImageOps.exif_transpose(image, in_place=True)
        rgb = np.asarray(image.convert('RGB'))
    _, mask = segment_cashew_cielab_morphology(rgb, cfg['work_size'], cfg['border_frac'])
    roi, alpha = extract_square_roi(rgb, mask, META['input_shape'][-1],
        cfg['pad_ratio'], cfg['neutral_bg_rgb'], cfg['min_side_frac'])
    enhanced = enhance_and_composite_roi(roi, alpha, cfg)
    pixels = np.asarray(enhanced, dtype=np.float32) / 255
    pixels -= np.array(META['imagenet_mean'], dtype=np.float32)
    pixels /= np.array(META['imagenet_std'], dtype=np.float32)
    return np.ascontiguousarray(pixels.transpose(2, 0, 1)[None])


def predict(session, stream):
    tensor = preprocess(stream)
    probs = session.run(['calibrated_probabilities'], {'input_rgb_imagenet_norm': tensor})[0][0]
    if not np.isclose(probs.sum(), 1) or (probs < 0).any() or (probs > 1).any():
        raise RuntimeError("Invalid model output")
    scores = dict(zip(META['class_names'], probs.tolist(), strict=True))
    return dict(label=max(scores, key=scores.get), scores=scores, model_version=VERSION)
