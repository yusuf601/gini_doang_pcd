"""Restore the original experiment 05 classifier without ImageNet downloads."""
import hashlib

import torch
from torchvision.models import convnext_tiny

from pipeline import META

DIGEST = "e8fbc9c17fa7e433a209037652021245b1edc2e839939782a061372baf0ef3a0"


def restore(path):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != DIGEST:
            raise RuntimeError("Checkpoint eksperimen 05 tidak cocok.")
    checkpoint = torch.load(path, map_location="cpu", weights_only=True, mmap=True)
    if (checkpoint["epoch"] != META["best_epoch"]
            or checkpoint["class_to_idx"] != META["class_to_idx"]):
        raise RuntimeError("Kelas atau epoch berbeda dari metadata.")
    with torch.device("meta"):
        model = convnext_tiny(weights=None, num_classes=len(META["class_names"]))
    model.load_state_dict(checkpoint["model_state_dict"], strict=True, assign=True)
    return model.eval()


@torch.inference_mode()
def calibrated(model, tensor, device):
    logits = model(torch.from_numpy(tensor).to(device))
    return torch.softmax(logits / META["temperature"], dim=1)[0].cpu().numpy()
