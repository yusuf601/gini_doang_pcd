"""Space-only engine. Import spaces before torch to enable ZeroGPU."""
import spaces
import cv2

from pipeline import BASE, VERSION, format_prediction, preprocess
from zerogpu.weights import calibrated, restore

model = restore(BASE / "best_checkpoint.pt").to("cuda")


@spaces.GPU(duration=10)
def run_gpu(tensor):
    return calibrated(model, tensor, "cuda")


def load():
    cv2.setNumThreads(1)
    return run_gpu


def predict(session, stream):
    return format_prediction(session(preprocess(stream)))
